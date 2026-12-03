// The node stand-in for SCROLL-BACKLOG: the real view controller and the real downloader of each arm, decoders that take
// DECODE_MS a frame one at a time, a wire that sends a frame every WIRE_MS; scrolls timed as the phone's cell G-scroll.
//   node scroll.mjs <parent-root> <child-root> <rows.jsonl> <pairs> <g: 1|8> <source: cache|wire>
// Arms: "parent" (its downloader), "child" and "child2" (this one twice, the A/A), interleaved, the order rotated a pair.
import { appendFileSync } from "node:fs";
const [PARENT, CHILD, OUT, PAIRS, G, SOURCE] = process.argv.slice(2);
const N = 50;
const DECODERS = 3;
const DECODE_MS = Number(process.env.DECODE_MS ?? 143);
const WIRE_MS = 100;
const RTT_MS = 30;
const RATES = [5, 9.4, 25];
const STEP_LIMIT_MS = 60_000;

const now = () => performance.timeOrigin + performance.now();
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
globalThis.addEventListener ??= () => {};
globalThis.onmessage ??= null;
globalThis.postMessage ??= () => {};
const { standInRoot } = await import(`${CHILD}/client/transport/opfs-stand-in.mjs`);
const { openCache } = await import(`${CHILD}/client/transport/cache.js`);
const { readFileSync } = await import("node:fs");
globalThis.fetch = async (url) => new Response(readFileSync(String(url).replace(/^file:\/\//, "")));
const { Controller } = await import(`${CHILD}/client/view/controller.js`);
const series = { key: "https://x.invalid/b1", identity: "dbts_b1 view" };

/** A store holding every frame, as a reopen finds it. */
async function fullStore(from = Number(process.env.KEPT_FROM ?? 0)) {
  const root = standInRoot();
  const c = await openCache(series, { root: async () => root });
  for (let i = from; i < Number(process.env.KEPT_TO ?? N); i++) await c.write(i, new Uint8Array(4));
  return root;
}

/** One link: frames one after another, WIRE_MS each; an ask ends the fill and goes first, RTT_MS before its bytes start. */
function wire() {
  let busyUntil = 0;
  let fill = null;
  const slot = (extra = 0) => {
    const t = Math.max(now() + extra, busyUntil) + WIRE_MS;
    busyUntil = t;
    return t - now();
  };
  const frame = (i) => ({ frameIndex: i, bytes: new Uint8Array(4), timing: {} });
  const session = {
      requestFrame: (i, onHead) => {
        fill = null;
        return new Promise((resolve) => setTimeout(() => (onHead?.(), resolve(frame(i))), slot(RTT_MS)));
      },
      fillFrames(from, to, onFrame) {
        const run = (fill = {});
        const next = (i) => i <= to && setTimeout(() => fill === run && (onFrame(frame(i)), next(i + 1)), slot(i === from ? RTT_MS : 0));
        next(from);
      },
      stats: () => ({ closed: null, lastByteAt: performance.now() }),
      endStream: async () => void (fill = null),
      releaseWireBuffer() {},
      close() {},
  };
  // The opening run rides the dial: served behind the accept.
  return { connect: async (url, hash, { fill: opening } = {}) => (opening && session.fillFrames(opening.from, opening.to, opening.onFrame), session) };
}

/** Decoders that each take DECODE_MS a frame, one at a time, and hand the frame to `deliver`. */
function decoders(count, deliver) {
  globalThis.Worker = class {
    constructor() {
      this.chain = Promise.resolve();
    }
    postMessage(m) {
      if (m.kind === "init") queueMicrotask(() => this.onmessage({ data: { kind: "ready" } }));
      if (m.kind !== "decode") return;
      this.chain = this.chain.then(async () => {
        await sleep(DECODE_MS);
        count(m);
        deliver(m);
        this.onmessage({ data: { kind: "done", index: m.index, gen: m.gen, exact: "unchecked" } });
      });
    }
    terminate() {}
  };
}

let worlds = 0;
async function world(root, g) {
  const paints = [];
  const decodes = { all: 0, passed: 0, last: 0 };
  globalThis.fakeTransport = wire();
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${worlds}`;
  Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 8, storage: { getDirectory: async () => root ?? standInRoot() } }, configurable: true });
  const c = new Controller({
    meta: { frameCount: N, width: 2560, height: 3328, bitsStored: 10, codec: "av1", lossy: { g }, exactSeries: "s" },
    fillMode: true,
    size: { width: 400, height: 800, dpr: 1 },
    emit: () => {},
    paint: (f) => (f && paints.push([c.current, now()]), { drawn: now() }),
  });
  const port = { postMessage: () => {} };
  decoders((m) => (decodes.all++, (decodes.last = now()), Math.abs(m.index - c.current) > 7 && decodes.passed++), (m) => c.take({ frameIndex: m.index, info: { pixels: new ArrayBuffer(2), width: 1, height: 1, bits: 10, components: 1, exact: "unchecked", stamps: m.stamps }, ack: () => port.onmessage({ data: { kind: "ack", index: m.index, gen: m.gen } }) }));
  return { c, paints, port, transport, decodes };
}

async function open(root, dl, g) {
  const w = await world(root, g);
  const { c, port } = w;
  await import(`${dl}/client/transport/downloader.js?w=${worlds++}`);
  globalThis.onmessage({ data: { kind: "link", port } });
  const send = (data) => port.onmessage({ data });
  c.issuedAt = now();
  const want = c.want();
  const started = send({ kind: "start", config: { transport: w.transport, survival: false, decoders: DECODERS, decoderWorker: "x", groupLength: g, frameCount: N, want: c.store.want(want, c.decodeFirst), decodeFirst: c.store.askedDecoded, ...(root && { cache: series }) } });
  await send({ kind: "dial", url: "https://x.invalid/", certHash: "ab" });
  await started;
  c.store.downloader = { want: (indices, decodeFirst) => send({ kind: "want", indices, decodeFirst }) };
  c.client = { requestFrame: () => new Promise(() => {}), cancel: async () => {}, fill: () => {} };
  return w;
}

async function until(done, what) {
  for (const t0 = now(); !done(); await sleep(2)) if (now() - t0 > STEP_LIMIT_MS) throw new Error(`${what}: not in ${STEP_LIMIT_MS} ms`);
}

/** No decode for three decode times: each step starts from a settled downloader. */
async function quiet(decodes) {
  await until(() => now() - Math.max(decodes.last, 0) > 3 * DECODE_MS, "a quiet downloader");
}

/** A scroll through `frames`, a step every `everyMs`: frames painted on the way, the longest wait between paints, the last step to its picture. */
async function scroll({ c, paints, decodes }, frames, everyMs) {
  const from = paints.length;
  const d0 = { ...decodes };
  const t0 = now();
  let lastStep = 0;
  for (const [k, i] of frames.entries()) {
    const wait = t0 + k * everyMs - now();
    if (wait > 0) await sleep(wait);
    lastStep = now();
    c.show(i);
  }
  const last = frames.at(-1);
  await until(() => paints.slice(from).some(([i]) => i === last), `frame ${last} painted`);
  const seen = paints.slice(from);
  const lastPaint = seen.find(([i]) => i === last)[1];
  const times = [t0, ...seen.map(([, t]) => t).filter((t) => t <= lastPaint)];
  const longest = Math.max(...times.slice(1).map((t, k) => t - times[k]));
  await quiet(decodes);
  return { decodes: decodes.all - d0.all, passed: decodes.passed - d0.passed, painted: new Set(seen.filter(([, t]) => t <= lastPaint).map(([i]) => i)).size, longestMs: longest, lastMs: lastPaint - lastStep };
}

async function run(arm, g) {
  const root = SOURCE !== "wire" ? await fullStore() : null;
  const w = await open(SOURCE !== "wire" ? root : standInRoot(), arm === "parent" ? PARENT : CHILD, g);
  const t0 = w.c.issuedAt;
  await until(() => w.paints.length > 0, "the first picture");
  const firstMs = w.paints[0][1] - t0;
  await until(() => w.c.fillMs !== null, "the fill");
  await quiet(w.decodes);
  const row = { arm, g, source: SOURCE, keptFrom: Number(process.env.KEPT_FROM ?? 0), firstMs, fillMs: w.c.fillMs, scrolls: [] };
  if (process.env.FILL_ONLY) { w.port.onmessage({ data: { kind: "close" } }); return row; }
  for (const rate of RATES) {
    for (const dir of ["f", "b"]) {
      const frames = dir === "f" ? Array.from({ length: N - 1 }, (_, k) => k + 1) : Array.from({ length: N - 1 }, (_, k) => N - 2 - k);
      row.scrolls.push({ rate, dir, ...(await scroll(w, frames, 1000 / rate)) });
    }
  }
  const at = now();
  const from = w.paints.length;
  w.c.show(25);
  await until(() => w.paints.slice(from).some(([i]) => i === 25), "the jump");
  row.jumpMs = w.paints.slice(from).find(([i]) => i === 25)[1] - at;
  w.port.onmessage({ data: { kind: "close" } });
  return row;
}

const arms = ["parent", "child", "child2"];
for (let k = 0; k < Number(PAIRS); k++) {
  const order = arms.slice(k % 3).concat(arms.slice(0, k % 3));
  for (const arm of order) appendFileSync(OUT, JSON.stringify({ pair: k, ...(await run(arm, Number(G))) }) + "\n");
}
process.exit(0);
