// node client/view/controller.test.mjs — the controller and the frame store, with a recording paint and a fake downloader client.
import assert from "node:assert/strict";
import { asPainted, Controller, decodedBytes, decodedCount, memoryWindow, openingWant, wantOrder } from "./controller.js";
import { PRESETS } from "./presets.js";
import { windowTable } from "../paint/voi.js";

const tests = [];
const test = (name, fn) => tests.push([name, fn]);

/** A 3×2 grey frame of `bits` bits whose samples are their own index, 0 to 5, row by row. */
const frame = (i, bits = 16) => ({
  frameIndex: i,
  info: { pixels: new Uint16Array([0, 1, 2, 3, 4, 5]).buffer, width: 3, height: 2, bits, components: 1, signed: false, min: 0, max: 5, exact: true, stamps: {} },
});

/** A controller on a series of `frames`, its paints and the client's calls recorded; `held` frames already here; `wants`, the misses the store sends its downloader. */
function rig({ frames = 4, held = [], decode = Infinity, budget, wants, paint, lossy, level, bitsStored, channels, bits, width = 3, height = 2, window = { center: [3], width: [6] }, retryMs } = {}) {
  const painted = [];
  const calls = [];
  const events = [];
  const c = new Controller({
    meta: { frameCount: frames, width, height, bitsStored, channels, ...(window && { window }), ...(lossy && { codec: "av1", lossy, exactSeries: "s" }), ...(level && { resolutionPreview: { level } }) },
    decode,
    size: { width: 2, height: 3, dpr: 1 },
    emit: (type, e) => events.push([type, e]),
    paint: paint ?? ((f, display) => (painted.push({ f, display }), { uploaded: painted.at(-2)?.f !== f })),
    budget,
    retryMs,
  });
  c.client = {
    requestFrame: (i) => (calls.push(`ask ${i}`), Promise.resolve(frame(i))),
    cancel: () => (calls.push("cancel"), Promise.resolve()),
    fill: (all) => calls.push(`fill ${all}`),
  };
  for (const i of held) c.take(frame(i, bits));
  if (wants) c.store.downloader = { want: (misses) => wants.push(misses.join()) };
  return { c, painted, calls, events };
}

/** A decoded frame is one byte a sample at 8 bits or in colour, else two; the window is the whole frames of 256 MiB, unbounded with no size. */
test("a decoded frame's bytes size the memory window", () => {
  assert.equal(decodedBytes({ width: 2457, height: 1890, bitsStored: 10 }), 2457 * 1890 * 2);
  assert.equal(decodedBytes({ width: 640, height: 480, bitsStored: 8 }), 640 * 480);
  assert.equal(decodedBytes({ width: 640, height: 480, channels: 3, bitsStored: 8 }), 640 * 480 * 3);
  assert.equal(memoryWindow({ width: 2457, height: 1890, bitsStored: 10 }), Math.floor(2 ** 28 / (2457 * 1890 * 2)));
  assert.ok(Number.isNaN(decodedBytes({ bitsStored: 16 })));
  assert.equal(memoryWindow({ bitsStored: 16 }), Infinity);
});

/** A decoded frame larger than the 256 MiB budget, 12000² at 16 bits, still gets a window of one: the opening want is frame 0, not empty. */
test("a frame over the budget is held alone", () => {
  const meta = { width: 12000, height: 12000, bitsStored: 16 };
  assert.equal(memoryWindow(meta), 1);
  for (const preset of Object.values(PRESETS)) assert.deepEqual(openingWant(500, preset, memoryWindow(meta)), [0]);
});

/** A window change paints the current frame again from the same frame object: nothing moves, nothing is asked. */
test("a window change repaints the same frame with the new window", async () => {
  const { c, painted, calls } = rig({ held: [0] });
  await c.repaint();
  await c.setDisplay({ window: { center: 10, width: 4, function: "LINEAR" } });
  assert.equal(painted.at(-1).f, painted.at(-2).f);
  assert.deepEqual(painted.at(-1).display.voi, { center: 10, width: 4, function: "LINEAR" });
  assert.deepEqual(calls, []);
  await c.setDisplay({ window: null });
  assert.deepEqual(painted.at(-1).display.voi, { center: 3, width: 6, function: "LINEAR" });
});

/** A frame's first paint and the first exact frame are timed at the draw's own end, where the paint gives one. */
test("a paint's own end times the frame's first paint", async () => {
  const { c } = rig({ held: [0], paint: () => ({ uploaded: true, drawn: 1234 }) });
  c.issuedAt = 1000;
  await c.repaint();
  assert.equal(c.store.get(0).painted, 1234);
  assert.equal(c.firstShownMs, 234);
});

/** Every paint's `shown` carries its draw from the dial's issue, the view's as well as the exact frame's; the first exact stamp stays the exact one's. */
test("each paint's shown event carries its draw time", async () => {
  const lossyFrame = (i) => ({ ...frame(i), info: { ...frame(i).info, exact: "unchecked" } });
  const { c, events } = rig({ paint: () => ({ uploaded: true, drawn: 1500 }) });
  c.issuedAt = 1000;
  c.take(lossyFrame(0));
  await c.repaint();
  const shown = events.findLast(([t]) => t === "shown")[1];
  assert.equal(shown.drawnMs, 500);
  assert.equal(shown.firstShownMs, null);
});

/** A display change before the current frame is held does not leave the paint in flight: the frame is painted when it comes. */
test("a repaint with no frame held does not stop the next paint", async () => {
  const { c, painted } = rig();
  await c.setDisplay({ window: { center: 1, width: 2, function: "LINEAR" } });
  assert.equal(painted.length, 0);
  c.take(frame(0));
  await c.repaint();
  assert.equal(painted.at(-1)?.f, c.store.get(0));
});

/** A frame arriving twice is counted and painted once. */
test("a frame already here is not taken again", async () => {
  const { c, painted, events } = rig({ held: [0] });
  await c.repaint();
  const before = painted.length;
  c.take(frame(0));
  await new Promise(setImmediate);
  assert.equal(c.received, 1);
  assert.equal(events.filter(([t]) => t === "progress").length, 1);
  assert.equal(painted.length, before);
});

/** Past its budget the store lets go of the frame farthest from the current one. */
test("the memory window lets the farthest frame go", async () => {
  const { c } = rig({ budget: 2 });
  for (const i of [0, 1, 3]) c.take(frame(i));
  assert.deepEqual([...c.store.keys()].sort(), [0, 1]);
  c.show(3);
  c.take(frame(3));
  assert.deepEqual([...c.store.keys()].sort(), [1, 3]);
});

/** Given no budget, the view holds the whole frames of the series that fit in 256 MiB: 8 of 4096² at 12 bits, 16 at 8 bits, 14 of 3000² at 12 bits. */
test("the memory window defaults to 256 MiB of the series' frames", () => {
  for (const [side, bitsStored, held] of [[4096, 12, 8], [4096, 8, 16], [3000, 12, 14]]) {
    const { c } = rig({ frames: 20, width: side, height: side, bitsStored });
    for (let i = 0; i < 20; i++) c.take(frame(i));
    assert.deepEqual([...c.store.keys()].sort((a, b) => a - b), Array.from({ length: held }, (_, i) => i), `${side}² at ${bitsStored} bits`);
  }
});

/** A colour series counts three one-byte samples a pixel, as it is decoded at any depth: 291 frames of 640×480×3 in 256 MiB, where a grey one at 12 bits holds 436. */
test("the memory window counts a colour frame's three samples", () => {
  for (const [channels, bitsStored, held] of [[3, 8, 291], [3, 16, 291], [1, 12, 436]]) {
    const { c } = rig({ frames: 500, width: 640, height: 480, bitsStored, channels });
    assert.equal(c.want().length, held, `${channels} channels at ${bitsStored} bits`);
  }
});

/** Metadata without the frame's size bounds nothing: the whole series is wanted and held. */
test("the memory window without the frame's size is the whole series", () => {
  const c = new Controller({ meta: { frameCount: 5 }, decode: Infinity, size: { width: 2, height: 3, dpr: 1 }, emit: () => {}, paint: () => ({}) });
  assert.deepEqual(c.want(), [0, 1, 2, 3, 4]);
});

/** A series over its window: the fill wants the window alone, nearest first, a frame held ranked one nearer. */
test("the fill of a series over the window wants the window alone", () => {
  const { c } = rig({ frames: 10, budget: 4 });
  assert.deepEqual(c.want(), [0, 1, 2, 3]);
  c.current = 5;
  assert.deepEqual(c.want(), [5, 6, 4, 3]);
  assert.deepEqual(rig({ frames: 4, budget: 4 }).c.want(), [0, 1, 2, 3]);
});

/** A series over its window: once two steps agree, the window runs three ahead of the reader for each one behind, each step asking the frame entering it, and every frame asked is kept on arrival. */
test("a step past the window asks only what the window keeps", async () => {
  const wants = [];
  const { c } = rig({ frames: 10, budget: 4, wants });
  const deliver = () => wants.at(-1).split(",").map(Number).forEach((i) => (c.take(frame(i)), assert.ok(c.store.has(i), `frame ${i} kept`)));
  c.show(0);
  deliver();
  for (const s of [1, 2, 3, 4, 5]) {
    const sent = wants.length;
    c.show(s);
    if (wants.length > sent) deliver();
  }
  assert.deepEqual(wants, ["0,1,2,3", "4", "5", "6", "7"]);
});

/** A frame asked outside the window does not count toward the fill: its time waits for the window's frames, and progress counts those held. */
test("the fill's progress counts the window's frames, not arrivals", async () => {
  const { c, events } = rig({ frames: 10, budget: 4 });
  for (const i of [0, 1, 2]) c.take(frame(i));
  c.show(8);
  c.take(frame(8));
  assert.equal(c.fillMs, null);
  assert.equal(events.filter(([t]) => t === "progress").at(-1)[1].have, 1);
});

