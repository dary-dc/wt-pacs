// Each case uses the need it names and reports what happened; the row goes to every reporter the page can reach.
// README.md §The row
const q = new URLSearchParams(location.search);
const report = q.get("report");
const token = q.get("token") ?? "none";
const WT_BYTES = 32 << 20;
const BEACON_BYTES = 64 * 1024 - 1;

const error = (e) => ({ error: `${e?.name ?? "Error"}: ${e?.message ?? e}`, ...(e?.source && { source: e.source, streamErrorCode: e.streamErrorCode }) });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const timeout = (ms, p) => Promise.race([p, sleep(ms).then(() => ({ error: `timeout ${ms} ms` }))]);
const settle = (p) => Promise.resolve().then(() => p).catch(error);

function av1() {
  const worker = new Worker("features-worker.js", { type: "module" });
  return new Promise((resolve) => {
    worker.onmessage = (e) => resolve(e.data);
    worker.onerror = (e) => resolve({ error: `worker: ${e.message}` });
  }).finally(() => worker.terminate());
}

/** One bidirectional stream asking for WT_BYTES; exact when every byte i is i % 251. */
async function carry(url, options) {
  const wt = new WebTransport(url, options);
  const opened = performance.now();
  try {
    await wt.ready.catch(({ name, message, source, streamErrorCode }) =>
      Promise.reject({ name, message: `${message} (after ${Math.round(performance.now() - opened)} ms)`, source, streamErrorCode }));
    const stream = await wt.createBidirectionalStream();
    const ask = new DataView(new ArrayBuffer(8));
    ask.setBigUint64(0, BigInt(WT_BYTES));
    const writer = stream.writable.getWriter();
    await writer.write(new Uint8Array(ask.buffer));
    await writer.close();
    let bytes = 0;
    let exact = true;
    const reader = stream.readable.getReader();
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      for (let i = 0; i < value.length; i += 4093) exact &&= value[i] === (bytes + i) % 251;
      exact &&= value[value.length - 1] === (bytes + value.length - 1) % 251;
      bytes += value.length;
    }
    const stats = typeof wt.getStats === "function" ? await settle(wt.getStats().then((s) => Object.keys(s).length)) : "absent";
    return { ready: true, bytes, exact: exact && bytes === WT_BYTES, getStatsKeys: stats };
  } finally {
    wt.close();
  }
}

async function webTransport() {
  if (typeof WebTransport !== "function") return { constructor: "absent" };
  const url = q.get("wt");
  const hash = q.get("hash");
  const out = {};
  if (hash) {
    const value = Uint8Array.from(atob(hash), (c) => c.charCodeAt(0));
    out.withHashes = await timeout(90_000, settle(carry(url, { serverCertificateHashes: [{ algorithm: "sha-256", value }] })));
  }
  if (!out.withHashes?.ready) out.byTrust = await timeout(90_000, settle(carry(url)));
  return out;
}

/** The product's client against the product's server: frames 0.. of series-hashes.json, each SHA-256 compared. */
async function seriesFrames(url, certHex) {
  const { TransportSession } = await import("./session.js");
  const hashes = await fetch("series-hashes.json").then((r) => r.json());
  const opened = performance.now();
  let session;
  try {
    session = await TransportSession.connect(url, certHex, { dialMs: 30_000 });
  } catch (e) {
    return { ready: false, ...error(e), afterMs: Math.round(performance.now() - opened) };
  }
  const out = { ready: true, dialMs: Math.round(performance.now() - opened), exactFrames: 0, bytes: 0 };
  try {
    for (const [i, hash] of hashes.entries()) {
      const { bytes } = await session.requestFrame(i);
      const hex = [...new Uint8Array(await crypto.subtle.digest("SHA-256", bytes))].map((b) => b.toString(16).padStart(2, "0")).join("");
      if (hex !== hash) return { ...out, inexactFrame: i };
      out.exactFrames++;
      out.bytes += bytes.length;
    }
    return { ...out, exact: true };
  } catch (e) {
    return { ...out, failedFrame: out.exactFrames, ...error(e) };
  } finally {
    session.close();
  }
}

async function series() {
  const url = q.get("series");
  if (!url) return { asked: false };
  if (typeof WebTransport !== "function") return { constructor: "absent" };
  const hex = [...atob(q.get("hash") ?? "")].map((c) => c.charCodeAt(0).toString(16).padStart(2, "0")).join("");
  const out = { withHashes: await timeout(600_000, settle(seriesFrames(url, hex))) };
  if (!out.withHashes?.ready && q.get("fallback") !== "0") out.byTrust = await timeout(600_000, settle(seriesFrames(url, "")));
  return out;
}

/** What Lockdown Mode turns off, as the product uses it: WebAssembly compiled and run, WebGL2 on a canvas and offscreen. */
async function engine() {
  const wasm = new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0, 1, 5, 1, 96, 0, 1, 127, 3, 2, 1, 0, 7, 5, 1, 1, 102, 0, 0, 10, 6, 1, 4, 0, 65, 42, 11]);
  const gl2 = (canvas) => settle(Promise.resolve().then(() => canvas.getContext("webgl2") !== null));
  return {
    webAssembly: typeof WebAssembly,
    wasmRun: typeof WebAssembly === "object" ? await settle(WebAssembly.instantiate(wasm).then(({ instance }) => instance.exports.f())) : null,
    webgl2Canvas: await gl2(document.createElement("canvas")),
    webgl2Offscreen: typeof OffscreenCanvas === "function" ? await gl2(new OffscreenCanvas(1, 1)) : "absent",
    webTransport: typeof WebTransport, videoDecoder: typeof VideoDecoder, indexedDB: typeof indexedDB,
  };
}

