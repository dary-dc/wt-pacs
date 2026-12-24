// node client/view/window.test.mjs — the view's memory window over the real downloader, a stand-in transport and decoders.
import assert from "node:assert/strict";
import { Controller } from "./controller.js";

globalThis.onmessage ??= null;
globalThis.addEventListener ??= () => {};
Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 4 }, configurable: true });

const settle = async () => { for (let k = 0; k < 20; k++) await new Promise((r) => setTimeout(r, 0)); };
/** As `settle`, where no timer is due but the messages to the downloader, each its own task: instant decodes and an unpaused wire. */
const drain = async (w) => {
  do {
    await new Promise((r) => setTimeout(r));
    for (let k = 0; k < 40; k++) await new Promise((r) => setImmediate(r));
  } while (w.posted() > 0);
};

/**
 * A controller over the real downloader on a series of `n` frames in groups of `g`, its window `budget` frames; `wire` counts each frame the
 * transport delivers. A fill pauses before frame `pauseAt` until `resume()`, and any later message ends it, as the server's does (docs/WIRE.md
 * §An ask during a fill). `decodeIn(ms)` makes each later decode take `ms`; `drop()` closes the session and holds the re-dial until the function it returns is called.
 */
async function world(tag, { n, g, budget, pauseAt = -1, decoders }) {
  const wire = [];
  const failed = [];
  const decoded = [];
  let paused = null;
  let fills = 0;
  let decodeMs = 0;
  let closed = null;
  let dialHeld = null;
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
      await dialHeld;
      // The opening run rides the session URL and is served behind the accept.
      if (fill) setTimeout(() => fillFrames(fill.from, fill.to, fill.onFrame));
      return {
        requestFrame: async (i) => (fills++, wire.push(i), { frameIndex: i, bytes: new Uint8Array(4), timing: {} }),
        fillFrames,
        stats: () => ({ closed, lastByteAt: performance.now() }),
        endStream: async () => {},
        releaseWireBuffer() {},
        close() {},
      };
    },
  };
  let c;
  // Each message its own task, as between workers: called in place, an ack would overtake the want sent before it.
  let posted = 0;
  const downloader = (m) => (posted++, new Promise((r) => setTimeout(() => (posted--, r(globalThis.onmessage({ data: m }))))));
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
  return { c, wire, failed, decoded, downloader, posted: () => posted, resume: () => paused?.(), decodeIn: (ms) => (decodeMs = ms), drop };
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

/**
 * A 50-frame series in groups of 8 under a 15-frame budget, stepped forward once then back once: each pass puts each frame on the wire once at
 * most, but for the frames below a window the series' end leaves no room to begin on a keyframe, fewer than a group. docs/client/evidence/nearby-window.md §2
 */