/** A step's frame is held once it has a picture, and the opening fill runs until the window's frames are here, after which a frame past them is not held. */
test("whereOf tells a step's frame held or not, and the opening fill running or not", () => {
  const { c } = rig({ frames: 10, budget: 4 });
  c.take(frame(0));
  assert.deepEqual([c.whereOf(0), c.whereOf(1)], [{ i: 0, held: true, filling: true }, { i: 1, held: false, filling: true }]);
  for (const i of [1, 2, 3]) c.take(frame(i));
  assert.deepEqual(c.whereOf(8), { i: 8, held: false, filling: false });
});

/** Under one frame at a time no opening fill runs, so a step's frame is never told in it, before a take or after. */
test("whereOf under one frame at a time tells no opening fill", () => {
  const { c } = rig({ frames: 10, decode: 1 });
  assert.deepEqual(c.whereOf(1), { i: 1, held: false, filling: false });
  c.take(frame(0));
  assert.deepEqual(c.whereOf(1), { i: 1, held: false, filling: false });
});

/** Over the window, the fill is the window's: its time is taken, and progress reports it whole, once the window's frames are here. */
test("the fill of a series over the window ends with the window", () => {
  const { c, events } = rig({ frames: 10, budget: 4 });
  for (const i of [0, 1, 2]) c.take(frame(i));
  assert.equal(c.fillMs, null);
  c.take(frame(3));
  assert.notEqual(c.fillMs, null);
  assert.deepEqual(events.filter(([t]) => t === "progress").at(-1)[1].total, 4);
});

/** A frame refused and a frame failing its check each end their part of the fill, whichever comes last: it ends, and its progress says how many failed. */
test("a fill with failed frames ends and counts them", () => {
  const bad = (i) => Object.assign(frame(i), { info: { ...frame(i).info, exact: false, reason: "htj2k gave 1, not 2" } });
  const failures = [(c) => c.refused(1, "undecodable: the decoder refused the codestream"), (c) => c.take(bad(3))];
  for (const order of [failures, [...failures].reverse()]) {
    const { c, events } = rig({ frames: 4 });
    c.take(frame(0));
    c.take(frame(2));
    order[0](c);
    assert.equal(c.fillMs, null);
    order[1](c);
    assert.notEqual(c.fillMs, null);
    const last = events.filter(([t]) => t === "progress").at(-1)[1];
    assert.deepEqual([last.have, last.failed, last.total, last.fillMs], [2, 2, 4, c.fillMs]);
  }
});

/**
 * The one order: the current frame, its group, then nearest first on each side; still, the two sides in turn, the later
 * first, a held group a frame nearer; moving, three ahead for each one behind, one behind from a window of three, a side
 * that ends giving its share to the other, and the held groups first. Mutants: lab/view-dk/mutants.txt.
 */
test("one order: nearest first on each side, three ahead for each one behind while moving", () => {
  const groupsOf = (order) => [...new Set(order.map((i) => i >> 3))].join();
  assert.deepEqual(wantOrder(20, 50, 1).slice(0, 5), [20, 21, 19, 22, 18]);
  assert.deepEqual(wantOrder(20, 50, 1, 1).slice(0, 15), [20, 21, 19, 22, 23, 24, 18, 25, 26, 27, 17, 28, 29, 30, 16]);
  assert.deepEqual(wantOrder(20, 50, 1, -1).slice(0, 7), [20, 19, 21, 18, 17, 16, 22]);
  assert.deepEqual(wantOrder(20, 50, 1, 1).slice(-6), [5, 4, 3, 2, 1, 0], "the side ahead ends first: its share goes behind");
  assert.deepEqual(wantOrder(2, 50, 1, 1).slice(0, 8), [2, 3, 1, 4, 5, 6, 0, 7], "the side behind ends: its share goes ahead");
  assert.deepEqual(wantOrder(0, 50, 1, -1).slice(0, 4), [0, 1, 2, 3], "at the first frame, all of it the other way");
  assert.deepEqual(wantOrder(49, 50, 1, 1).slice(0, 4), [49, 48, 47, 46], "at the last frame, all of it the other way");
  assert.deepEqual(wantOrder(20, 50, 8).slice(0, 3), [20, 16, 17]);
  assert.equal(groupsOf(wantOrder(20, 50, 8)), "2,3,1,4,0,5,6");
  assert.equal(groupsOf(wantOrder(20, 50, 8, 1)), "2,3,1,4,5,6,0");
  assert.equal(groupsOf(wantOrder(20, 50, 8, -1)), "2,1,3,0,4,5,6");
  assert.equal(groupsOf(wantOrder(49, 50, 8, 1)), "6,5,4,3,2,1,0");
  assert.equal(groupsOf(wantOrder(15, 50, 8, 0, new Set([1, 2, 3]))), "1,2,3,0,4,5,6", "a held group a frame nearer");
  assert.equal(groupsOf(wantOrder(16, 50, 8, 1, new Set([1, 2]))), "2,1,3,4,5,6,0", "moving, the held groups first");
  assert.equal([...new Set(wantOrder(4, 12, 3).map((i) => Math.floor(i / 3)))].join(), "1,2,0,3", "at equal distance, the later group");
  for (const [c, g, t] of [[0, 1, 0], [49, 8, 1], [33, 8, -1], [20, 1, 1], [7, 8, -1]]) assert.deepEqual([...wantOrder(c, 50, g, t)].sort((a, b) => a - b), [...Array(50).keys()]);
});

/** wantOrder before its sides were read by index: each side taken with shift(), quadratic in the groups. */
function shiftedOrder(c, n, g, toward, held) {
  const own = Math.floor(c / g);
  const distance = (j) => Math.max(j * g - c, c - (j * g + g - 1), 0);
  const others = [...Array(Math.ceil(n / g)).keys()].filter((j) => j !== own);
  const frames = (j) => Array.from({ length: Math.min(g, n - j * g) }, (_, k) => j * g + k).filter((i) => i !== c);
  const nearest = (a, b) => distance(a) - distance(b);
  const isBehind = (j) => Math.sign(j - own) === -toward;
  const groups = others.filter((j) => held.has(j)).sort(nearest);
  const ahead = others.filter((j) => !held.has(j) && !isBehind(j)).sort(nearest);
  const behind = others.filter((j) => !held.has(j) && isBehind(j)).sort(nearest);
  const owedBehind = (w) => Math.floor((w + 1) / 4);
  let back = groups.filter(isBehind).length;
  while (ahead.length || behind.length) {
    const takeBehind = !ahead.length || (behind.length && back < owedBehind(groups.length + 2));
    groups.push(takeBehind ? (back++, behind.shift()) : ahead.shift());
  }
  return [c, ...[own, ...groups].flatMap(frames)];
}

/**
 * With a direction, the order is the shift() version's frame for frame on small series (every frame, group sizes 1, 3
 * and 8, both directions, with and without held groups), and at 200 000 frames it is built in under 100 ms (best of three).
 */
test("a directed order is unchanged and linear in the groups", () => {
  for (const g of [1, 3, 8])
    for (const toward of [1, -1])
      for (let c = 0; c < 61; c++) {
        const own = Math.floor(c / g);
        for (const held of [new Set(), new Set([own - 2, own - 1, own + 1, own + 3])])
          assert.deepEqual(wantOrder(c, 61, g, toward, held), shiftedOrder(c, 61, g, toward, held), `c ${c}, g ${g}, toward ${toward}`);
      }
  const n = 200_000;
  const runs = [0, 1, 2].map(() => {
    const start = performance.now();
    assert.equal(wantOrder(n >> 1, n, 1, 1).length, n);
    return performance.now() - start;
  });
  assert.ok(Math.min(...runs) < 100, `best of three ${Math.min(...runs).toFixed(0)} ms at ${n} frames`);
});

/**
 * The share is kept: two steps agreeing set the direction, a stop and a one-step turn keep the window where it is, and
 * two steps the other way turn it, a quarter behind. Mutant: a one-step turn clears the direction.
 */
test("a stop and a one-step turn keep the window, two steps the other way turn it", () => {
  const { c } = rig({ frames: 50, budget: 15 });
  const window = () => [...c.want()].sort((a, b) => a - b).join();
  const span = (from, to) => Array.from({ length: to - from + 1 }, (_, k) => from + k).join();
  for (const i of [10, 11, 12]) c.show(i);
  assert.equal(window(), span(8, 22), "ten ahead, four behind");
  c.show(12);
  assert.equal(window(), span(8, 22), "after a stop");
  c.show(11);
  assert.equal(window(), span(8, 22), "after a step back");
  c.show(12);
  assert.equal(window(), span(8, 22), "after the rock");
  c.show(11);
  c.show(10);
  assert.equal(window(), span(0, 14), "turned: ten ahead the other way, four behind");
});

/**
 * A jump against the direction is no turn: the want at once, and the next step's, are around the new frame and keep
 * nothing of the old place, at g 1 and g 8, and over the cine loop's wrap. Mutant: any step against the last a turn.
 */
test("a jump back asks around the new frame at once", () => {
  const cases = [
    [1, 15, [20, 21, 22, 23, 24, 25, 26], 5, [1, 15]],
    [1, 15, [56, 57, 58, 59], 60, [0, 14]],
    [8, 32, [40, 41, 42, 43], 3, [0, 31]],
  ];
  for (const [g, budget, run, to, [from, last]] of cases) {
    const { c } = rig({ frames: 60, budget, ...(g > 1 && { lossy: { q: 8, g, depth: 10 } }) });
    const window = () => [...c.want()].sort((a, b) => a - b).join();
    const span = Array.from({ length: last - from + 1 }, (_, k) => from + k).join();
    for (const i of run) c.show(i);
    c.show(to);
    assert.equal(window(), span, `g ${g}, at the jump to ${to}`);
    c.show(to + 1);
    assert.equal(window(), span, `g ${g}, the step after it`);
  }
});

