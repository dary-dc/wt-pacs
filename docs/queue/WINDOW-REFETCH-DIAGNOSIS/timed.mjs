// A timed stand-in: one frame on the wire every `perFrame` ms; any message ends a running fill (docs/WIRE.md §An ask during a fill).
import { Controller } from "../client/view/controller.js";
globalThis.onmessage ??= null;
globalThis.addEventListener ??= () => {};
Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 4 }, configurable: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export async function world(tag, { n, g, budget, perFrame = 74, oneWay = 35, decodeMs = 20, log = false }) {
  const wire = []; const t0 = performance.now(); const T = () => Math.round(performance.now() - t0);
  const inbox = []; let fill = null; let busy = false;
  const deliver = (i, cb) => setTimeout(() => { wire.push({ i, t: T() }); if (log) console.log(T(), "frame", i); cb(i); }, oneWay);
  async function serve() {
    if (busy) return; busy = true;
    while (inbox.length || fill) {
      if (inbox.length) {
        const m = inbox.shift();
        if (m.kind === "ask") { fill = null; await sleep(perFrame); deliver(m.i, m.cb); continue; }
        fill = m; continue;
      }
      const i = fill.next++;
      const f = fill; if (i >= fill.to) fill = null;
      await sleep(perFrame); deliver(i, (j) => f.onFrame({ frameIndex: j, bytes: new Uint8Array(4), timing: {} }));
    }
    busy = false;
  }
  const send = (m) => setTimeout(() => { if (log) console.log(T(), "msg", m.kind, m.i ?? `${m.from}..${m.to}`); inbox.push(m); serve(); }, oneWay);
  globalThis.fakeTransport = {
    connect: async (url, certHash, { fill }) => {
      if (fill) send({ kind: "fill", from: fill.from, to: fill.to, next: fill.from, onFrame: fill.onFrame });
      return {
        requestFrame: (i) => new Promise((res) => send({ kind: "ask", i, cb: (j) => res({ frameIndex: j, bytes: new Uint8Array(4), timing: {} }) })),
        fillFrames: (from, to, onFrame) => send({ kind: "fill", from, to, next: from, onFrame }),
        stats: () => ({ closed: null, lastByteAt: performance.now() }),
        endStream: async () => {}, releaseWireBuffer() {}, close() {},
      };
    },
  };
  let c;
  const downloader = (m) => globalThis.onmessage({ data: m });
  globalThis.Worker = class {
    #q = Promise.resolve();
    static n = 0; id = Worker.n++;
    postMessage(m) {
      if (m.kind === "decode" && log) console.log(T(), "decoder", this.id, "takes", m.index);
      if (m.kind === "init") queueMicrotask(() => this.onmessage({ data: { kind: "ready" } }));
      if (m.kind !== "decode") return;
      this.#q = this.#q.then(() => sleep(decodeMs)).then(() => {
        const info = { pixels: new Uint8Array(1).buffer, width: 1, height: 1, bits: 8, components: 1, signed: false, min: 0, max: 0, exact: null, stamps: {} };
        c.take({ frameIndex: m.index, info, ack: () => downloader({ kind: "ack", index: m.index, gen: m.gen }) });
        this.onmessage({ data: { kind: "done", index: m.index, gen: m.gen } });
      });
    }
    terminate() {}
  };
  globalThis.postMessage = (m) => m.kind === "failed" && console.error("downloader:", m);
  await import(`../client/transport/downloader.js?${tag}`);
  c = new Controller({ meta: { frameCount: n, width: 1, height: 1, lossy: { g } }, fillMode: true, size: { width: 1, height: 1, dpr: 1 }, emit() {}, paint: async () => ({}), budget });
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${tag}`;
  const sent = c.want();
  await downloader({ kind: "start", config: { transport, decoderWorker: "x", survival: false, groupLength: g, frameCount: n, want: sent } });
  await downloader({ kind: "dial", url: "https://x.invalid/", certHash: "ab" });
  c.link({ want: (indices) => downloader({ kind: "want", indices }), requestFrame() {}, cancel() {} }, sent);
  return { c, wire, T };
}
/** Steps `path` at `dwell` ms after each frame is here: the waits (frame, ms) and the wire meanwhile. */
export async function walk({ c, wire, T }, path, dwell) {
  const before = wire.length; const waits = [];
  for (const i of path) {
    c.show(i);
    const s = T();
    while (!c.store.has(i)) await sleep(2);
    if (T() - s > 5) waits.push([i, T() - s]);
    await sleep(dwell);
  }
  return { waits, frames: wire.slice(before).map((w) => w.i) };
}
