const SIZES = [64 << 10, 256 << 10, 1 << 20, 4 << 20];
const ROUND_TRIPS = 9;
const BURST_BYTES = 32 << 20;
const TIMEOUT_MS = 20_000;
const PORT_WAIT_MS = 3000;

const app = globalThis.probeApp ? JSON.parse(globalThis.probeApp.facts()) : null;
const echoUrl = app ? `ws://127.0.0.1:${app.echoPort}/` : new URLSearchParams(location.search).get("ws");
const echoPort = new Promise((resolve) => {
  addEventListener("message", (e) => e.data === "echo-port" && resolve(e.ports[0]));
});

function within(promise, what) {
  let timer;
  return Promise.race([
    promise,
    new Promise((_, reject) => { timer = setTimeout(() => reject(new Error(`${what}: no answer in ${TIMEOUT_MS} ms`)), TIMEOUT_MS); }),
  ]).finally(() => clearTimeout(timer));
}

async function attempt(fn) {
  try { return await fn(); } catch (e) { return { error: String(e?.message ?? e) }; }
}

function workerCheck() {
  const worker = new Worker("worker.js", { type: "module" });
  const answer = new Promise((resolve, reject) => {
    worker.onmessage = (e) => resolve(e.data);
    worker.onerror = (e) => reject(new Error(e.message || "worker error"));
  });
  worker.postMessage(typeof SharedArrayBuffer === "function" ? new SharedArrayBuffer(4) : null);
  return within(answer, "worker").finally(() => worker.terminate());
}

async function capabilities() {
  return {
    crossOriginIsolated: globalThis.crossOriginIsolated === true,
    sharedArrayBuffer: typeof SharedArrayBuffer === "function",
    wasmSharedMemory: await attempt(() => new WebAssembly.Memory({ initial: 1, maximum: 1, shared: true }).buffer instanceof SharedArrayBuffer),
    webCodecs: typeof VideoDecoder === "function"
      ? await attempt(async () => (await VideoDecoder.isConfigSupported({ codec: "av01.0.08M.08" })).supported)
      : false,
    opfs: await attempt(async () => (await navigator.storage.getDirectory()).kind),
    offscreenCanvas: typeof OffscreenCanvas === "function" && new OffscreenCanvas(1, 1).getContext("2d") !== null,
    webgl2: document.createElement("canvas").getContext("webgl2") !== null,
    moduleWorker: await attempt(workerCheck),
  };
}

function pattern(size, seed) {
  const bytes = new Uint8Array(size);
  let x = seed | 1;
  for (let i = 0; i < size; i++) { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; bytes[i] = x; }
  return bytes;
}

function same(a, b) {
  if (a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
  return true;
}

/** A carrier is `send(bytes)` plus `next()`, the next echoed message as a Uint8Array, in order. */
async function measure(carrier, size) {
  const sent = pattern(size, size);
  const exact = same(sent, await within((carrier.send(sent), carrier.next()), "first echo"));
  const roundTripsMs = [];
  for (let i = 0; i < ROUND_TRIPS; i++) {
    const t0 = performance.now();
    carrier.send(sent);
    await within(carrier.next(), "round trip");
    roundTripsMs.push(performance.now() - t0);
  }
  roundTripsMs.sort((a, b) => a - b);
  const count = Math.max(1, BURST_BYTES / size);
  const t0 = performance.now();
  for (let i = 0; i < count; i++) carrier.send(sent);
  let echoedBytes = 0;
  for (let i = 0; i < count; i++) echoedBytes += (await within(carrier.next(), "burst")).length;
  const burstMs = performance.now() - t0;
  return {
    size, exact, roundTripMedianMs: roundTripsMs[ROUND_TRIPS >> 1], roundTripsMs,
    burst: { messages: count, echoedBytes, ms: burstMs, mbPerS: echoedBytes / 1e6 / (burstMs / 1e3) },
  };
}

function queue() {
  const waiting = [], ready = [];
  return {
    push(bytes) { waiting.length ? waiting.shift()(bytes) : ready.push(bytes); },
    next() { return ready.length ? Promise.resolve(ready.shift()) : new Promise((r) => waiting.push(r)); },
  };
}

async function webSocketCarrier(url) {
  const socket = new WebSocket(url);
  socket.binaryType = "arraybuffer";
  const echoes = queue();
  socket.onmessage = (e) => echoes.push(new Uint8Array(e.data));
  await within(new Promise((resolve, reject) => {
    socket.onopen = resolve;
    socket.onclose = (e) => reject(new Error(`closed before open: code ${e.code}`));
  }), "open");
  return { send: (bytes) => socket.send(bytes), next: echoes.next, close: () => socket.close() };
}

/** `bytes` must span its whole buffer: the buffer is posted, one structured clone, as the app reads ArrayBuffers only. */
function messagePortCarrier(port) {
  const echoes = queue();
  port.onmessage = (e) => echoes.push(new Uint8Array(e.data));
  return { send: (bytes) => port.postMessage(bytes.buffer), next: echoes.next, close: () => port.close() };
}

function replyProxyCarrier(listener) {
  const echoes = queue();
  listener.onmessage = (e) => echoes.push(new Uint8Array(e.data));
  return { send: (bytes) => listener.postMessage(bytes.buffer), next: echoes.next, close: () => { listener.onmessage = null; } };
}

/** When each chunk of a streamed body reaches the page's reader, against the body's end, in ms from the request. */
async function streamTiming() {
  const t0 = performance.now();
  const reader = (await fetch("/stream/", { cache: "no-store" })).body.getReader();
  const chunks = [];
  for (let r = await reader.read(); !r.done; r = await reader.read()) {
    chunks.push({ atMs: performance.now() - t0, bytes: r.value.length });
  }
  return { chunks, endMs: performance.now() - t0, bytes: chunks.reduce((n, c) => n + c.bytes, 0) };
}

async function run(open) {
  const carrier = await open();
  const rows = [];
  for (const size of SIZES) rows.push(await attempt(() => measure(carrier, size)));
  carrier.close();
  return rows;
}

async function main() {
  const row = {
    probe: "app-shell-probe", at: new Date().toISOString(), userAgent: navigator.userAgent,
    location: location.href, app, capabilities: await capabilities(),
  };
  row.stream = await attempt(() => within(streamTiming(), "stream"));
  row.webSocket = echoUrl ? await attempt(() => run(() => webSocketCarrier(echoUrl))) : "no echo URL";
  const port = app?.messagePortSupported === false ? null
    : await Promise.race([echoPort, new Promise((resolve) => setTimeout(resolve, app ? PORT_WAIT_MS : 0, null))]);
  row.messagePort = port ? await attempt(() => run(() => messagePortCarrier(port)))
    : app?.messagePortSupported === false ? "not supported" : "not offered";
  row.replyProxy = globalThis.probeEcho ? await attempt(() => run(() => replyProxyCarrier(globalThis.probeEcho)))
    : app?.replyProxySupported === false ? "not supported" : "not offered";
  return row;
}

const row = await main();
const text = JSON.stringify(row, null, 1);
document.getElementById("row").textContent = text;
document.getElementById("state").textContent = "done";
const save = document.getElementById("save");
if (app) {
  save.hidden = false;
  save.onclick = () => { save.textContent = `Saved: ${globalThis.probeApp.save(text)}`; };
  save.onclick();
}
const copy = document.getElementById("copy");
copy.hidden = false;
copy.onclick = () => navigator.clipboard.writeText(text).then(() => { copy.textContent = "Copied"; }, (e) => { copy.textContent = String(e); });
globalThis.probeRow = row;