/** The decoded part: d frames; in groups, past one frame, whole groups, as many as d fill and at least two. Mutant: no floor of two groups. */
test("the decoded part is d frames, in whole groups past one", () => {
  assert.equal(decodedCount(wantOrder(20, 50, 1), 4, 1), 4);
  assert.equal(decodedCount(wantOrder(20, 50, 8), 1, 8), 1);
  assert.equal(decodedCount(wantOrder(20, 50, 8), 4, 8), 16);
  assert.equal(decodedCount(wantOrder(20, 50, 8), 27, 8), 24);
  assert.equal(decodedCount(wantOrder(44, 50, 8, 1), 16, 8), 10, "the last group is short");
  assert.equal(decodedCount(wantOrder(20, 50, 1), Infinity, 1), 50);
});

/** At equal distance from the current frame the earlier one goes, as the want ranks it last; the frame the want ranks first stays. */
test("the memory window lets go what the want ranks last", () => {
  const { c } = rig({ frames: 4, budget: 2 });
  c.store.near = 1;
  for (const i of [1, 2, 0]) c.take(frame(i));
  assert.deepEqual([...c.store.keys()].sort(), [1, 2]);
});

/** A frame that arrived and was let go is no longer owed: a step to it asks the downloader again, and is owed no longer once here. */
test("a frame let go past the budget is asked again", async () => {
  const wants = [];
  const { c } = rig({ frames: 3, budget: 2, wants });
  c.show(0);
  for (const i of [0, 1, 2]) c.take(frame(i));
  assert.deepEqual([...c.store.keys()].sort(), [0, 1]);
  c.show(2);
  assert.deepEqual(wants, ["0,1", "2"]);
  const sent = [];
  const all = rig({ frames: 3, wants: sent }).c;
  all.show(0);
  for (const i of [0, 1, 2]) all.take(frame(i));
  all.show(1);
  assert.deepEqual(sent, ["0,1,2"]);
});

/** A step to a held frame paints it and sends the downloader nothing, on demand and filling. */
test("a held frame is painted with no downloader message", async () => {
  for (const decode of [1, Infinity]) {
    const wants = [];
    const { c, painted, calls } = rig({ held: [0, 1, 2, 3], decode, wants });
    await c.repaint();
    const before = painted.length;
    await c.show(2);
    assert.equal(painted.length, before + 1);
    assert.equal(painted.at(-1).f, c.store.get(2));
    assert.deepEqual([wants, calls], [[], []]);
  }
});

/** The store sends the misses alone, in the controller's order, nearest the current frame first; the same misses are not sent twice. */
test("the misses go to the downloader in the want's order, once", async () => {
  const wants = [];
  const { c, calls } = rig({ frames: 8, held: [0, 2], wants });
  c.show(5);
  c.show(1);
  c.show(1);
  assert.deepEqual(wants, ["5,6,4,7,3,1", "1,3,4,5,6,7"]);
  assert.deepEqual(calls, []);
});

/** A frame of a replaced want that arrives is kept, and only the current frame is painted; on demand the want is that frame alone. */
test("a frame of a replaced want is kept", async () => {
  const wants = [];
  const { c, painted } = rig({ held: [0], decode: 1, wants });
  await c.repaint();
  const before = painted.length;
  const first = c.show(1);
  const second = c.show(2);
  c.take(frame(1));
  await first;
  assert.equal(painted.length, before);
  c.take(frame(2));
  await second;
  await c.repaint();
  assert.deepEqual(wants, ["1", "2"]);
  assert.deepEqual([...c.store.keys()].sort(), [0, 1, 2]);
  assert.equal(painted.at(-1).f, c.store.get(2));
});

/** Each failure reaches the page as `failed` with its scope by name: a frame, the series (index -1), the paint as the worker's. */
test("each failure is said with its scope", async () => {
  const wants = [];
  const { c, events } = rig({ held: [0], decode: 1, wants, paint: () => Promise.reject(new Error("context lost")) });
  c.show(3);
  c.refused(2, "refused by the server");
  c.refused(-1, "no decoder");
  await c.repaint();
  const failures = events.filter(([t]) => t === "failed").map(([, e]) => e);
  assert.deepEqual(failures, [
    { scope: "frame", i: 2, reason: "refused by the server" },
    { scope: "series", reason: "no decoder" },
    { scope: "worker", reason: "paint: context lost" },
  ]);
});

/** A refused frame is withheld: no later want of the store names it again, and a step onto it waits for nothing. */
test("a refused frame stays out of every later want", async () => {
  const wants = [];
  const { c } = rig({ held: [0], wants });
  c.show(0);
  c.refused(2, "refused by the server");
  c.show(1);
  c.show(3);
  assert.deepEqual(wants, ["1,2,3", "3,1"]);
  const step = await Promise.race([c.show(2).then(() => "painted"), new Promise((r) => setTimeout(r, 50, "waiting"))]);
  assert.equal(step, "painted", "a step onto it waits for no arrival");
});

/**
 * A view frame lost with the connection is never withheld, however many times it is lost: it stays a miss and is wanted again
 * after the pause while the want names it, as a lost exact ask is. docs/client/evidence/a-frame-lost-in-an-outage.md
 */
test("a lost fill frame is wanted again after each loss, never withheld", async () => {
  const wants = [];
  const { c, events } = rig({ held: [0], wants, retryMs: 5 });
  c.show(0);
  const reason = "the session was lost and could not be re-dialled";
  for (let loss = 1; loss <= 3; loss++) {
    for (const i of [1, 2, 3]) c.refused(i, reason, true);
    assert.deepEqual([...c.store.withheld.keys()], [], `none withheld after loss ${loss}`);
    const before = wants.length;
    await new Promise((r) => setTimeout(r, 20));
    assert.equal(wants.length, before + 1, `one want after the pause, not one a frame (loss ${loss})`);
    assert.equal(wants.at(-1), "1,2,3", `every lost frame wanted again (loss ${loss})`);
  }
  assert.equal(events.filter(([t]) => t === "failed").length, 3, "one status line a loss, not one a frame");
});

/** A lost frame the reader has left is not wanted again: the want after the pause is the reader's. */
test("a lost frame out of the want is not asked again", async () => {
  const wants = [];
  const { c } = rig({ frames: 8, held: [0], wants, budget: 3, retryMs: 5 });
  c.show(0);
  c.refused(2, "the session was lost and could not be re-dialled", true);
  c.show(6);
  await new Promise((r) => setTimeout(r, 20));
  assert.ok(wants.length > 0 && !wants.at(-1).split(",").includes("2"), `frame 2 left out (${wants})`);
  c.show(1);
  assert.ok(wants.at(-1).split(",").includes("2"), `wanted again near it (${wants})`);
});

/** A refusal is withheld at once, lost or not lost before. */
test("a refused frame is withheld at once", async () => {
  const { c } = rig({ held: [0], wants: [], retryMs: 5 });
  c.show(0);
  c.refused(2, "the session was lost and could not be re-dialled", true);
  c.refused(2, "no such frame");
  assert.equal(c.store.withheld.get(2), "no such frame");
});

/** The current frame withheld clears the view: the previous slice's picture is never left under the new slice. */
test("a withheld current frame paints nothing in its place", async () => {
  const { c, painted, events } = rig({ held: [0], decode: 1, wants: [] });
  await c.repaint();
  c.show(1);
  c.refused(1, "a depth cut's frame decoded at 16 bits");
  assert.equal(painted.at(-1).f, null);
  await c.repaint();
  assert.deepEqual(events.filter(([t]) => t === "withheld").at(-1)[1], { i: 1, reason: "a depth cut's frame decoded at 16 bits" });
  await c.show(1);
  assert.equal(painted.at(-1).f, null, "a step back onto it clears again");
});

/** A frame whose check read false is never painted, on any delivery: the slice clears, its withheld event says why, and no want asks it again. docs/client/design.md §Rules */
test("a frame checked false is withheld, never painted", async () => {
  const wants = [];
  const { c, painted, events } = rig({ held: [0], wants });
  c.show(0);
  await c.repaint();
  c.show(1);
  const bad = frame(1);
  bad.info.exact = false;
  bad.info.reason = "htj2k gave 1, not 2";
  let acked = false;
  bad.ack = () => (acked = true);
  c.take(bad);
  assert.equal(painted.at(-1).f, null, "the slice clears as it arrives");
  await new Promise((r) => setTimeout(r));
  assert.ok(acked, "its buffer handed back");
  assert.equal(c.store.has(1), false, "not stored");
  assert.ok(painted.every(({ f }) => f?.info !== bad.info), "never reaches the painter");
  assert.deepEqual(events.filter(([t]) => t === "withheld").at(-1)[1], { i: 1, reason: "htj2k gave 1, not 2", exact: false });
  assert.deepEqual(events.filter(([t]) => t === "failed").at(-1)[1], { scope: "frame", i: 1, reason: "not exact, not shown: htj2k gave 1, not 2" });
  assert.equal(c.seen.inexact, 1, "counted as not exact");
  c.show(2);
  c.show(1);
  assert.ok(wants.every((w) => !w.split(",").includes("1") || w === wants[0]), `not asked again (${wants})`);
});

/** A frame checked true takes the same path as before: stored, painted, no withheld event. */
test("a frame checked true is stored and painted", async () => {
  const { c, painted, events } = rig({ held: [0] });
  await c.show(0);
  assert.equal(painted.at(-1).f, c.store.get(0));
  assert.equal(events.filter(([t]) => t === "withheld").length, 0);
});

/** The ledger hands a lab harness the fill's time once every frame is here and none before, each frame's decode end, and the downloader's reads, start stamps and resumes from its telemetry reply. */
test("the ledger carries the fill's time and the downloader's media reads, start and resumes", async () => {
  const { c } = rig({ frames: 2 });
  c.client.stats = () => ({});
  c.client.telemetry = async () => ({ mediaReads: 21, boot: { dial: 3 }, resumedAt: [5] });
  c.issuedAt = performance.timeOrigin + performance.now() - 40;
  const take = (i) => c.take({ ...frame(i), info: { ...frame(i).info, stamps: { lastByte: 1, decodeEnd: 50 + i } } });
  take(0);
  assert.equal((await c.ledger()).fillMs, null);
  take(1);
  const { fillMs, frames, stats, mediaReads, boot } = await c.ledger();
  assert.deepEqual(stats.resumedAt, [5]);
  assert.ok(fillMs >= 40 && fillMs < 1000, `fill ${fillMs} ms`);
  assert.equal(mediaReads, 21);
  assert.deepEqual(boot, { dial: 3 });
  assert.deepEqual(frames.map((f) => f.decoded), [50, 51]);
});