async function storage() {
  const s = navigator.storage;
  if (!s) return { storageManager: "absent" };
  return {
    estimate: await settle(s.estimate().then(({ quota, usage }) => ({ quota, usage }))),
    persistedBefore: await settle(s.persisted()),
    persist: await timeout(10_000, settle(s.persist())),
  };
}

const DB = "features-probe";
function idb(write) {
  return new Promise((resolve, reject) => {
    const open = indexedDB.open(DB, 1);
    open.onupgradeneeded = () => open.result.createObjectStore("kv");
    open.onerror = () => reject(open.error);
    open.onsuccess = () => {
      const tx = open.result.transaction("kv", write ? "readwrite" : "readonly");
      const req = write ? tx.objectStore("kv").put(token, "token") : tx.objectStore("kv").get("token");
      tx.oncomplete = () => resolve(write ? true : req.result ?? null);
      tx.onerror = () => reject(tx.error);
    };
  });
}

async function opfs(write) {
  const root = await navigator.storage.getDirectory();
  if (write) {
    const w = await (await root.getFileHandle("token", { create: true })).createWritable();
    await w.write(token);
    await w.close();
    return true;
  }
  return (await (await root.getFileHandle("token")).getFile()).text();
}

/** Writes the token in each store; on a relaunch (phase=read) reads it back. */
async function kept(write) {
  const cookie = () => document.cookie.split("; ").find((c) => c.startsWith("probe="))?.slice(6) ?? null;
  if (write) await settle(Promise.resolve().then(() => (document.cookie = `probe=${token}; max-age=86400; path=/`)));
  return {
    localStorage: await settle(Promise.resolve().then(() => (write ? (localStorage.setItem("probe", token), true) : localStorage.getItem("probe")))),
    indexedDB: await timeout(10_000, settle(idb(write))),
    cookie: await settle(Promise.resolve().then(cookie)),
    opfs: await timeout(10_000, settle(opfs(write))),
  };
}

async function fullscreen() {
  const el = document.documentElement;
  const request = el.requestFullscreen ?? el.webkitRequestFullscreen;
  const out = {
    fullscreenEnabled: document.fullscreenEnabled ?? null,
    webkitFullscreenEnabled: document.webkitFullscreenEnabled ?? null,
    requestFullscreen: typeof el.requestFullscreen,
    webkitRequestFullscreen: typeof el.webkitRequestFullscreen,
  };
  if (request) out.request = await timeout(3000, settle(Promise.resolve(request.call(el)).then(() => "entered")));
  if (document.fullscreenElement ?? document.webkitFullscreenElement) await settle((document.exitFullscreen ?? document.webkitExitFullscreen).call(document));
  return out;
}

async function seen(id) {
  for (let i = 0; i < 10; i++) {
    const { bytes } = await fetch(`${report}/seen/${id}`, { cache: "no-store" }).then((r) => r.json());
    if (bytes != null) return bytes;
    await sleep(500);
  }
  return null;
}

async function beacon() {
  if (!report) return { error: "no report URL" };
  const body = "x".repeat(BEACON_BYTES);
  const sendBeacon = await settle(navigator.sendBeacon(`${report}/beacon/${token}-b`, body));
  const sendBeaconArrived = await settle(seen(`${token}-b`));
  const keepalive = await settle(fetch(`${report}/beacon/${token}-k`, { method: "POST", body, keepalive: true, mode: "no-cors" }).then(() => true));
  return { sendBeacon, sendBeaconArrived, keepalive, keepaliveArrived: await settle(seen(`${token}-k`)) };
}

const CASES = { av1, webTransport, series, engine, storage, fullscreen, beacon, kept: () => kept(true) };

async function run() {
  const row = {
    route: q.get("route"), round: Number(q.get("round")), phase: q.get("phase") ?? "write", token,
    href: location.href, origin: location.origin, userAgent: navigator.userAgent,
    isSecureContext, crossOriginIsolated: self.crossOriginIsolated ?? null, sharedArrayBuffer: typeof SharedArrayBuffer,
  };
  const only = q.get("cases")?.split(",");
  if (row.phase === "read") row.kept = await settle(kept(false));
  else for (const [name, fn] of Object.entries(CASES)) if (!only || only.includes(name)) row[name] = await settle(fn());
  return row;
}

async function send(row) {
  const text = JSON.stringify(row);
  document.getElementById("row").textContent = JSON.stringify(row, null, 1);
  if (report) await settle(fetch(`${report}/row`, { method: "POST", body: text, mode: "no-cors" }));
  self.webkit?.messageHandlers?.result?.postMessage(text);
  self.probeApp?.save?.(text);
}

run().catch(error).then(send);
