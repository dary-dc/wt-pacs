// node client/view/window.test.mjs — the view's memory window over the real downloader, a stand-in transport and decoders.
import assert from "node:assert/strict";
import { Controller } from "./controller.js";

globalThis.onmessage ??= null;
globalThis.addEventListener ??= () => {};
Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 4 }, configurable: true });

const settle = async () => { for (let k = 0; k < 20; k++) await new Promise((r) => setTimeout(r, 0)); };

/**
 * A controller over the real downloader on a series of `n` frames in groups of `g`, its window `budget` frames; `wire` counts each frame the
 * transport delivers. A fill pauses before frame `pauseAt` until `resume()`, and any later message ends it, as the server's does (docs/WIRE.md
 * §An ask during a fill). `decodeIn(ms)` makes each later decode take `ms`.
 */
async function world(tag, { n, g, budget, pauseAt = -1, pauseAt2 = -1 }) {
  const wire = [];
  const failed = [];
  let paused = null;
  let fills = 0;
  let decodeMs = 0;
  const send = (index, cb) => (wire.push(index), cb({ frameIndex: index, bytes: new Uint8Array(4), timing: {} }));
  const fillFrames = async (from, to, onFrame) => {
    const fill = ++fills;
    for (let i = from; i <= to && fill === fills; i++) {
      if (i === pauseAt || i === pauseAt2) await new Promise((r) => (paused = r));
      if (fill !== fills) return;
      await null;
      send(i, onFrame);
    }
  };
  globalThis.fakeTransport = {
    connect: async (url, certHash, { fill }) => {
      // The opening run rides the session URL and is served behind the accept.
      if (fill) setTimeout(() => fillFrames(fill.from, fill.to, fill.onFrame));
      return {
        requestFrame: async (i) => (fills++, wire.push(i), { frameIndex: i, bytes: new Uint8Array(4), timing: {} }),
        fillFrames,
        stats: () => ({ closed: null, lastByteAt: performance.now() }),
        endStream: async () => {},
        releaseWireBuffer() {},
        close() {},
      };
    },
  };
  let c;
  const downloader = (m) => globalThis.onmessage({ data: m });
  globalThis.Worker = class {
    postMessage(m) {
      if (m.kind === "init") queueMicrotask(() => this.onmessage({ data: { kind: "ready" } }));
      if (m.kind !== "decode") return;
      const decoded = () => {
        const info = { pixels: new Uint8Array(1).buffer, width: 1, height: 1, bits: 8, components: 1, signed: false, min: 0, max: 0, exact: null, stamps: {} };
        c.take({ frameIndex: m.index, info, ack: () => downloader({ kind: "ack", index: m.index, gen: m.gen }) });
        this.onmessage({ data: { kind: "done", index: m.index, gen: m.gen } });
      };
      if (decodeMs) setTimeout(decoded, decodeMs);
      else queueMicrotask(decoded);
    }
    terminate() {}
  };
  globalThis.postMessage = (m) => m.kind === "failed" && failed.push(m);
  await import(`../transport/downloader.js?${tag}`);
  c = new Controller({ meta: { frameCount: n, width: 1, height: 1, lossy: { g } }, fillMode: true, size: { width: 1, height: 1, dpr: 1 }, emit() {}, paint: async () => ({}), budget });
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${tag}`;
  const sent = c.want();
  await downloader({ kind: "start", config: { transport, decoderWorker: "x", survival: false, groupLength: g, frameCount: n, want: sent } });
  await downloader({ kind: "dial", url: "https://x.invalid/", certHash: "ab" });
  c.link({ want: (indices) => (globalThis.wantLog?.push([Math.round(performance.now()), ...indices]), downloader({ kind: "want", indices })), requestFrame() {}, cancel() {} }, sent);
  await settle();
  return { c, wire, failed, resume: () => paused?.(), decodeIn: (ms) => (decodeMs = ms) };
}

/** Steps `path` one frame at a time, each step's frame here before the next: the frames the wire delivered meanwhile, in order. */
async function walk({ c, wire }, path) {
  const before = wire.length;
  for (const i of path) {
    c.show(i);
    await settle();
    assert.ok(c.store.has(i), `frame ${i} is here at its step`);
  }
  return wire.slice(before);
}

const once = (delivered) => new Set(delivered).size === delivered.length;



for (const after of [90]) for (const settleMs of [1500]) {
  const w = await world(`m3-${after}-${settleMs}`, { n: 50, g: 8, budget: 15, pauseAt: 16 });
  await walk(w, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
  w.decodeIn(40);
  w.resume();
  await new Promise((r) => setTimeout(r, after));
  globalThis.wantLog = [];
  const t0 = Math.round(performance.now());
  const at = w.wire.length;
  w.c.show(21);
  await new Promise((r) => setTimeout(r, settleMs));
  console.log(`after=${after} settle=${settleMs} wire since jump: ${w.wire.slice(at)} | store has 24..31: ${[24,25,26,27,28,29,30,31].map((i) => w.c.store.has(i) ? 1 : 0).join("")}`);
  console.log("  wants:", globalThis.wantLog.map((x) => `+${x[0] - t0}:[${x.slice(1)}]`).join(" "));
}
process.exit(0);