/** A lab's `flip` changes one sample before the digest, so a check that compares digests must fail; the frame held is untouched. */
test("the ledger's flip changes the digest, not the frame", async () => {
  const { c } = rig({ frames: 1, held: [0] });
  c.client.stats = () => ({});
  c.client.telemetry = async () => ({ resumedAt: [] });
  const [plain] = (await c.ledger()).frames;
  const [flipped] = (await c.ledger({ flip: true })).frames;
  const [again] = (await c.ledger()).frames;
  assert.notEqual(flipped.sha, plain.sha);
  assert.equal(again.sha, plain.sha);
});

/** Frame `i` of the exact series: other samples than the optimal-quality one's, and `exact` as its decoder checked it. */
const exactFrame = (i, exact = true) => ({ frameIndex: i, info: { ...frame(i).info, pixels: new Uint16Array([9, 9, 9, 9, 9, 9]).buffer, exact, route: "htj2k", reason: exact === false ? "digest" : undefined } });

/** An optimal-quality series' rig whose one client answers entry `n + i`, slice i's exact frame, through `r.answer(i)`, the asks recorded. */
function optimalRig(answer = (i) => Promise.resolve(exactFrame(i)), opts = {}) {
  const r = rig({ held: [0, 1, 2, 3], lossy: { q: 30, g: 1, depth: 10 }, ...opts });
  r.exactAsks = [];
  r.answer = answer;
  const n = opts.frames ?? 4;
  const view = r.c.client.requestFrame;
  r.c.client.requestFrame = (k) => (k < n ? view(k) : (r.exactAsks.push(k - n), r.answer(k - n)));
  r.c.exactConnected = true;
  r.labels = () => r.events.filter(([t]) => t === "shown").map(([, e]) => e.quality);
  return r;
}

/**
 * A slice asked exact holds its exact frame in its view frame's place, in the same store: the view frame let go, the
 * downloader asked nothing, every other frame as it was, and its exact frame stays its picture after a step away and back.
 */
test("a slice asked exact holds its exact frame in its view frame's place", async () => {
  const { c, painted, calls, exactAsks, labels } = optimalRig();
  const others = [0, 2, 3].map((i) => c.store.get(i));
  c.show(1);
  await c.showExact();
  await c.repaint();
  assert.deepEqual(exactAsks, [1]);
  assert.equal(new Uint16Array(painted.at(-1).f.info.pixels)[0], 9);
  assert.equal(labels().at(-1), "lossless");
  assert.equal(c.store.get(1), painted.at(-1).f);
  assert.deepEqual([0, 2, 3].map((i) => c.store.get(i)), others);
  assert.equal(c.received, 4);
  await c.show(2);
  assert.equal(painted.at(-1).f, c.store.get(2));
  await c.show(1);
  assert.equal(new Uint16Array(painted.at(-1).f.info.pixels)[0], 9);
  assert.equal(labels().at(-1), "lossless");
  assert.deepEqual(exactAsks, [1]);
  assert.deepEqual(calls, []);
});

/**
 * The label says "lossless" only once the exact frame is painted and its digest matched: never while it is asked,
 * never for a frame whose check failed or had no digest, never for an optimal-quality frame, never for a frame the reader left.
 */
test("the label never says lossless before the checksum passes", async () => {
  const pending = Promise.withResolvers();
  const r = optimalRig(() => pending.promise);
  await r.c.repaint();
  const shownBefore = r.labels().length;
  const asked = r.c.showExact();
  await r.c.repaint();
  assert.deepEqual(r.labels().slice(shownBefore), ["asking", "asking"]);
  pending.resolve(exactFrame(0, false));
  await asked;
  assert.equal(r.labels().at(-1), "failed");
  assert.equal(r.painted.at(-1).f, r.c.store.get(0));
  assert.ok(r.events.some(([t, e]) => t === "failed" && /lossless: not exact/.test(e.reason)));

  const unchecked = optimalRig((i) => Promise.resolve(exactFrame(i, "unchecked")));
  await unchecked.c.showExact();
  assert.ok(!unchecked.labels().includes("lossless"), unchecked.labels().join());

  const late = Promise.withResolvers();
  const left = optimalRig(() => late.promise);
  const leaving = left.c.showExact();
  await left.c.show(1);
  late.resolve(exactFrame(0));
  await leaving;
  await left.c.repaint();
  assert.ok(!left.labels().includes("lossless"), left.labels().join());
  assert.equal(left.painted.at(-1).f, left.c.store.get(1));
  await left.c.show(0);
  assert.equal(new Uint16Array(left.painted.at(-1).f.info.pixels)[0], 9);
  assert.equal(left.labels().at(-1), "lossless");

  const draws = [];
  const slow = optimalRig(undefined, { paint: (f) => new Promise((done) => draws.push({ f, done })) });
  const shown = slow.c.showExact();
  for (let k = 0; k < 20 && !draws.some(({ f }) => f.info.route === "htj2k"); k++) {
    draws.shift()?.done();
    await new Promise(setImmediate);
  }
  assert.ok(draws.some(({ f }) => f.info.route === "htj2k"), "the exact frame's paint was started");
  assert.ok(!slow.labels().includes("lossless"), "lossless before the exact frame's paint resolved");
  while (draws.length) {
    draws.shift().done();
    await new Promise(setImmediate);
  }
  await shown;
  assert.equal(slow.labels().at(-1), "lossless");
});

/** After a failed exact request, asking again on the same frame asks the exact series again, and can reach lossless. */
test("a failed exact request can be asked again on the same frame", async () => {
  let answers = [exactFrame(0, false), exactFrame(0)];
  const r = optimalRig(() => Promise.resolve(answers.shift()));
  await r.c.showExact();
  assert.equal(r.labels().at(-1), "failed");
  await r.c.showExact();
  assert.deepEqual(r.exactAsks, [0, 0]);
  assert.equal(r.labels().at(-1), "lossless");
});

/** A rejected exact ask: lost (the downloader's `lost`: no frame came), or refused by the server. */
const rejected = (message, lost) => {
  const p = Promise.reject(Object.assign(new Error(message), lost && { lost }));
  p.catch(() => {});
  return p;
};
const lostAsk = () => rejected("frame 0 unavailable: the session was lost and could not be re-dialled", true);

/** Resolves once `ok()` holds, polled each millisecond; fails after 500 ms. */
async function until(ok, what) {
  for (let t = 0; t < 500 && !ok(); t++) await new Promise((r) => setTimeout(r, 1));
  assert.ok(ok(), `${what} never came`);
}

/** A lost exact ask is asked again after a pause, the label asking, then not ready, never failed, until the frame comes. docs/client/design.md §Decided */
test("a lost exact ask is asked again, the label not ready until the frame comes", async () => {
  const answers = [lostAsk(), Promise.resolve(exactFrame(1))];
  const r = optimalRig(() => answers.shift(), { retryMs: 20 });
  await r.c.show(1);
  await r.c.showExact();
  await r.c.repaint();
  await until(() => r.labels().at(-1) === "lossless", "the exact frame");
  assert.deepEqual(r.exactAsks, [1, 1]);
  assert.deepEqual(r.labels().filter((q, k, a) => q !== a[k - 1]), ["optimal", "asking", "waiting", "lossless"]);
  assert.deepEqual(r.events.filter(([t]) => t === "failed").map(([, e]) => e.reason), [`lossless: ${"frame 0 unavailable: the session was lost and could not be re-dialled"}; asked again`]);
});

/**
 * A slice pressed lossless while the exact server is down is never failed back to its view: it is named not ready, asked
 * again while near however many asks are lost, and shown lossless once the server is back. Queue 2026-11-30 Amendments 13, 21.
 */
test("a slice pressed during an outage waits as not ready and is shown lossless when the server returns", async () => {
  let down = 5;
  const r = optimalRig((i) => (down-- > 0 ? lostAsk() : Promise.resolve(exactFrame(i))), { retryMs: 2 });
  await r.c.showExact();
  await until(() => r.labels().at(-1) === "lossless", "the exact frame");
  assert.deepEqual(r.exactAsks, [0, 0, 0, 0, 0, 0]);
  assert.ok(!r.labels().includes("failed"), r.labels().join());
  assert.equal(r.labels().at(-1), "lossless");
  assert.equal(r.events.filter(([t, e]) => t === "failed" && e.i === 0).length, 1, "the wait reported more than once");
  assert.ok(r.events.some(([t, e]) => t === "waiting" && e.i === 0), "not named not ready");
});

/** A refusal by the server is its answer, which asking again repeats: it is not asked again. */
test("an exact ask the server refused is not asked again", async () => {
  const r = optimalRig(() => rejected("frame 0 unavailable: no such frame", false), { retryMs: 0 });
  await r.c.showExact();
  assert.deepEqual(r.exactAsks, [0]);
  assert.equal(r.labels().at(-1), "failed");
});

/** A frame that came and failed its check is a verdict, not a lost ask: it is not asked again. */
test("an exact frame that failed its check is not asked again", async () => {
  const r = optimalRig((i) => Promise.resolve(exactFrame(i, false)), { retryMs: 0 });
  await r.c.showExact();
  assert.deepEqual(r.exactAsks, [0]);
  assert.equal(r.labels().at(-1), "failed");
});

/** Leaving the slice does not cancel its ask: a lost ask is asked again while the slice is near, and the slice is exact on return. */
test("leaving the slice keeps the re-ask of a lost exact ask", async () => {
  const answers = [lostAsk(), Promise.resolve(exactFrame(0))];
  const r = optimalRig(() => answers.shift(), { retryMs: 20 });
  const asked = r.c.showExact();
  await new Promise((done) => setTimeout(done, 5));
  await r.c.show(1);
  await asked;
  assert.deepEqual(r.exactAsks, [0, 0]);
  assert.equal(r.labels().at(-1), "optimal");
  await r.c.show(0);
  assert.equal(r.labels().at(-1), "lossless");
});

