// node client/view/window.test.mjs — the view's memory window over the real downloader, a stand-in transport and decoders.
import assert from "node:assert/strict";
import { Controller } from "./controller.js";

globalThis.onmessage ??= null;
globalThis.addEventListener ??= () => {};
Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 4 }, configurable: true });

const settle = async () => { for (let k = 0; k < 20; k++) await new Promise((r) => setTimeout(r, 0)); };

/**
 * A controller over the real downloader on a series of `n` frames in groups of `g`, its window `budget` frames; `wire` counts each frame the
 * transport delivers. A list's frames are written once a connection but for its `resend`, and a list pauses before frame `pauseAt` until
 * `resume()`; a later list replaces it, as the server's does (docs/WIRE.md §The list). `decodeIn(ms)` makes each later decode take `ms`; `drop()` closes the session and holds the re-dial until the function it returns is called.
 */
async function world(tag, { n, g, budget, pauseAt = -1, decoders }) {
  const wire = [];
  const failed = [];
  const decoded = [];
  let paused = null;
  let lists = 0;
  let decodeMs = 0;
  let closed = null;
  let dialHeld = null;
  const send = (index, cb) => (wire.push(index), cb({ frameIndex: index, bytes: new Uint8Array(4), timing: {} }));
  const frames = (order) => order.flatMap(([a, b]) => Array.from({ length: Math.abs(b - a) + 1 }, (_, k) => (a <= b ? a + k : a - k)));
  const serve = (written) => async (order, resend, onFrame) => {
    const list = ++lists;
    for (const i of resend) written.delete(i);
    for (const i of frames(order)) {
      if (written.has(i)) continue;
      if (i === pauseAt) await new Promise((r) => ((paused = r), (pauseAt = -1)));
      if (list !== lists) return;
      written.add(i);
      await null;
      send(i, onFrame);
    }
  };
  globalThis.fakeTransport = {
    connect: async (url, certHash, { list }) => {
      await dialHeld;
      const want = serve(new Set());
      // The opening list rides the session URL and is served behind the accept.
      if (list) setTimeout(() => want([[list.from, list.to]], [], list.onFrame));
      return {
        want,
        stats: () => ({ closed, lastByteAt: performance.now() }),
        releaseWireBuffer() {},
        close() {},
      };
    },
  };
  let c;
  // Each message its own task, as between workers: called in place, an ack would overtake the want sent before it.
  const downloader = (m) => new Promise((r) => setTimeout(() => r(globalThis.onmessage({ data: m }))));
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
  await import(`../transport/downloader.js?${tag}`);
  c = new Controller({ meta: { frameCount: n, width: 1, height: 1, lossy: { g } }, decode: Infinity, size: { width: 1, height: 1, dpr: 1 }, emit() {}, paint: async () => ({}), budget });
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${tag}`;
  const sent = c.want();
  await downloader({ kind: "start", config: { transport, decoderWorker: "x", survival: false, decoders, groupLength: g, frameCount: n, want: sent } });
  await downloader({ kind: "dial", url: "https://x.invalid/", certHash: "ab" });
  c.store.want(sent);
  c.store.link({ want: (indices) => downloader({ kind: "want", indices }) }, sent);
  await settle();
  const drop = () => {
    let release;
    closed = "dropped";
    dialHeld = new Promise((r) => (release = r));
    return () => ((closed = null), (dialHeld = null), release());
  };
  return { c, wire, failed, decoded, downloader, resume: () => paused?.(), decodeIn: (ms) => (decodeMs = ms), drop };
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
const tests = [];
const test = (name, fn) => tests.push([name, fn]);

/** A 50-frame series in groups of 8 under a 15-frame budget, stepped forward once then back once: each pass puts each frame on the wire once at most. docs/client/evidence/what-a-view-asks-for.md, *M, the budget* */
test("a pass over a series in groups puts each frame on the wire once", async () => {
  const n = 50;
  const w = await world("pass", { n, g: 8, budget: 15 });
  const forward = await walk(w, Array.from({ length: n }, (_, i) => i));
  const backward = await walk(w, Array.from({ length: n }, (_, i) => n - 1 - i));
  assert.ok(once(forward), `forward: ${forward.length} frames on the wire for ${n} steps`);
  assert.ok(once(backward), `backward: ${backward.length} frames on the wire for ${n} steps`);
});

/** Steps while the session re-dials, its frames still decoding: a want held by the dial is not applied after the acks sent behind it, so no acknowledged frame is asked again. docs/client/evidence/nearby-small-window.md */
test("a want held by a re-dial asks no acknowledged frame again", async () => {
  for (const budget of [16, 32]) {
    const w = await world(`redial-${budget}`, { n: 64, g: 8, budget });
    w.decodeIn(20);
    for (let i = 1; i <= 12; i++) {
      w.c.show(i);
      await new Promise((r) => setTimeout(r));
    }
    const redial = w.drop();
    for (let i = 13; i <= 24; i++) {
      w.c.show(i);
      await new Promise((r) => setTimeout(r, 5));
    }
    await new Promise((r) => setTimeout(r, 200));
    redial();
    await new Promise((r) => setTimeout(r, 1000));
    assert.ok(once(w.wire), `W = ${budget}, frames on the wire: ${w.wire}`);
    assert.ok(w.c.store.has(24), `W = ${budget}, the last step's frame is here`);
  }
});

