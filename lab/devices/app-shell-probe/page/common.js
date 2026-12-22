export const TIMEOUT_MS = 20_000;

export function within(promise, what) {
  let timer;
  return Promise.race([
    promise,
    new Promise((_, reject) => { timer = setTimeout(() => reject(new Error(`${what}: no answer in ${TIMEOUT_MS} ms`)), TIMEOUT_MS); }),
  ]).finally(() => clearTimeout(timer));
}

export async function attempt(fn) {
  try { return await fn(); } catch (e) { return { error: String(e?.message ?? e) }; }
}

export function queue() {
  const waiting = [], ready = [];
  return {
    push(bytes) { waiting.length ? waiting.shift()(bytes) : ready.push(bytes); },
    next() { return ready.length ? Promise.resolve(ready.shift()) : new Promise((r) => waiting.push(r)); },
  };
}

/** When each chunk of a streamed body reaches the page's reader, against the body's end, in ms from the request. */
export async function streamTiming(path) {
  const t0 = performance.now();
  const reader = (await fetch(path, { cache: "no-store" })).body.getReader();
  const chunks = [];
  for (let r = await reader.read(); !r.done; r = await reader.read()) {
    chunks.push({ atMs: performance.now() - t0, bytes: r.value.length });
  }
  return { chunks, endMs: performance.now() - t0, bytes: chunks.reduce((n, c) => n + c.bytes, 0) };
}

/** The port the app (or a stand-in) posts as "echo-port". */
export const echoPort = new Promise((resolve) => {
  addEventListener("message", (e) => e.data === "echo-port" && resolve(e.ports[0]));
});