/** An optimal-quality rig on a series of `frames` the reader walks; each step's misses delivered as the downloader would, whole groups of `g`. */
function walkRig({ frames = 24, budget = 4, g = 1, retryMs } = {}) {
  const wants = [];
  const r = optimalRig(undefined, { frames, budget, held: [], lossy: { q: 8, g, depth: 10 }, wants, retryMs });
  r.wants = wants;
  const deliver = () => {
    const groups = new Set(r.c.store.asked.map((i) => i - (i % g)));
    for (const key of groups) for (let i = key; i < Math.min(key + g, frames); i++) r.c.take(frame(i));
  };
  r.step = async (i) => {
    const shown = r.c.show(i);
    deliver();
    let late;
    await Promise.race([shown, new Promise((_, fail) => (late = setTimeout(() => fail(new Error(`slice ${i} never shown`)), 500)))]).finally(() => clearTimeout(late));
    await r.c.repaint();
  };
  r.walk = async (from, to) => {
    for (let i = from; i !== to; i += Math.sign(to - from)) await r.step(i + Math.sign(to - from));
  };
  r.shownAt = (i) => r.events.filter(([t, e]) => t === "shown" && e.i === i).map(([, e]) => e.quality);
  return r;
}

/**
 * Asked exact, a slice never shows its view again: away past the window and back, its exact frame is asked again from
 * the exact series (the device's cache), its view never asked of the downloader; in groups its view frame, which comes
 * with its group, is not kept.
 */
test("a slice asked exact never shows its view again, past the window and back, single and in groups", async () => {
  for (const g of [1, 8]) {
    const r = walkRig({ g, budget: g === 1 ? 4 : 16 });
    await r.step(1);
    await r.c.showExact();
    const asked = r.wants.length;
    await r.walk(1, 20);
    assert.ok(!r.c.store.has(1), `g ${g}: the exact frame was let go past the window`);
    await r.walk(20, 0);
    assert.deepEqual(r.shownAt(1).filter((q, k, a) => q !== a[k - 1]), ["optimal", "asking", "lossless"], `g ${g}`);
    assert.deepEqual(r.exactAsks, [1, 1], `g ${g}`);
    assert.ok(!r.wants.slice(asked).some((w) => w.split(",").includes("1")), `g ${g}: the view was asked again`);
    assert.equal(new Uint16Array(r.c.store.get(1).info.pixels)[0], 9, `g ${g}`);
  }
});

/** Back on a slice asked exact before its exact frame is here again, its group's view frame arriving first is not kept nor painted: the slice waits for its exact frame. */
test("a group's view frame of an exact slice is not kept while its exact frame is on its way", async () => {
  const r = walkRig({ g: 8, budget: 16 });
  await r.step(1);
  await r.c.showExact();
  await r.walk(1, 20);
  const later = Promise.withResolvers();
  r.answer = (i) => later.promise;
  const back = r.walk(20, 1);
  for (let k = 0; k < 200 && r.c.current !== 1; k++) await new Promise(setImmediate);
  assert.equal(r.c.current, 1);
  assert.ok(!r.c.store.has(1), "the view frame of the exact slice was kept");
  later.resolve(exactFrame(1));
  await back;
  assert.deepEqual(r.shownAt(1).filter((q, k, a) => q !== a[k - 1]), ["optimal", "asking", "lossless"]);
});

/** An exact slice whose exact frame, asked again, fails its check while the reader waits on it: its view is wanted again and shown, labelled failed. */
test("an exact slice failing its check on the way back shows its view, labelled failed", async () => {
  const r = walkRig();
  await r.step(1);
  await r.c.showExact();
  await r.walk(1, 12);
  const later = Promise.withResolvers();
  r.answer = (i) => later.promise;
  await r.walk(12, 2);
  const back = r.c.show(1);
  later.resolve(exactFrame(1, false));
  for (let k = 0; k < 50 && !r.c.store.asked.includes(1); k++) await new Promise(setImmediate);
  assert.ok(r.c.store.asked.includes(1), "the view was not wanted again");
  r.c.take(frame(1));
  await back;
  await r.c.repaint();
  assert.equal(new Uint16Array(r.painted.at(-1).f.info.pixels)[0], 0);
  assert.equal(r.labels().at(-1), "failed");
});

/** Two exact slices side by side: each its own exact frame, asked again one at a time, nearest first, on coming back to them. */
test("two exact slices side by side are each asked again, nearest first", async () => {
  const r = walkRig();
  await r.step(1);
  await r.c.showExact();
  await r.step(2);
  await r.c.showExact();
  await r.walk(2, 12);
  await r.step(2);
  await r.walk(2, 0);
  assert.deepEqual(r.exactAsks, [1, 2, 2, 1]);
  for (const i of [1, 2]) assert.deepEqual(r.shownAt(i).filter((q, k, a) => q !== a[k - 1]), ["optimal", "asking", "lossless"]);
});

/** `p`, or a failure naming `what` after 500 ms. */
const within = (p, what) => {
  let late;
  return Promise.race([p, new Promise((_, fail) => (late = setTimeout(() => fail(new Error(`${what} never came`)), 500)))]).finally(() => clearTimeout(late));
};

/** An exact ask in flight for a far slice does not hold back the slice under the hand: its ask goes out at once and it is painted before the far one ends. */
test("the slice under the hand is asked at once, whatever far exact ask is in flight", async () => {
  const r = walkRig();
  await r.step(2);
  await r.c.showExact();
  await r.walk(2, 16);
  const far = Promise.withResolvers();
  const near = Promise.withResolvers();
  r.answer = (i) => i === 16 ? far.promise : near.promise;
  const farAsk = r.c.showExact();
  await r.walk(16, 3);
  const back = r.c.show(2);
  for (let k = 0; k < 20; k++) await new Promise(setImmediate);
  assert.deepEqual(r.exactAsks.slice(-2), [16, 2], "slice 2 waited behind slice 16's ask");
  near.resolve(exactFrame(2));
  await within(back, "slice 2");
  await r.c.repaint();
  assert.equal(r.shownAt(2).at(-1), "lossless");
  far.resolve(exactFrame(16));
  await farAsk;
});

/**
 * A slice shown exact whose exact frame, asked again, is lost with the connection: never its view again. The last picture
 * stays, the slice is named not ready, and it is asked again until the connection is back, then shown lossless.
 */
test("an exact slice whose ask is lost on the way back keeps the last picture and is asked again until it comes", async () => {
  const r = walkRig({ retryMs: 5, budget: 2 });
  await r.step(1);
  await r.c.showExact();
  await r.walk(1, 12);
  const answers = [lostAsk(), lostAsk(), lostAsk()];
  r.answer = (i) => answers.shift() ?? Promise.resolve(exactFrame(i));
  await r.walk(12, 2);
  const asked = r.wants.length;
  const paints = r.painted.length;
  const waits = () => r.events.filter(([t, e]) => t === "waiting" && e.i === 1).length;
  const before = waits();
  const back = r.c.show(1);
  assert.equal(waits(), before + 1, "arriving on the slice did not name it not ready");
  await within(back, "slice 1");
  await r.c.repaint();
  assert.ok(waits() >= before + 3, "a loss while on the slice did not name it not ready");
  assert.equal(new Uint16Array(r.painted.at(-1).f.info.pixels)[0], 9, "slice 1 was not shown exact");
  assert.ok(r.painted.slice(paints).every(({ f }) => new Uint16Array(f.info.pixels)[0] === 9), "a view picture was painted after the loss");
  assert.deepEqual(r.shownAt(1).filter((q, k, a) => q !== a[k - 1]), ["optimal", "asking", "lossless"]);
  assert.ok(r.exactAsks.filter((i) => i === 1).length >= 4, `asked ${r.exactAsks}`);
  assert.equal(r.events.filter(([t, e]) => t === "failed" && e.i === 1).length, 1, "the wait reported more than once");
  assert.ok(!r.wants.slice(asked).some((w) => w.split(",").includes("1")), "the view was asked again");
});

/** A lost exact slice the reader has left is not asked again until the reader comes back near it. */
test("a lost exact slice left behind is asked again only on coming back near it", async () => {
  const r = walkRig({ retryMs: 5 });
  await r.step(1);
  await r.c.showExact();
  await r.walk(1, 12);
  let down = true;
  r.answer = (i) => down ? lostAsk() : Promise.resolve(exactFrame(i));
  await r.walk(12, 2);
  r.c.show(1);
  for (let k = 0; k < 20; k++) await new Promise(setImmediate);
  await r.walk(1, 12);
  await new Promise((r) => setTimeout(r, 30));
  const asks = r.exactAsks.length;
  await new Promise((r) => setTimeout(r, 30));
  assert.equal(r.exactAsks.length, asks, "asked while the reader was away");
  down = false;
  await r.walk(12, 2);
  await within(r.c.show(1), "slice 1");
  await r.c.repaint();
  assert.equal(r.shownAt(1).at(-1), "lossless");
  await r.walk(1, 12);
  const later = Promise.withResolvers();
  r.answer = (i) => later.promise;
  const waits = r.events.filter(([t]) => t === "waiting").length;
  await r.walk(12, 2);
  const back = r.c.show(1);
  assert.equal(r.events.filter(([t]) => t === "waiting").length, waits, "named not ready once the connection was back");
  later.resolve(exactFrame(1));
  await within(back, "slice 1");
});