/** Frames asked one by one, not as a run, while the session re-dials: once it is back, they are asked. */
test("a want held by a re-dial is served once the session is back", async () => {
  const w = await world("redial-asks", { n: 50, g: 1, budget: 15 });
  const redial = w.drop();
  const served = w.downloader({ kind: "want", indices: [40, 42] });
  await settle();
  redial();
  await served;
  await settle();
  assert.ok(w.wire.includes(40) && w.wire.includes(42), `frames on the wire: ${w.wire}`);
});

/** A reader rocking across a group boundary holds both groups: past the first, nothing crosses the wire again. */
test("a sawtooth across a group boundary fetches no group twice", async () => {
  const w = await world("sawtooth", { n: 50, g: 8, budget: 15 });
  await walk(w, [8, 16, 23]);
  const rocking = await walk(w, [24, 23, 24, 23, 24, 23]);
  assert.ok(once(rocking), `rocking over 23|24: ${rocking}`);
});

/** A reader rocking one frame back and forth over any adjacent pair, reached from either side, fetches no frame twice: at W = 15 and 24 over 50 frames (two and three groups), and at `dbts_c1`'s W = 54 over 69 (six, an even count over two). */
test("rocking over any adjacent pair fetches no frame twice", async () => {
  for (const [n, budget] of [[50, 15], [50, 24], [69, 54]]) {
    const w = await world(`rock-${budget}`, { n, g: 8, budget });
    for (const pairs of [Array.from({ length: n - 1 }, (_, i) => [i, i + 1]), Array.from({ length: n - 1 }, (_, i) => [n - 1 - i, n - 2 - i])]) {
      for (const [from, to] of pairs) {
        await walk(w, [from]);
        const rocking = await walk(w, [to, from, to, from, to, from]);
        assert.ok(once(rocking), `W = ${budget}, rocking over ${from}|${to}: ${rocking}`);
      }
    }
  }
});

/** On a backward pass at W = 15, G = 8, the group behind is on the wire at least G − 1 steps before the reader reaches its last frame: the neighbour group is the one the reader moves toward. */
test("a backward pass wants the group behind G − 1 steps ahead of its last frame", async () => {
  const n = 50, g = 8;
  const w = await world("behind", { n, g, budget: 15 });
  await walk(w, Array.from({ length: n }, (_, i) => i));
  const path = Array.from({ length: n }, (_, i) => n - 1 - i);
  const stepOf = new Map();
  for (const [s, i] of path.entries()) for (const f of await walk(w, [i])) if (!stepOf.has(f)) stepOf.set(f, s);
  for (let last = g - 1; last < n - g; last += g) {
    if (!stepOf.has(last)) continue;
    const lead = path.indexOf(last) - stepOf.get(last);
    assert.ok(lead >= g - 1, `frame ${last}, its group's last, on the wire ${lead} steps before it is reached`);
  }
});

/** A group still on the wire when the reader enters it, the want moving on: the frames of it already here are not asked again, and none fails. */
test("a group in flight when the want moves is not asked again from its keyframe", async () => {
  const w = await world("in-flight", { n: 50, g: 8, budget: 15, pauseAt: 20 });
  await walk(w, Array.from({ length: 19 }, (_, i) => i + 1));
  w.resume();
  await walk(w, [20, 21, 22, 23]);
  assert.ok(once(w.wire), `frames on the wire: ${w.wire}`);
  assert.deepEqual(w.failed.map((m) => m.reason), []);
});

/** A jump into a group whose frames are here but still decoding, at 40 ms a decode: none of the group crosses the wire again, the frames it already acknowledged included, and the want after it is served. */
test("a group still decoding when the want moves is not asked again from its keyframe", async () => {
  for (const after of [45, 60, 90]) {
    const w = await world(`decoding-${after}`, { n: 50, g: 8, budget: 15, pauseAt: 16 });
    await walk(w, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
    w.decodeIn(40);
    w.resume();
    await new Promise((r) => setTimeout(r, after));
    w.c.show(21);
    await new Promise((r) => setTimeout(r, 1500));
    assert.ok(once(w.wire), `jump at ${after} ms, frames on the wire: ${w.wire}`);
    assert.deepEqual(w.failed.map((m) => m.reason), []);
    for (let i = 21; i < 32; i++) assert.ok(w.c.store.has(i), `jump at ${after} ms, frame ${i} is here`);
  }
});

/**
 * One decoder at frame 19 of group 16, 19 not yet written when the want moves: the keyframe the new list brings waits for that decoder
 * rather than take it, so 19, listed again, decodes instead of failing as an orphan.
 */
test("a decoder owed the rest of a wanted group takes no keyframe meanwhile", async () => {
  const w = await world("group-hold", { n: 50, g: 8, budget: 15, pauseAt: 19, decoders: 1 });
  await w.downloader({ kind: "want", indices: [16, 17, 18, 19, 20, 21, 22, 23] });
  await settle();
  await w.downloader({ kind: "want", indices: [32, 33, 34, 35, 36, 37, 38, 39, 19, 20, 21, 22, 23] });
  await new Promise((r) => setTimeout(r, 200));
  assert.deepEqual(w.failed.map((m) => `${m.index}: ${m.reason}`), []);
  for (const i of [19, 20, 21, 22, 23, 32, 39]) assert.ok(w.decoded.includes(i), `frame ${i} decoded: ${w.decoded}`);
});

for (const [name, fn] of tests) {
  await fn();
  console.log(`ok ${name}`);
}
