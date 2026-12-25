const query = new URLSearchParams(location.search);
const sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));
const within = (ms, promise) => Promise.race([promise, sleep(ms).then(() => "timeout")]);
const errorText = (e) => `${e?.name}: ${e?.message}`;

const errors = [];
addEventListener("error", (e) => errors.push(e.message));
addEventListener("unhandledrejection", (e) => errors.push(errorText(e.reason)));

async function ownHeaders() {
  try {
    const h = (await fetch(location.href, { cache: "no-store" })).headers;
    return { coop: h.get("cross-origin-opener-policy"), coep: h.get("cross-origin-embedder-policy") };
  } catch (e) {
    return { error: errorText(e) };
  }
}

async function report(fields) {
  const page = { isSecureContext, crossOriginIsolated: self.crossOriginIsolated, ownHeaders: await ownHeaders() };
  const all = { href: location.href, userAgent: navigator.userAgent, page, errors, ...fields };
  document.getElementById("out").textContent = JSON.stringify(all, null, 1);
  webkit.messageHandlers.result.postMessage(JSON.stringify(all));
}

function sharedMemory() {
  return new WebAssembly.Memory({ initial: 1, maximum: 1, shared: true });
}

async function memory() {
  const r = { crossOriginIsolated: self.crossOriginIsolated, typeofSharedArrayBuffer: typeof SharedArrayBuffer };
  let mem;
  try { mem = sharedMemory(); } catch (e) { return { ...r, memoryError: errorText(e) }; }
  r.bufferTag = Object.prototype.toString.call(mem.buffer);
  const words = new Int32Array(mem.buffer);
  let worker;
  try { worker = new Worker("worker.js"); } catch (e) { return { ...r, workerError: errorText(e) }; }
  const steps = {};
  const step = (name) => new Promise((ok) => { steps[name] = ok; });
  const ready = step("ready");
  const done = step("done");
  worker.onmessage = ({ data }) => steps[data.step]?.(data);
  worker.onerror = (e) => { r.workerError = e.message; steps.ready?.({}); steps.done?.({}); };
  try { worker.postMessage(mem.buffer); } catch (e) { return { ...r, postError: errorText(e) }; }
  const fromWorker = await within(5000, ready);
  r.workerTag = fromWorker.tag;
  r.pageSeesWorkerWrite = words[1] === 7;
  await sleep(300);
  words[2] = 9;
  Atomics.store(words, 0, 1);
  r.woken = Atomics.notify(words, 0, 1);
  const last = await within(5000, done);
  return { ...r, workerWait: last.wait ?? last, workerSeesPageWrite: last.seen === 9, workerStepError: last.error };
}

function loadScript(src) {
  return new Promise((ok, fail) => {
    const s = document.createElement("script");
    s.src = src;
    s.onload = ok;
    s.onerror = () => fail(new Error(`load ${src}`));
    document.head.append(s);
  });
}

async function threads() {
  const r = { crossOriginIsolated: self.crossOriginIsolated, typeofSharedArrayBufferBefore: typeof SharedArrayBuffer };
  if (query.get("global") === "1") self.SharedArrayBuffer = sharedMemory().buffer.constructor;
  r.typeofSharedArrayBuffer = typeof SharedArrayBuffer;
  const post = Worker.prototype.postMessage;
  Worker.prototype.postMessage = function (...message) {
    try { return post.apply(this, message); } catch (e) { errors.push(`Worker.postMessage: ${errorText(e)}`); throw e; }
  };
  const printed = [];
  await loadScript("simd-mt.js");
  const M = await within(20000, Dav1dModule({ print: (s) => printed.push(s), printErr: (s) => printed.push(s) }));
  if (M === "timeout") return { ...r, moduleReady: "timeout", printed };
  r.opened = M._av1_open(2);
  if (r.opened >= 0) {
    const { ivfFrames } = await import("./dav1d.mjs");
    const ivf = new Uint8Array(await (await fetch("tiny.ivf")).arrayBuffer());
    r.decoded = [];
    for (const unit of ivfFrames(ivf)) {
      const at = M._malloc(unit.length);
      M.HEAPU8.set(unit, at);
      const code = M._av1_decode(at, unit.length);
      M._free(at);
      r.decoded.push(code < 0 ? code : `${M._av1_width()}x${M._av1_height()}`);
    }
    M._av1_close();
  }
  return { ...r, printed: printed.slice(0, 20) };
}

async function socket() {
  const r = { url: `${query.get("tls") === "1" ? "wss" : "ws"}://127.0.0.1:${query.get("port")}/probe` };
  let ws;
  try { ws = new WebSocket(r.url); } catch (e) { return { ...r, constructError: errorText(e) }; }
  ws.binaryType = "arraybuffer";
  const messages = [];
  let delivered = null;
  ws.onmessage = ({ data }) => { messages.push(data); delivered?.(); };
  r.opened = await within(5000, new Promise((ok) => {
    ws.onopen = () => ok(true);
    ws.onerror = () => ok("error");
    ws.onclose = (e) => ok(`close ${e.code}`);
  }));
  if (r.opened !== true) return r;
  r.echoes = [];
  for (const size of [64 << 10, 4 << 20]) {
    const sent = new Uint8Array(size).map((_, i) => (i * 31 + 7) & 255);
    const back = within(10000, new Promise((ok) => { delivered = ok; }));
    ws.send(sent);
    if ((await back) === "timeout") { r.echoes.push({ size, back: "timeout" }); continue; }
    const got = new Uint8Array(messages.shift());
    r.echoes.push({ size, back: got.length, same: got.length === size && got.every((v, i) => v === sent[i]) });
  }
  ws.close();
  return r;
}

async function stream() {
  const response = await fetch("stream");
  const reader = response.body.getReader();
  let reads = 0;
  let bytes = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    reads += 1;
    bytes += value.byteLength;
    webkit.messageHandlers.read.postMessage(bytes);
  }
  return { reads, bytes };
}

const runs = { memory, threads, socket, stream };
try {
  await report(await runs[query.get("run")]());
} catch (e) {
  await report({ error: errorText(e), stack: e?.stack });
}