/** An exact series that answers its asks first in, first out, one at a time, as the downloader's one decoder does; `serve()` answers the oldest. */
function fifoExact(r) {
  const queue = [];
  const fifo = { inFlight: 0, most: 0, served: [] };
  r.answer = (i) => {
    fifo.most = Math.max(fifo.most, ++fifo.inFlight);
    const d = Promise.withResolvers();
    queue.push({ i, d });
    return d.promise;
  };
  fifo.serve = async () => {
    for (let k = 0; k < 20; k++) await new Promise(setImmediate);
    const next = queue.shift();
    if (!next) return undefined;
    fifo.inFlight -= 1;
    fifo.served.push(next.i);
    next.d.resolve(exactFrame(next.i));
    return next.i;
  };
  return fifo;
}

/**
 * A fast scroll back over a run of dropped exact slices, the exact series answering first in, first out: one ask is in
 * flight at a time, the slices passed are not asked, and the slice the hand stops on is served second, after the one in
 * flight when it came.
 */
test("a fast scroll back over dropped exact slices keeps one ask in flight and serves the hand's slice second", async () => {
  const r = walkRig({ frames: 24, budget: 4 });
  for (let i = 2; i <= 7; i++) {
    await r.step(i);
    await r.c.showExact();
  }
  await r.walk(7, 20);
  const fifo = fifoExact(r);
  const before = r.exactAsks.length;
  let back;
  for (let i = 19; i >= 2; i--) back = r.c.show(i);
  while ((await fifo.serve()) !== 2 && fifo.served.length < 8);
  const asked = r.exactAsks.slice(before);
  assert.deepEqual(asked.slice(0, asked.indexOf(2) + 1), [7, 2], "slices passed were asked");
  assert.equal(fifo.most, 1);
  assert.deepEqual(fifo.served, [7, 2]);
  await within(back, "slice 2");
  await r.c.repaint();
  assert.equal(r.shownAt(2).at(-1), "lossless");
});

/**
 * With a far press in flight, the same scroll: the slice under the hand goes out beside the press once, never a second
 * time while that ask is in flight, so at most two asks are in flight and the hand's slice waits for at most those two.
 */
test("beside a far exact ask, a fast scroll back puts at most one more ask in flight", async () => {
  const r = walkRig({ frames: 24, budget: 4 });
  for (let i = 2; i <= 7; i++) {
    await r.step(i);
    await r.c.showExact();
  }
  await r.walk(7, 16);
  const fifo = fifoExact(r);
  const before = r.exactAsks.length;
  r.c.showExact();
  await r.walk(16, 8);
  let back;
  for (let i = 7; i >= 2; i--) back = r.c.show(i);
  while ((await fifo.serve()) !== 2 && fifo.served.length < 8);
  const asked = r.exactAsks.slice(before);
  assert.deepEqual(asked.slice(0, asked.indexOf(2) + 1), [16, 7, 2]);
  assert.equal(fifo.most, 2);
  await within(back, "slice 2");
});

/** A refused second ask of a slice already shown exact is the server's answer, not a lost connection: its view, red, and the button. */
test("an exact slice whose ask is refused on the way back shows its view, failed, and is not waited on", async () => {
  const r = walkRig({ retryMs: 5 });
  await r.step(1);
  await r.c.showExact();
  await r.walk(1, 12);
  r.answer = (i) => rejected("frame 1 unavailable: no such frame", false);
  const asks = r.exactAsks.length;
  await r.walk(12, 2);
  r.c.show(1);
  for (let k = 0; k < 20; k++) await new Promise(setImmediate);
  await r.step(1);
  await new Promise((done) => setTimeout(done, 30));
  assert.ok(!r.events.some(([t, e]) => t === "waiting" && e.i === 1), "a refusal was waited on");
  assert.equal(r.shownAt(1).at(-1), "failed");
  assert.notEqual(new Uint16Array(r.painted.at(-1).f.info.pixels)[0], 9, "slice 1's view was not painted");
  assert.deepEqual(r.exactAsks.slice(asks), [1], "a refusal was asked again");
});

/** A failed slice pressed again while its unpressed ask was the last one does not hold back the slice under the hand. */
test("a re-press on a slice whose unpressed ask failed leaves the hand's slice asked beside it", async () => {
  const r = walkRig({ budget: 2 });
  for (const i of [2, 5]) {
    await r.step(i);
    await r.c.showExact();
  }
  await r.walk(5, 16);
  r.answer = (i) => rejected(`frame ${i} unavailable: no such frame`, false);
  await r.walk(16, 5);
  for (let k = 0; k < 20; k++) await new Promise(setImmediate);
  assert.equal(r.shownAt(5).at(-1), "failed");
  const pending = [];
  r.answer = (i) => new Promise((res) => pending.push({ i, res }));
  const asks = r.exactAsks.length;
  const press = r.c.showExact();
  await r.walk(5, 3);
  const back = r.c.show(2);
  for (let k = 0; k < 20; k++) await new Promise(setImmediate);
  assert.deepEqual(r.exactAsks.slice(asks), [5, 2], "slice 2 waited behind the press on 5");
  for (const p of pending) p.res(exactFrame(p.i));
  await within(back, "slice 2");
  await press;
});

/** With every held slice exact the store still holds no more than its budget, and no slice holds two pictures. */
test("every held slice exact stays within the memory window", async () => {
  const r = walkRig({ frames: 8, budget: 4 });
  for (const i of [0, 1, 2, 3]) {
    await r.step(i);
    await r.c.showExact();
  }
  const exactHeld = () => [...r.c.store.keys()].filter((i) => new Uint16Array(r.c.store.get(i).info.pixels)[0] === 9);
  assert.equal([...r.c.store.keys()].length, 4);
  assert.deepEqual(exactHeld().sort(), [2, 3]);
  for (const i of [4, 5, 6, 7, 6, 5, 4, 3, 2, 1, 0]) {
    await r.step(i);
    assert.ok([...r.c.store.keys()].length <= 4, `${[...r.c.store.keys()]} at ${i}`);
  }
  assert.deepEqual(exactHeld().sort(), [0, 1, 2, 3]);
});

/** A slice whose exact frame failed its check shows its view, wanted again of the downloader; asked again, it is exact. */
test("a failed slice is shown and wanted from its view, and can be asked again", async () => {
  const answers = [exactFrame(1, false), exactFrame(1)];
  const r = walkRig();
  r.answer = (i) => Promise.resolve(answers.shift());
  await r.step(1);
  await r.c.showExact();
  assert.equal(r.labels().at(-1), "failed");
  await r.walk(1, 12);
  await r.walk(12, 1);
  assert.deepEqual(r.exactAsks, [1]);
  assert.equal(r.labels().at(-1), "failed");
  assert.equal(new Uint16Array(r.c.store.get(1).info.pixels)[0], 0);
  await r.c.showExact();
  assert.equal(r.labels().at(-1), "lossless");
});

/**
 * A depth cut's frames reach the painter with their shift, the exact frame painted in place without one; its window
 * from the decoded range is at full depth.
 */
test("a depth cut's frames are painted with their shift, the exact frame without", async () => {
  const r = optimalRig(undefined, { lossy: { q: 8, g: 1, depth: 10, bitsStored: 12 }, bitsStored: 12, bits: 10, window: null });
  await r.c.repaint();
  assert.equal(r.painted.at(-1).f.info.cutShift, 2);
  assert.deepEqual(r.painted.at(-1).display.voi, { center: 10, width: 21, function: "LINEAR" });
  await r.c.showExact();
  assert.equal(r.painted.at(-1).f.info.route, "htj2k");
  assert.equal(r.painted.at(-1).f.info.cutShift, undefined);
  assert.equal(r.labels().at(-1), "lossless");

  const plain = optimalRig();
  await plain.c.repaint();
  assert.equal(plain.painted.at(-1).f.info.cutShift, undefined);
});

/** What the painter is handed of a depth cut's frame keeps its shift: code 249 of D 12 is windowed at 996, not at 249. */
test("a depth cut's frame reaches the painter windowed at full depth", async () => {
  const r = optimalRig(undefined, { lossy: { q: 8, g: 1, depth: 10, bitsStored: 12 }, bitsStored: 12, bits: 10 });
  await r.c.repaint();
  const { f, display } = r.painted.at(-1);
  const painted = asPainted({ ...f.info, bits: 10 });
  const full = windowTable({ bits: 12, signed: false }, display);
  const got = windowTable(painted, display);
  for (let c = 0; c < 1024; c++) assert.equal(got[c], full[c << 2], `code ${c}`);
});

/** A series that is not optimal quality has no label: the quality rule says nothing of an HTJ2K series. */
test("a series that is not optimal quality carries no quality label", async () => {
  const { c, events } = rig({ held: [0] });
  await c.repaint();
  assert.equal(events.find(([t]) => t === "shown")[1].quality, null);
});

/** An optimal-quality series paints its first frame as it arrives, as the view: its pair's check holds only the lossless button. */
test("an optimal-quality frame is painted on arrival, whatever its pair", async () => {
  const { c, painted, events } = rig({ lossy: { q: 8, g: 1, depth: 16 } });
  c.take(frame(0));
  await new Promise((r) => setTimeout(r, 10));
  assert.deepEqual(painted.map((p) => p.f), [c.store.get(0)]);
  assert.deepEqual(events.filter(([t]) => t === "shown").map(([, e]) => [e.i, e.quality]), [[0, "optimal"]]);
});

/** A jump mid-group then a scroll on through it: the group's frames arrived with the jump, so the scroll asks nothing. */
test("a scroll through a group after a jump into it asks nothing", async () => {
  for (const g of [1, 8, 16]) {
    const wants = [];
    const { c } = rig({ frames: 40, decode: 1 });
    // The downloader's answer to a want mid-group: the wanted frame and the rest of its group.
    c.store.downloader = {
      want: (misses) => {
        wants.push(misses.join());
        for (const i of misses) queueMicrotask(() => { for (let k = i - (i % g); k < Math.min(i - (i % g) + g, 40); k++) c.take(frame(k)); });
      },
    };
    await c.show(21);
    for (let i = 22; i < 21 - (21 % g) + g; i++) await c.show(i);
    assert.deepEqual(wants, ["21"], `G = ${g}`);
  }
});

