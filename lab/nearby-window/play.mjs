// node lab/nearby-window/play.mjs G W STEP_MS DECODE_MS DECODERS [TREE] — a play over the view's memory window: window.test.mjs's world (the real
// downloader and controller, a stand-in transport and decoders) at TREE (default this one). docs/client/evidence/nearby-window.md §3
const tree = process.argv[7] ?? new URL("../..", import.meta.url).pathname;
const { Controller } = await import(`${tree}/client/view/controller.js`);

globalThis.onmessage ??= null;
globalThis.addEventListener ??= () => {};
Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 4 }, configurable: true });

const settle = async () => { for (let k = 0; k < 20; k++) await new Promise((r) => setTimeout(r, 0)); };
/** As `settle`, where no timer is due: instant decodes and an unpaused wire. */
const drain = async () => { for (let k = 0; k < 40; k++) await new Promise((r) => setImmediate(r)); };

/**
 * A controller over the real downloader on a series of `n` frames in groups of `g`, its window `budget` frames; `wire` counts each frame the
 * transport delivers. A fill pauses before frame `pauseAt` until `resume()`, and any later message ends it, as the server's does (docs/WIRE.md
 * §An ask during a fill). `decodeIn(ms)` makes each later decode take `ms`.
 */
async function world(tag, { n, g, budget, pauseAt = -1, decoders }) {
  const wire = [];
  const failed = [];
  const decoded = [];
  let paused = null;
  let fills = 0;
  let decodeMs = 0;
  const send = (index, cb) => (wire.push(index), cb({ frameIndex: index, bytes: new Uint8Array(4), timing: {} }));
  const fillFrames = async (from, to, onFrame) => {
    const fill = ++fills;
    for (let i = from; i <= to && fill === fills; i++) {
      if (i === pauseAt) await new Promise((r) => (paused = r));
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
      const decode = () => {
        decoded.push(m.index);
        const info = { pixels: new Uint8Array(1).buffer, width: 1, height: 1, bits: 8, components: 1, signed: false, min: 0, max: 0, exact: null, stamps: {} };
        c.take({ frameIndex: m.index, info, ack: () => downloader({ kind: "ack", index: m.index }) });
        this.onmessage({ data: { kind: "done", index: m.index } });
      };
      if (decodeMs) setTimeout(decode, decodeMs);
      else queueMicrotask(decode);
    }
    terminate() {}
  };
  globalThis.postMessage = (m) => m.kind === "failed" && failed.push(m);
  await import(`${tree}/client/transport/downloader.js?${tag}`);
  c = new Controller({ meta: { frameCount: n, width: 1, height: 1, lossy: { g } }, decode: Infinity, size: { width: 1, height: 1, dpr: 1 }, emit() {}, paint: async () => ({}), budget });
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${tag}`;
  const sent = c.want();
  await downloader({ kind: "start", config: { transport, decoderWorker: "x", survival: false, decoders, groupLength: g, frameCount: n, want: sent } });
  await downloader({ kind: "dial", url: "https://x.invalid/", certHash: "ab" });
  c.store.want(sent);
  c.store.link({ want: (indices) => downloader({ kind: "want", indices }) }, sent);
  await settle();
  return { c, wire, failed, decoded, downloader, resume: () => paused?.(), decodeIn: (ms) => (decodeMs = ms) };
}


const [g, budget, stepMs, decodeMs, decoders] = process.argv.slice(2, 7).map(Number);
const n = 50;
const w = await world("play", { n, g, budget, decoders });
w.decodeIn(decodeMs);
const at = { c: 0 };
const late = [];
const shown = [];
const realTake = w.c.take.bind(w.c);
w.c.take = (f) => { if (Math.sign(f.frameIndex - at.c) < 0) late.push([f.frameIndex, at.c]); realTake(f); };
for (let c = 1; c < 40; c++) {
  at.c = c;
  w.c.show(c);
  shown.push([c, w.c.store.has(c)]);
  await new Promise((r) => setTimeout(r, stepMs));
}
const missed = shown.filter(([, h]) => !h).length;
const ahead = (() => { let k = 0; while (w.c.store.has(39 + k + 1)) k++; return k; })();
console.log(JSON.stringify({ g, budget, stepMs, decodeMs, tree: process.argv[7] ? "given" : "this", decoders: decoders || 3, steps: shown.length, notHeldAtStep: missed, decodedBehindReader: late.length, firstLate: late.slice(0, 8), heldAheadAt39: ahead, held: [...w.c.store.keys()].sort((a,b)=>a-b).join() }));
process.exit(0);