test("a pass over a series in groups puts each frame on the wire once", async () => {
  const n = 50, g = 8;
  const w = await world("pass", { n, g, budget: 15 });
  const forward = await walk(w, Array.from({ length: n }, (_, i) => i));
  const backward = await walk(w, Array.from({ length: n }, (_, i) => n - 1 - i));
  const again = (delivered) => delivered.filter((i, k) => delivered.indexOf(i) !== k);
  assert.ok(once(forward), `forward: ${forward.length} frames on the wire for ${n} steps`);
  assert.ok(again(backward).length < g, `backward, on the wire again: ${again(backward)}`);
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
 * One decoder at frame 19 of group 16, 19 still on a run the want's move ended: an ask landing forgets 19's record, and the keyframe it
 * brings waits for that decoder rather than take it, so 19, asked again, decodes instead of failing as an orphan.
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

/**
 * The window a reader is promised at frame `c` of `n` under a window of `w` frames, for any group length: every frame when `w` ≥ `n`; else `w`
 * frames in one run around `c`, and once the reading direction is set, ⌊(w + 1) / 4⌋ of them behind and the rest ahead, a side the series ends
 * giving its share to the other. `dir` 0 (no direction yet, or a one-step turn) promises the run and its length only. docs/client/evidence/nearby-window.md §1
 */
function promised(c, n, w, dir) {
  if (w >= n) return { ahead: null, behind: null, total: n };
  if (!dir) return { ahead: null, behind: null, total: w };
  const room = { ahead: dir > 0 ? n - 1 - c : c, behind: dir > 0 ? c : n - 1 - c };
  let behind = Math.min(Math.floor((w + 1) / 4), room.behind);
  const ahead = Math.min(w - 1 - behind, room.ahead);
  behind = w - 1 - ahead;
  return { ahead, behind, total: w };
}

/** What is held at `c`: the run of held frames from it each way, in the reading direction `dir` (forward when 0), and every frame held. */
function heldAt(store, c, n, dir) {
  const has = (i) => i >= 0 && i < n && store.has(i);
  const run = (by) => {
    let k = 0;
    while (has(c + by * (k + 1))) k += 1;
    return k;
  };
  const by = dir || 1;
  return { here: has(c), ahead: run(by), behind: run(-by), total: [...store.keys()].length };
}

/** Each place's mismatch with the promise, named: a short window, more than the window, a split other than three ahead for one behind, frames held outside the run. */
function mismatch(p, h) {
  const out = [];
  if (!h.here) out.push("not-here");
  if (h.total < p.total) out.push("short");
  if (h.total > p.total) out.push("over");
  if (h.ahead + h.behind + 1 < h.total) out.push("strays");
  if (p.ahead !== null && (h.ahead !== p.ahead || h.behind !== p.behind)) out.push("split");
  return out;
}

/**
 * At every frame of a 50-frame series, read forward then back, then End, Home, a jump to frame 30 and End, under every window from 4 frames to the series, in groups of 1 and of 8, once each
 * step's frames are here: the frames held are the window promised, in its run, its split once the direction is set, but for one design: reading down in groups of 8
 * the split is not three ahead for one behind at exactly 1 153 places, none of them reading up. `WINDOW_ROWS=1` prints each place and its `?strip=1` cells. docs/client/evidence/nearby-window.md §2
 */
test("the window held at every frame is the one promised", async () => {
  const n = 50;
  const faults = new Map();
  for (const g of [1, 8]) {
    for (let budget = 4; budget <= n; budget++) {
      const w = await world(`promise-${g}-${budget}`, { n, g, budget });
      const path = [...Array.from({ length: n - 1 }, (_, i) => i + 1), ...Array.from({ length: n - 1 }, (_, i) => n - 2 - i), n - 1, 0, 30, n - 1];
      let last = 0, dir = 0, prev = 0;
      for (const c of path) {
        const step = Math.sign(c - prev);
        if (step === last) dir = step;
        const turn = dir !== 0 && step !== dir;
        last = step;
        prev = c;
        w.c.show(c);
        await drain(w);
        const p = promised(c, n, budget, turn ? 0 : dir);
        const h = heldAt(w.c.store, c, n, dir);
        const kinds = mismatch(p, h);
        if (process.env.WINDOW_ROWS) console.log(JSON.stringify({ g, w: budget, c, dir, promised: p, held: h, kinds, strip: w.c.strip().states.join("") }));
        for (const k of kinds) faults.set(`g ${g} ${k}`, [...(faults.get(`g ${g} ${k}`) ?? []), `W ${budget} at ${c}${dir < 0 ? "↓" : "↑"}`]);
      }
    }
  }
  const said = [...faults].map(([k, at]) => `${k}: ${at.length} places, first ${at.slice(0, 3).join(", ")}`);
  assert.deepEqual(said.filter((k) => !k.startsWith("g 8 split: ")), []);
  const design = faults.get("g 8 split") ?? [];
  assert.equal(design.length, 1153, `design, reading down in groups: ${design.length} places`);
  assert.deepEqual(design.filter((at) => !at.endsWith("↓")), [], "design is reading down only");
});

for (const [name, fn] of tests) {
  await fn();
  console.log(`ok ${name}`);
}