let failed = 0;
/**
 * One reader's `l` and its retry run the label through every state in order: optimal, asking, failed when the exact
 * series' ask fails (the reason said as a frame failure), asking again on `l`, lossless once checked and painted, optimal
 * on the way back; the retry asks the exact series a second time.
 */
test("the label runs every state through a failed ask, its retry and the way back", async () => {
  const asks = [Promise.reject(new Error("session closed")), Promise.resolve(exactFrame(2))];
  asks[0].catch(() => {});
  const r = optimalRig(() => asks.shift());
  await r.c.show(2);
  await r.c.showExact();
  const reason = r.events.findLast(([t]) => t === "failed")?.[1];
  assert.deepEqual(reason, { scope: "frame", i: 2, reason: "lossless: session closed" });
  assert.equal(r.painted.at(-1).f, r.c.store.get(2));
  await r.c.showExact();
  await r.c.showExact();
  const runs = r.labels().filter((q, k, a) => q !== a[k - 1]);
  assert.deepEqual(runs, ["optimal", "asking", "failed", "asking", "lossless"]);
  assert.deepEqual(r.exactAsks, [2, 2]);
});

/** A frame of the exact series that arrives unchecked is labelled failed, never lossless, and the reason names the missing digest. */
test("an unchecked exact frame is labelled failed with its reason", async () => {
  const r = optimalRig((i) => Promise.resolve(exactFrame(i, "unchecked")));
  await r.c.showExact();
  assert.equal(r.labels().at(-1), "failed");
  assert.match(r.events.findLast(([t]) => t === "failed")[1].reason, /no digest/);
  assert.equal(r.painted.at(-1).f, r.c.store.get(0));
});

/** `l` before the exact series is connected asks nothing and leaves the label at optimal quality. */
test("lossless before the exact series is connected asks nothing", async () => {
  const r = optimalRig();
  r.c.exactConnected = false;
  await r.c.repaint();
  await r.c.showExact();
  await r.c.repaint();
  assert.deepEqual(r.labels().filter((q, k, a) => q !== a[k - 1]), ["optimal"]);
});

/**
 * While a frame is asked exact, `l` again and a cancel then `l` again send no second ask: the one in flight is answered
 * once, and the label reaches lossless from it.
 */
test("a frame asked exact is asked once however often the reader presses", async () => {
  const pending = Promise.withResolvers();
  const r = optimalRig(() => pending.promise);
  const first = r.c.showExact();
  const again = r.c.showExact();
  await r.c.show(1);
  await r.c.show(0);
  const third = r.c.showExact();
  pending.resolve(exactFrame(0));
  await Promise.all([first, again, third]);
  await r.c.repaint();
  assert.deepEqual(r.exactAsks, [0]);
  assert.equal(r.labels().at(-1), "lossless");
});

/** A window change while lossless paints the exact frame again under the new window and keeps the label lossless. */
test("a window change keeps the exact frame and its label", async () => {
  const r = optimalRig();
  await r.c.showExact();
  const exact = r.painted.at(-1).f;
  await r.c.setDisplay({ window: { center: 1, width: 2, function: "LINEAR" } });
  assert.equal(r.painted.at(-1).f, exact);
  assert.equal(r.painted.at(-1).display.voi.center, 1);
  assert.equal(r.labels().at(-1), "lossless");
});

/** The overlay's data for a painted frame names its decode route and, after a refusal, why WebCodecs refused it. */
test("a shown frame's route and WebCodecs refusal reach the overlay", async () => {
  const { c, events } = rig({ lossy: { q: 8, g: 1, depth: 12 } });
  c.take({ frameIndex: 0, info: { ...frame(0).info, route: "av1-dav1d", refusal: "undecodable: not a key frame", wireBytes: 2048 } });
  await c.repaint();
  const { about } = events.filter(([t]) => t === "shown").at(-1)[1];
  assert.equal(about.route, "av1-dav1d");
  assert.equal(about.refusal, "undecodable: not a key frame");
});

/** A level picture: entry `i` of a level series, frame i at level 1, unchecked. client/README.md §Deliveries */
const levelPicture = (i) => ({ ...frame(i), info: { ...frame(i).info, width: 2, height: 1, exact: "unchecked", route: "htj2k-level" } });

/** A level series wants its frames' level pictures first, then their wholes; a frame whose whole is here wants no level picture. */
test("a level series wants the level pictures first, then the wholes", () => {
  const { c } = rig({ frames: 4, level: 1 });
  assert.deepEqual(c.want(), [0, 1, 2, 3, 4, 5, 6, 7]);
  c.take(frame(5));
  assert.deepEqual(c.want(), [0, 2, 3, 4, 5, 6, 7]);
});

/** The level picture is painted first and marked; its whole, once here, is painted in its place and the picture let go. */
test("a whole frame replaces its level picture", async () => {
  const { c, painted, events } = rig({ frames: 2, level: 1 });
  c.issuedAt = 0;
  c.take(levelPicture(0));
  await c.repaint();
  assert.equal(painted.at(-1).f.info.route, "htj2k-level");
  assert.equal(events.findLast(([t]) => t === "shown")[1].level, 1);
  assert.notEqual(c.firstShownMs, null, "a level picture is the first picture");
  assert.equal(c.fillMs, null);
  c.take(frame(2));
  await c.repaint();
  assert.equal(painted.at(-1).f.info.exact, true);
  assert.equal(events.findLast(([t]) => t === "shown")[1].level, undefined);
  assert.equal(c.store.has(0), false, "the level picture is let go");
  c.take(levelPicture(1));
  assert.equal(c.fillMs, null, "a level picture does not end the fill");
  c.take(frame(3));
  assert.notEqual(c.fillMs, null, "the fill ends when every whole frame is here");
});

/** A level picture decoded after its whole, as decoders running side by side can deliver it, is let go and never painted. */
test("a level picture after its whole is let go", async () => {
  const { c, painted } = rig({ frames: 2, level: 1 });
  c.take(frame(2));
  c.take(levelPicture(0));
  await c.repaint();
  assert.equal(c.store.has(0), false);
  assert.equal(painted.at(-1).f.info.route, undefined, "the whole is painted");
});

/** Past the budget, a whole frame is ranked by its frame's distance from the reader, not by its key's. */
test("a level series' wholes are kept by their frame's distance", () => {
  const { c } = rig({ frames: 10, level: 1, budget: 1 });
  c.store.near = 0;
  c.take(frame(10));
  c.take(levelPicture(5));
  assert.deepEqual([...c.store.keys()], [10]);
});

/** A level picture landing after its whole, into a full store, is not put: it evicts no other frame's whole, and is still counted. */
test("a late level picture into a full store evicts no whole", () => {
  const { c } = rig({ frames: 10, level: 1, budget: 2 });
  c.take(frame(10));
  c.take(frame(11));
  c.take(levelPicture(0));
  assert.deepEqual([...c.store.keys()].sort(), [10, 11]);
  assert.equal(c.seen.unchecked, 1, "counted as delivered, though not stored");
});

/** A level series' whole refused, its level picture here, ends its part of the fill: the fill ends and counts it failed. */
test("a level series' refused whole ends the fill as failed", () => {
  const { c, events } = rig({ frames: 2, level: 1 });
  c.take(frame(2));
  c.take(levelPicture(1));
  assert.equal(c.fillMs, null);
  c.refused(3, "undecodable: the decoder refused the codestream");
  assert.notEqual(c.fillMs, null);
  const last = events.filter(([t]) => t === "progress").at(-1)[1];
  assert.deepEqual([last.have, last.failed, last.total], [1, 1, 2]);
});

/** With the budget the window, a late level picture landing last leaves the window's wholes held and the fill complete. */
test("a late level picture landing last keeps the window whole", () => {
  const { c } = rig({ frames: 10, level: 1, budget: 2 });
  c.issuedAt = 0;
  c.take(levelPicture(1));
  c.take(frame(10));
  c.take(frame(11));
  c.take(levelPicture(0));
  assert.deepEqual([...c.store.keys()].sort(), [10, 11]);
  assert.notEqual(c.fillMs, null);
});

/** A whole lets its own level picture go before it is put, so a full store evicts no other frame's level picture. */
test("the first whole past a full budget evicts only its own level picture", () => {
  const { c } = rig({ frames: 10, level: 1, budget: 2 });
  c.take(levelPicture(0));
  c.take(levelPicture(1));
  c.take(frame(10));
  assert.deepEqual([...c.store.keys()].sort(), [1, 10]);
});

/** A step to a frame not held resolves when its whole arrives first: the late level picture is never put. */
test("a step settles on the whole when it beats its level picture", async () => {
  const { c } = rig({ frames: 4, level: 1 });
  let settled = false;
  c.show(2).then(() => (settled = true));
  c.take(frame(6));
  c.take(levelPicture(2));
  await new Promise((r) => setTimeout(r));
  assert.equal(settled, true);
});

/** `?telemetry=1`'s panel: the window held, the frames decoded ahead in the reading direction, the means of wire, decode and paint times, the frames read from the cache, and the downloader's answer. */
test("the telemetry counts what arrived and what is held ahead", async () => {
  const { c } = rig({ frames: 8, paint: () => ({ ms: 4 }) });
  c.client.telemetry = async () => ({ link: { rttMs: 7 }, arrivals: { bytes: 9, frames: 3 }, cached: { frames: 2 } });
  const at = (i, stamps) => ({ ...frame(i), info: { ...frame(i).info, stamps } });
  c.take(at(3, { wireMs: 10, decodeStart: 100, decodeEnd: 106 }));
  c.take(at(4, { wireMs: 30, decodeStart: 200, decodeEnd: 202 }));
  c.take(at(5, { cacheRead: 1, decodeStart: 300, decodeEnd: 304 }));
  c.take(at(1, { wireMs: 20 }));
  await c.show(3);
  await c.show(4);
  let m = await c.telemetry();
  assert.deepEqual([m.decodedAhead, m.fromCache, m.wireMs, m.decodeMs.exact, m.paintMs, m.cached.frames, m.arrivals.bytes, m.link.rttMs], [1, 1, 20, 4, 4, 2, 9, 7]);
  assert.deepEqual([m.have, m.total], [4, 8]);
  assert.equal(m.decodedBehind, 1, "behind frame 4, frame 3 is held and 2 is not");
  await c.show(3);
  m = await c.telemetry();
  assert.equal(m.decodedAhead, 0, "stepping back, frame 2 is not held");
  assert.equal(m.decodedBehind, 2, "stepping back, frames 4 and 5 are behind");
});

/**
 * The delivery's clock, from the dial's issue: every slice first viewable, by any picture, and every slice exact, by a frame
 * whose digest matched, the exact frames asked on request included; each kind's decode time apart, a view frame's, a level
 * picture's and an exact frame's.
 */
test("the telemetry times every slice viewable and every slice exact, and each kind's decode", async () => {
  const { c } = rig({ frames: 3, level: 1 });
  c.issuedAt = 1000;
  c.client.telemetry = async () => ({ link: null, arrivals: undefined, cached: { frames: 0 } });
  const timed = (k, route, exact, ms) => ({ frameIndex: k, info: { ...frame(k).info, route, exact, stamps: { decodeStart: 0, decodeEnd: ms } } });
  c.take(timed(0, "htj2k-level", "unchecked", 2));
  c.take(timed(1, "htj2k-level", "unchecked", 4));
  let t = await c.telemetry();
  assert.deepEqual([t.allViewableMs, t.allExactMs], [null, null]);
  c.take(timed(5, "htj2k-openjph", true, 30));
  t = await c.telemetry();
  assert.ok(Number.isFinite(t.allViewableMs) && t.allViewableMs >= 0, "slice 2's whole makes every slice viewable");
  assert.equal(t.allExactMs, null);
  c.take(timed(3, "htj2k-openjph", true, 10));
  c.take(timed(4, "htj2k-openjph", true, 20));
  t = await c.telemetry();
  assert.ok(Number.isFinite(t.allExactMs) && t.allExactMs >= t.allViewableMs, "every slice's whole is here: every slice exact");
  assert.deepEqual(t.decodeMs, { view: null, level: 3, exact: 20 });

  const view = rig({ frames: 2, lossy: { q: 8, g: 1 } }).c;
  view.client.telemetry = c.client.telemetry;
  view.take(timed(0, "av1-webcodecs", "unchecked", 5));
  view.take(timed(1, "av1-dav1d", "unchecked", 7));
  view.client.requestFrame = (k) => Promise.resolve(timed(k - 2, "htj2k-openjph", true, 40));
  view.exactConnected = true;
  t = await view.telemetry();
  assert.ok(Number.isFinite(t.allViewableMs));
  assert.equal(t.allExactMs, null, "a view frame is never exact");
  view.current = 0;
  await view.showExact();
  view.current = 1;
  await view.showExact();
  t = await view.telemetry();
  assert.ok(Number.isFinite(t.allExactMs) && t.allExactMs >= t.allViewableMs, "both slices' exact frames asked and checked");
  assert.deepEqual(t.decodeMs, { view: 6, level: null, exact: 40 });
});

/**
 * `?strip=1`: each frame in the readiest state the client holds it in, read where it is: held in the store (decoded), the
 * consumer's `kept` (on the device), the store's owed misses (asked), else not asked; a level series' whole and level
 * picture, held, kept or asked, are their frame's, and a frame let go from memory but kept shows kept.
 */
test("the strip reads each frame's state from the store, the want and the cache", async () => {
  const { c } = rig({ frames: 6, budget: 2, held: [0, 1] });
  c.client.kept = new Set([0, 1, 4]);
  c.store.want([2, 3, 4]);
  let s = c.strip();
  assert.deepEqual([...s.states], [3, 3, 1, 1, 2, 0]);
  assert.equal(s.current, 0);
  c.take(frame(2));
  c.show(2);
  s = c.strip();
  assert.equal(s.current, 2);
  assert.deepEqual([...s.states].slice(0, 3).sort(), [2, 3, 3], "one of 0 and 1 let go, kept on the device; 2 held");
  const gone = rig({ frames: 6, budget: 1 }).c;
  gone.store.want([2, 3]);
  gone.take(frame(2));
  gone.take(frame(3));
  assert.deepEqual([...gone.strip().states], [0, 0, 3, 0, 0, 0], "3 arrived and let go, never kept: no longer awaited");
  const level = rig({ frames: 3, level: 1 }).c;
  level.client.kept = new Set([4]);
  level.take(frame(5));
  level.store.want([3]);
  assert.deepEqual([...level.strip().states], [1, 2, 3], "frame 0's whole asked: on the way");
});

/**
 * On a level series a whole frame whose check read false clears its slice as on any delivery (docs/client/design.md §Rules):
 * the withheld event says why, and its level picture is not painted in its place under a preview mark.
 */
test("a level series' whole checked false clears its slice", async () => {
  const { c, painted, events } = rig({ frames: 3, level: 1 });
  c.take(levelPicture(0));
  await c.repaint();
  const bad = frame(3);
  bad.info.exact = false;
  bad.info.reason = "htj2k gave 1, not 2";
  c.take(bad);
  await new Promise(setImmediate);
  assert.equal(painted.at(-1).f, null, `the slice clears (painted: ${painted.at(-1).f?.info.route})`);
  assert.deepEqual(events.filter(([t]) => t === "withheld").at(-1)?.[1], { i: 0, reason: "htj2k gave 1, not 2", exact: false });
});

/** A level picture arriving after its slice's whole checked false is not put: the slice stays cleared under its NOT EXACT mark. */
test("a late level picture of a whole checked false is not painted", async () => {
  const { c, painted, events } = rig({ frames: 3, level: 1 });
  const bad = frame(3);
  bad.info.exact = false;
  bad.info.reason = "htj2k gave 1, not 2";
  c.take(bad);
  c.take(levelPicture(0));
  await c.repaint();
  assert.equal(painted.at(-1).f, null, `the slice stays cleared (painted: ${painted.at(-1).f?.info.route})`);
  assert.equal(c.store.has(0), false);
  assert.deepEqual(events.filter(([t]) => t === "withheld").at(-1)?.[1], { i: 0, reason: "htj2k gave 1, not 2", exact: false });
});

/** A lost frame is named by its slice, as a refused one is: a level series' whole of frame 1 of 3 is frame 1, not 4. */
test("a lost whole is named by its slice", () => {
  const { c, events } = rig({ frames: 3, level: 1, retryMs: 1 });
  c.refused(4, "the session was lost and could not be re-dialled", true);
  assert.equal(events.filter(([t]) => t === "failed").at(-1)[1].i, 1);
});

/** A scripted session (a walk, a turn of one step, a jump, a lost frame wanted again, an exact slice failed), single and in groups, as the store's wants and the progress events: `log(g)`. */
async function wantSession(g) {
  const r = walkRig({ g, budget: g === 1 ? 4 : 12, retryMs: 5 });
  await r.walk(0, 6);
  await r.step(5);
  await r.step(6);
  const [lost, ...rest] = (r.c.show(17), r.c.store.asked);
  r.c.refused(lost, "lost with the connection", true);
  const group = (i) => Math.floor(i / g);
  for (const i of rest) for (let k = group(i) * g; k < (group(i) + 1) * g; k++) if (group(k) !== group(lost)) r.c.take(frame(k));
  await new Promise((done) => setTimeout(done, 20));
  await r.step(17);
  r.answer = () => Promise.reject(new Error("refused"));
  await r.c.showExact();
  await r.walk(17, 14);
  const progress = r.events.filter(([t]) => t === "progress").map(([, e]) => `${e.have}/${e.total}`);
  return { wants: r.wants, progress };
}

/** What `wantSession` gave on the controller that computed the order on every frame landed (55da266aa). */
const SESSION_WANTS = {
  1: ["1,2,0,3", "4", "5", "6", "7", "8", "17,18,16,19", "17", "15,14,13", "12"],
  4: ["1,0,2,3,4,5,6,7,8,9,10,11", "17,16,18,19,20,21,22,23,12,13,14,15", "17,16,18,19", "8,9,10,11"],
};
const SESSION_PROGRESS = {
  1: "1/4 2/4 3/4 4/4 4/4 4/4 4/4 4/4 4/4 1/4 2/4 3/4 4/4 2/4 3/4 4/4 4/4",
  4: [...Array(12).keys(), ...Array(12).keys(), 8, 9, 10, 11].map((k) => `${k + 1}/12`).join(" "),
};

/** The want order is computed on a want, not on a frame landed: the store's wants and the progress events of a scripted session are those of computing it on every frame. */
test("a scripted session's wants and progress are unchanged, single and in groups", async () => {
  for (const g of [1, 4]) {
    const { wants, progress } = await wantSession(g);
    assert.deepEqual(wants, SESSION_WANTS[g], `g ${g}: wants`);
    assert.deepEqual(progress.join(" "), SESSION_PROGRESS[g], `g ${g}: progress`);
  }
});

/** A frame landed sorts no order: only a want does. */
test("frames landing compute no want order", async () => {
  for (const g of [1, 4]) {
    const r = walkRig({ g, budget: g === 1 ? 4 : 12 });
    await r.walk(0, 3);
    r.c.show(4 * g);
    const sort = Array.prototype.sort;
    let sorts = 0;
    Array.prototype.sort = function (...a) {
      sorts += 1;
      return sort.apply(this, a);
    };
    try {
      for (const i of r.c.store.asked) r.c.take(frame(i));
    } finally {
      Array.prototype.sort = sort;
    }
    assert.ok(r.events.at(-1)[0] === "progress", `g ${g}: no frame landed`);
    assert.equal(sorts, 0, `g ${g}`);
  }
});

for (const [name, fn] of tests) {
  try {
    await fn();
  } catch (e) {
    failed++;
    console.error(`FAIL ${name}: ${e.message}`);
  }
}
console.log(`controller: ${tests.length - failed}/${tests.length} passed`);
process.exit(failed ? 1 : 0);
