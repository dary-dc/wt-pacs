// node client/view/controller.test.mjs — the controller and the frame store, with a recording paint and a fake downloader client.
import assert from "node:assert/strict";
import { asPainted, Controller, wantFrom } from "./controller.js";
import { windowTable } from "../paint/voi.js";

const tests = [];
const test = (name, fn) => tests.push([name, fn]);

/** A 3×2 grey frame of `bits` bits whose samples are their own index, 0 to 5, row by row. */
const frame = (i, bits = 16) => ({
  frameIndex: i,
  info: { pixels: new Uint16Array([0, 1, 2, 3, 4, 5]).buffer, width: 3, height: 2, bits, components: 1, signed: false, min: 0, max: 5, exact: true, stamps: {} },
});

/** A controller on a series of `frames`, its paints and the client's calls recorded; `held` frames already here; `wants`, the worker view's store. */
function rig({ frames = 4, held = [], fillMode = true, budget, wants, paint, paintAfter, lossy, bitsStored, channels, bits, width = 3, height = 2, window = { center: [3], width: [6] }, exactRetryMs } = {}) {
  const painted = [];
  const calls = [];
  const events = [];
  const c = new Controller({
    meta: { frameCount: frames, width, height, bitsStored, channels, ...(window && { window }), ...(lossy && { codec: "av1", lossy, exactSeries: "s" }) },
    fillMode,
    size: { width: 2, height: 3, dpr: 1 },
    emit: (type, e) => events.push([type, e]),
    paint: paint ?? ((f, display) => (painted.push({ f, display }), { uploaded: painted.at(-2)?.f !== f })),
    budget,
    paintAfter,
    exactRetryMs,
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

/** A step to a held frame paints it and sends the downloader nothing. */
test("a held frame is painted without a word to the downloader", async () => {
  const { c, painted, calls } = rig({ held: [0, 2] });
  await c.repaint();
  const before = painted.length;
  await c.show(2);
  assert.equal(painted.length, before + 1);
  assert.equal(painted.at(-1).f, c.store.get(2));
  assert.deepEqual(calls, []);
});

/** A step to a frame not here asks the downloader for it, once, and paints it when it comes. */
test("a miss is asked of the downloader, and painted on arrival", async () => {
  const { c, painted, calls } = rig({ held: [0] });
  await c.show(3);
  await c.repaint();
  assert.deepEqual(calls, ["ask 3"]);
  assert.equal(painted.at(-1).f, c.store.get(3));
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

/** Turned a quarter clockwise on a 2×3 canvas, the top-left pixel is the image's bottom-left sample; off the image is null. */
test("valueAt maps a canvas point back through the pose", async () => {
  const { c } = rig({ held: [0] });
  c.setDisplay({ pose: { fit: false, zoom: 1, panX: 0, panY: 0, rotate: 90, flipH: false, flipV: false } });
  assert.deepEqual(await c.valueAt(0, 0), { i: 0, x: 0, y: 1, stored: [3], modality: [3] });
  assert.deepEqual((await c.valueAt(1, 2)).stored, [2]);
  c.setDisplay({ pose: { fit: false, zoom: 1, panX: 0, panY: 0, rotate: 90, flipH: true, flipV: false } });
  assert.deepEqual((await c.valueAt(0, 0)).stored, [0]);
  c.size = { width: 4, height: 3, dpr: 1 };
  assert.equal(await c.valueAt(3, 0), null);
});

/** Past its budget the store lets go of the frame farthest from the current one, and a step back to it asks again. */
test("the memory window lets the farthest frame go", async () => {
  const { c, calls } = rig({ budget: 2 });
  for (const i of [0, 1, 3]) c.take(frame(i));
  assert.deepEqual([...c.store.keys()].sort(), [0, 1]);
  await c.show(3);
  assert.deepEqual(calls, ["ask 3"]);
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
  const c = new Controller({ meta: { frameCount: 5 }, fillMode: true, size: { width: 2, height: 3, dpr: 1 }, emit: () => {}, paint: () => ({}) });
  assert.deepEqual(c.want(), [0, 1, 2, 3, 4]);
});

/** Page view, a series over its window and no cache: the fill asks the window alone, nearest first, and in ascending order the frames ahead first. */
test("page view: the fill of a series over the window asks the window alone", () => {
  const { c } = rig({ frames: 10, budget: 4 });
  assert.deepEqual(c.want(), [0, 1, 2, 3]);
  c.current = 5;
  assert.deepEqual(c.want(), [5, 6, 4, 7]);
  c.ascending = true;
  assert.deepEqual(c.want(), [5, 6, 7, 4]);
  assert.deepEqual(rig({ frames: 4, budget: 4 }).c.want(), [0, 1, 2, 3]);
});

/** Worker view, a series over its window and no cache: each step asks only the frame entering the window, and every frame asked is kept on arrival. */
test("worker view: a step past the window asks only what the window keeps", async () => {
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

/** Page view, a series over its window and no cache: once linked, each step asks the frame entering the window before the step reaches it, and nothing outside it. */
test("page view: a step past the window asks the frames entering it ahead", async () => {
  const wants = [];
  const { c, calls } = rig({ frames: 10, budget: 4 });
  const sent = c.want();
  c.link({ ...c.client, want: (misses) => wants.push(misses.join()) }, sent);
  for (const i of sent) c.take(frame(i));
  const askedAt = {};
  for (const s of [1, 2, 3, 4, 5]) {
    const before = wants.length;
    await c.show(s);
    for (const w of wants.slice(before)) for (const i of w.split(",").map(Number)) {
      askedAt[i] = s;
      assert.ok(c.want().includes(i), `frame ${i} is in the window at step ${s}`);
      c.take(frame(i));
    }
  }
  assert.deepEqual(wants, ["4", "5", "6", "7"]);
  assert.ok(Object.entries(askedAt).every(([i, s]) => s < i), JSON.stringify(askedAt));
  assert.deepEqual(calls, []);
  const fits = rig({ frames: 4 }).c;
  fits.link(fits.client, fits.want());
  assert.equal(fits.store.downloader, null);
  const demand = rig({ frames: 10, budget: 4, fillMode: false });
  demand.c.link(demand.c.client, []);
  assert.equal(demand.c.store.downloader, null);
  await demand.c.show(6);
  assert.deepEqual(demand.calls, ["ask 6"]);
});

/** A frame asked outside the window does not count toward the fill: its time waits for the window's frames, and progress counts those held. */
test("the fill's progress counts the window's frames, not arrivals", async () => {
  const { c, events } = rig({ frames: 10, budget: 4 });
  for (const i of [0, 1, 2]) c.take(frame(i));
  await c.show(8);
  assert.equal(c.fillMs, null);
  assert.equal(events.filter(([t]) => t === "progress").at(-1)[1].have, 1);
});

/** Over the window with no cache, the fill is the window's: its time is taken, and progress reports it whole, once the window's frames are here. */
test("the fill of a series over the window ends with the window", () => {
  const { c, events } = rig({ frames: 10, budget: 4 });
  for (const i of [0, 1, 2]) c.take(frame(i));
  assert.equal(c.fillMs, null);
  c.take(frame(3));
  assert.notEqual(c.fillMs, null);
  assert.deepEqual(events.filter(([t]) => t === "progress").at(-1)[1].total, 4);
});

/** In groups past the window, the want is whole groups, at least two: the frame's own and the neighbour on the side it is nearer, nearest first; keyframe-only series keep the frame window. */
test("in groups, the window is the frame's group and its nearer neighbour", () => {
  const groups = (c) => [...new Set(wantFrom(c, 50, true, false, 15, 8).map((i) => i >> 3))].sort((a, b) => a - b).join();
  assert.deepEqual([3, 4, 0, 49].map(groups), ["0,1", "0,1", "0,1", "5,6"]);
  assert.deepEqual([19, 20].map(groups), ["1,2", "2,3"]);
  const odd = [...new Set(wantFrom(4, 12, true, false, 3, 3).map((i) => Math.floor(i / 3)))].sort().join();
  assert.equal(odd, "1,2", "at equal distance, the later group");
  assert.deepEqual(wantFrom(20, 50, true, false, 15, 8).slice(0, 3), [20, 21, 19]);
  assert.equal(wantFrom(20, 50, true, false, 40, 8).length, 40);
  assert.deepEqual(wantFrom(20, 50, true, false, 4, 1), [20, 21, 19, 22]);
});

/** With a cache the whole series is still wanted past the window: a frame let go is on disk, not asked again. */
test("cache: the want stays the whole series past the window", () => {
  const { c } = rig({ frames: 6, budget: 2 });
  c.store.cache = cacheOf([], []);
  assert.deepEqual(c.want(), [0, 1, 2, 3, 4, 5]);
});

/** At equal distance from the current frame the earlier one goes, as the want ranks it last; the frame the want ranks first stays. */
test("the memory window lets go what the want ranks last", () => {
  const { c } = rig({ frames: 4, budget: 2 });
  c.store.near = 1;
  for (const i of [1, 2, 0]) c.take(frame(i));
  assert.deepEqual([...c.store.keys()].sort(), [1, 2]);
});

/** Under the worker view a frame that arrived and was let go is no longer owed: a step to it asks the downloader again, and is owed no longer once here. */
test("worker view: a frame let go past the budget is asked again", async () => {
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

/** Under the worker view a step to a held frame paints it and sends the downloader nothing, on demand and filling. */
test("worker view: a held frame is painted with no downloader message", async () => {
  for (const fillMode of [false, true]) {
    const wants = [];
    const { c, painted, calls } = rig({ held: [0, 1, 2, 3], fillMode, wants });
    await c.repaint();
    const before = painted.length;
    await c.show(2);
    assert.equal(painted.length, before + 1);
    assert.equal(painted.at(-1).f, c.store.get(2));
    assert.deepEqual([wants, calls], [[], []]);
  }
});

/** The store sends the misses alone, in the controller's order, nearest the current frame first; the same misses are not sent twice. */
test("worker view: the misses go to the downloader in the want's order, once", async () => {
  const wants = [];
  const { c, calls } = rig({ frames: 8, held: [0, 2], wants });
  c.show(5);
  c.show(1);
  c.show(1);
  assert.deepEqual(wants, ["5,6,4,7,3,1", "1,3,4,5,6,7"]);
  assert.deepEqual(calls, []);
});

/** Under the lab's `waitAhead` the misses go in ascending order from the current frame, wrapping past the last. */
test("worker view, waitAhead: the want ascends from the current frame and wraps", async () => {
  const wants = [];
  const { c, calls } = rig({ frames: 8, held: [0, 2], wants });
  c.ascending = true;
  c.show(5);
  assert.deepEqual(wants, ["5,6,7,1,3,4"]);
  assert.deepEqual(calls, []);
});

/** A frame of a replaced want that arrives is kept, and only the current frame is painted; on demand the want is that frame alone. */
test("worker view: a frame of a replaced want is kept", async () => {
  const wants = [];
  const { c, painted } = rig({ held: [0], fillMode: false, wants });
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
  const { c, events } = rig({ held: [0], fillMode: false, wants, paint: () => Promise.reject(new Error("context lost")) });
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

/** A refused frame is withheld: no later want of the worker view's store names it again, and a step onto it waits for nothing. */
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

/** A step of the page view onto a refused frame asks nothing, and so does a step onto a frame whose ask failed. */
test("the page view never asks a withheld frame again", async () => {
  const { c, calls } = rig({ held: [0] });
  c.refused(2, "refused by the server");
  c.client.requestFrame = (i) => (calls.push(`ask ${i}`), Promise.reject(new Error(`frame ${i} unavailable: refused`)));
  await c.show(3);
  await c.show(2);
  await c.show(3);
  assert.deepEqual(calls, ["ask 3"]);
});

/** A lost ask whose re-dials ran out is asked once more, not withheld; lost a second time, it is withheld. docs/client/design.md §Decided */
test("worker view: a lost fill frame is wanted once more, then withheld", async () => {
  const wants = [];
  const { c, events } = rig({ held: [0], wants });
  c.show(0);
  const reason = "the session was lost and could not be re-dialled";
  c.refused(2, reason, true);
  assert.equal(c.store.withheld.has(2), false, "not withheld after one loss");
  assert.deepEqual(wants, ["1,2,3", "1,2,3"], "asked once more at once");
  c.refused(2, reason, true);
  assert.equal(c.store.withheld.get(2), reason, "withheld after the second loss");
  c.show(1);
  assert.ok(wants.slice(2).every((w) => !w.split(",").includes("2")), `no later want names it (${wants})`);
  assert.deepEqual(c.store.want(c.want()), [1, 3], "the misses leave it out");
  assert.equal(events.filter(([t]) => t === "failed").length, 2);
});

/** A want whose own re-dial failed fails its frames as lost: each is wanted again, none withheld, though none was asked before. */
test("worker view: a want's frames failed by its re-dial are wanted again", async () => {
  const wants = [];
  const { c } = rig({ held: [0], wants });
  c.show(0);
  for (const i of [1, 2, 3]) c.refused(i, "no route", true);
  assert.deepEqual([...c.store.withheld.keys()], [], "none withheld");
  assert.deepEqual(c.store.want(c.want()), [1, 2, 3], "every one still a miss");
  assert.ok(wants.at(-1).split(",").includes("1") && wants.at(-1).split(",").includes("3"), `wanted again (${wants})`);
});

/** A lost ask is asked once more only while it is the current frame; a reader who stepped away asks it on return. */
test("page view: a lost ask is not asked again once the reader has stepped away, and is on return", async () => {
  const { c, calls } = rig({ held: [0] });
  let reject;
  c.client.requestFrame = (i) => (calls.push(`ask ${i}`), i === 2 && !reject ? new Promise((_, r) => (reject = r)) : Promise.resolve(frame(i)));
  const step = c.show(2);
  await c.show(3);
  reject(Object.assign(new Error("frame 2 unavailable: no route"), { lost: true }));
  await step;
  for (let n = 0; n < 5; n++) await Promise.resolve();
  assert.deepEqual(calls, ["ask 2", "ask 3"], "not asked while the reader is on 3");
  assert.equal(c.current, 3, "the view stays where the reader is");
  assert.equal(c.store.withheld.has(2), false);
  await c.show(2);
  assert.deepEqual(calls, ["ask 2", "ask 3", "ask 2"], "asked on return");
});

/** In the page view a lost ask on the current frame is asked once more; lost again, the step asks nothing more. */
test("page view: a lost ask is asked once more, then withheld", async () => {
  const { c, calls } = rig({ held: [0] });
  const lost = (i) => Promise.reject(Object.assign(new Error(`frame ${i} unavailable: the session was lost and could not be re-dialled`), { lost: true }));
  c.client.requestFrame = (i) => (calls.push(`ask ${i}`), i === 2 ? lost(i) : Promise.resolve(frame(i)));
  await c.show(2);
  for (let n = 0; n < 5; n++) await Promise.resolve();
  assert.deepEqual(calls, ["ask 2", "ask 2"]);
  assert.equal(c.store.withheld.has(2), true);
  await c.show(3);
  await c.show(2);
  assert.deepEqual(calls, ["ask 2", "ask 2", "ask 3"]);
});

/** The current frame withheld clears the view: the previous slice's picture is never left under the new slice. */
test("a withheld current frame paints nothing in its place", async () => {
  const { c, painted, events } = rig({ held: [0], fillMode: false });
  await c.repaint();
  c.client.requestFrame = () => new Promise(() => {});
  c.show(1);
  c.refused(1, "a depth cut's frame decoded at 16 bits");
  assert.equal(painted.at(-1).f, null);
  await c.repaint();
  assert.deepEqual(events.filter(([t]) => t === "withheld").at(-1)[1], { i: 1, reason: "a depth cut's frame decoded at 16 bits" });
  await c.show(1);
  assert.equal(painted.at(-1).f, null, "a step back onto it clears again");
});

/** The ledger hands a lab harness the fill's time once every frame is here and none before, and each frame's reads and decode end. */
test("the ledger carries the fill's time and each frame's media reads", async () => {
  const { c } = rig({ frames: 2 });
  c.client.stats = () => ({ resumedAt: [] });
  c.issuedAt = performance.timeOrigin + performance.now() - 40;
  const take = (i) => c.take({ ...frame(i), info: { ...frame(i).info, stamps: { lastByte: 1, mediaReads: 7 + i, decodeEnd: 50 + i } } });
  take(0);
  assert.equal((await c.ledger()).fillMs, null);
  take(1);
  const { fillMs, frames } = await c.ledger();
  assert.ok(fillMs >= 40 && fillMs < 1000, `fill ${fillMs} ms`);
  assert.deepEqual(frames.map((f) => f.mediaReads), [7, 8]);
  assert.deepEqual(frames.map((f) => f.decoded), [50, 51]);
});

/** A cache holding `present`, whose reads answer `read(i)` (null: the check failed) and whose writes are logged in `log`. */
function cacheOf(present, log, read = (i) => frame(i).info) {
  return {
    present: new Set(present),
    read: async (i) => (log.push(`read ${i}`), read(i) && { ...read(i), route: "cache" }),
    write: async (i) => (log.push(`write ${i}`), true),
  };
}
const settled = () => new Promise(setImmediate);

/** A frame on disk is read and painted when stepped to, and the downloader hears nothing: it is no miss. */
test("cache: a frame on disk is painted with no downloader message", async () => {
  const wants = [];
  const log = [];
  const { c, painted } = rig({ held: [0], fillMode: false, wants });
  c.store.cache = cacheOf([2], log);
  await c.show(2);
  await c.repaint();
  assert.deepEqual(wants, []);
  assert.deepEqual(log, ["read 2"]);
  assert.equal(painted.at(-1).f, c.store.get(2));
  assert.equal(c.store.get(2).info.route, "cache");
});

/** A read-back that fails its check is asked of the downloader at its own place in the want, and painted when it comes. */
test("cache: a corrupted entry is asked again at its want position", async () => {
  const wants = [];
  const { c, painted } = rig({ frames: 5, held: [0], wants });
  c.store.cache = cacheOf([1, 3], [], (i) => i !== 1 && frame(i).info);
  c.show(2);
  await settled();
  assert.deepEqual(wants, ["2,4", "2,1,4"]);
  assert.equal(c.store.reasked, 1);
  c.take(frame(1));
  c.show(1);
  await c.repaint();
  assert.equal(painted.at(-1).f.info.route, undefined);
  assert.equal(painted.at(-1).f, c.store.get(1));
});

/** The frame on screen is painted before its write is asked, and a frame read from the cache is not written again. */
test("cache: the write lands after the paint", async () => {
  const log = [];
  const draw = Promise.withResolvers();
  const { c } = rig({ held: [], paint: async (f) => (await draw.promise, log.push(`painted ${f.info.route ?? "wire"}`)), wants: [] });
  c.store.cache = cacheOf([1], log);
  c.store.want(c.want());
  c.take(frame(0));
  await settled();
  draw.resolve();
  await c.store.painted();
  await settled();
  assert.deepEqual(log, ["read 1", "painted wire", "write 0"]);
});

/** A reopen whose frames are all on disk sends the downloader no miss, at the start or after it, and reads them in the want's order. */
test("cache: a reopen asks nothing for stored frames", async () => {
  const wants = [];
  const log = [];
  const { c } = rig({ frames: 4, held: [], wants: null });
  c.store.cache = cacheOf([0, 1, 2, 3], log);
  c.current = 2;
  const sent = c.store.want(c.want());
  c.store.link({ want: (m) => wants.push(m.join()) }, sent);
  await settled();
  assert.deepEqual([sent, wants], [[], []]);
  assert.deepEqual(log, ["read 2", "read 3", "read 1", "read 0"]);
  assert.equal(c.received, 4);
});

/** Past the memory budget, a frame read from disk and let go is not read again under the same want. */
test("cache: a frame on disk is read once a want", async () => {
  const log = [];
  const { c } = rig({ frames: 4, budget: 2, held: [], wants: [] });
  c.store.cache = cacheOf([0, 1, 2, 3], log);
  c.store.want(c.want());
  await settled();
  assert.deepEqual(log, ["read 0", "read 1", "read 2", "read 3"]);
  assert.deepEqual([...c.store.keys()].sort(), [0, 1]);
});

/** A miss found while the downloader connects reaches it once linked, beside the want that rode its start. */
test("cache: a miss found before the downloader is linked is sent on link", async () => {
  const wants = [];
  const { c } = rig({ frames: 3, held: [], wants: null });
  c.store.cache = cacheOf([0, 1], [], (i) => i !== 0 && frame(i).info);
  const sent = c.store.want(c.want());
  await settled();
  c.store.link({ want: (m) => wants.push(m.join()) }, sent);
  assert.deepEqual([sent, wants], [[2], ["0,2"]]);
});

/** The store acks a frame it holds at once, and one past its budget only once the frame is written. */
test("cache: a frame is acked once held within the budget or written", async () => {
  const acks = [];
  const write = Promise.withResolvers();
  const { c } = rig({ frames: 4, budget: 1, held: [] });
  c.store.cache = { present: new Set(), read: async () => null, write: () => write.promise };
  c.take({ ...frame(0), ack: () => acks.push(0) });
  c.take({ ...frame(3), ack: () => acks.push(3) });
  await settled();
  assert.deepEqual(acks, [0]);
  write.resolve(true);
  await settled();
  assert.deepEqual(acks, [0, 3]);
});

/** A lab's `flip` changes one sample before the digest, so a check that compares digests must fail; the frame held is untouched. */
test("the ledger's flip changes the digest, not the frame", async () => {
  const { c } = rig({ frames: 1, held: [0] });
  c.client.stats = () => ({ resumedAt: [] });
  const [plain] = (await c.ledger()).frames;
  const [flipped] = (await c.ledger({ flip: true })).frames;
  const [again] = (await c.ledger()).frames;
  assert.notEqual(flipped.sha, plain.sha);
  assert.equal(again.sha, plain.sha);
});

/** Frame `i` of the exact series: other samples than the optimal-quality one's, and `exact` as its decoder checked it. */
const exactFrame = (i, exact = true) => ({ frameIndex: i, info: { ...frame(i).info, pixels: new Uint16Array([9, 9, 9, 9, 9, 9]).buffer, exact, route: "htj2k", reason: exact === false ? "digest" : undefined } });

/** An optimal-quality series' rig whose exact series answers each ask through `answer(i)`, the asks recorded. */
function optimalRig(answer = (i) => Promise.resolve(exactFrame(i)), opts = {}) {
  const r = rig({ held: [0, 1, 2, 3], lossy: { q: 30, g: 1, depth: 10 }, ...opts });
  r.exactAsks = [];
  r.c.exactClient = { requestFrame: (i) => (r.exactAsks.push(i), answer(i)) };
  r.labels = () => r.events.filter(([t]) => t === "shown").map(([, e]) => e.quality);
  return r;
}

/**
 * The exact request paints frame i of the exact series in place of the optimal-quality one and changes nothing else: the store
 * keeps every optimal-quality frame, the downloader is asked nothing, a step away and back paints the optimal-quality frame again.
 */
test("the exact request paints the exact series' frame in place, and nothing else", async () => {
  const { c, painted, calls, exactAsks, labels } = optimalRig();
  const before = [...c.store.keys()].map((i) => c.store.get(i));
  c.show(1);
  await c.showExact();
  await c.repaint();
  assert.deepEqual(exactAsks, [1]);
  assert.equal(new Uint16Array(painted.at(-1).f.info.pixels)[0], 9);
  assert.equal(labels().at(-1), "lossless");
  assert.deepEqual([...c.store.keys()].map((i) => c.store.get(i)), before);
  assert.equal(new Uint16Array(c.store.get(1).info.pixels)[0], 0);
  assert.equal(c.received, 4);
  await c.show(2);
  assert.equal(painted.at(-1).f, c.store.get(2));
  c.show(1);
  assert.equal(painted.at(-1).f, c.store.get(1));
  assert.equal(labels().at(-1), "optimal");
  await c.showExact();
  await c.showOptimal();
  assert.equal(painted.at(-1).f, c.store.get(1));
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
  assert.equal(left.painted.at(-1).f, left.c.store.get(0));
  assert.equal(left.labels().at(-1), "optimal");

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

/** A lost exact ask is asked again once, and the label says asking, never failed, until the frame comes. docs/client/design.md §Decided */
test("a lost exact ask is asked again once, the label asking until the frame comes", async () => {
  const answers = [lostAsk(), Promise.resolve(exactFrame(1))];
  const r = optimalRig(() => answers.shift(), { exactRetryMs: 20 });
  await r.c.show(1);
  const asked = r.c.showExact();
  await new Promise((done) => setTimeout(done, 5));
  await r.c.repaint();
  await asked;
  assert.deepEqual(r.exactAsks, [1, 1]);
  const runs = r.labels().filter((q, k, a) => q !== a[k - 1]);
  assert.deepEqual(runs, ["optimal", "asking", "lossless"]);
  assert.ok(!r.events.some(([t]) => t === "failed"));
});

/** One re-ask only: lost again, the label is failed with the transport's reason. */
test("an exact ask lost twice is failed after its one re-ask", async () => {
  const r = optimalRig(lostAsk, { exactRetryMs: 0 });
  await r.c.showExact();
  assert.deepEqual(r.exactAsks, [0, 0]);
  assert.equal(r.labels().at(-1), "failed");
  assert.match(r.events.findLast(([t]) => t === "failed")[1].reason, /could not be re-dialled/);
});

/** A refusal by the server is its answer, which asking again repeats: it is not asked again. */
test("an exact ask the server refused is not asked again", async () => {
  const r = optimalRig(() => rejected("frame 0 unavailable: no such frame", false), { exactRetryMs: 0 });
  await r.c.showExact();
  assert.deepEqual(r.exactAsks, [0]);
  assert.equal(r.labels().at(-1), "failed");
});

/** A frame that came and failed its check is a verdict, not a lost ask: it is not asked again. */
test("an exact frame that failed its check is not asked again", async () => {
  const r = optimalRig((i) => Promise.resolve(exactFrame(i, false)), { exactRetryMs: 0 });
  await r.c.showExact();
  assert.deepEqual(r.exactAsks, [0]);
  assert.equal(r.labels().at(-1), "failed");
});

/** A reader who leaves the frame, or goes back to optimal quality, ends the re-ask. */
test("leaving the frame ends the re-ask of a lost exact ask", async () => {
  for (const leave of [(c) => c.showOptimal(), (c) => c.show(1)]) {
    const r = optimalRig(lostAsk, { exactRetryMs: 20 });
    const asked = r.c.showExact();
    await new Promise((done) => setTimeout(done, 5));
    await leave(r.c);
    await asked;
    assert.deepEqual(r.exactAsks, [0]);
    assert.equal(r.labels().at(-1), "optimal");
  }
});

/**
 * A depth cut's frames reach the painter with their shift, the exact frame painted in place without one; its window
 * from the decoded range and the sample under the cursor are at full depth.
 */
test("a depth cut's frames are painted with their shift, the exact frame without", async () => {
  const r = optimalRig(undefined, { lossy: { q: 8, g: 1, depth: 10, bitsStored: 12 }, bitsStored: 12, bits: 10, window: null });
  await r.c.repaint();
  assert.equal(r.painted.at(-1).f.info.cutShift, 2);
  assert.deepEqual(r.painted.at(-1).display.voi, { center: 10, width: 21, function: "LINEAR" });
  r.c.size = { width: 3, height: 2, dpr: 1 };
  assert.deepEqual((await r.c.valueAt(2.5, 1.5)).stored, [20]);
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

/** Frames that arrive while the pair is fetched are held, not painted or labelled; the check's pass paints the current one. */
test("no frame is painted or labelled before the pair's check passes", async () => {
  const check = Promise.withResolvers();
  const { c, painted, events } = rig({ lossy: { q: 8, g: 1, depth: 16 }, paintAfter: check.promise });
  c.take(frame(0));
  c.take(frame(1));
  c.show(1);
  await new Promise((r) => setTimeout(r, 10));
  assert.equal(painted.length, 0);
  assert.equal(events.filter(([t]) => t === "shown").length, 0);
  check.resolve();
  await c.repaint();
  assert.deepEqual(painted.map((p) => p.f), [c.store.get(1)]);
  assert.deepEqual(events.filter(([t]) => t === "shown").map(([, e]) => [e.i, e.quality]), [[1, "optimal"]]);
});

/** A pair whose check fails holds the paint for good: every frame arrives, none is painted or labelled. */
test("a pair that fails its check paints nothing", async () => {
  const { c, painted, events } = rig({ lossy: { q: 8, g: 1, depth: 16 }, paintAfter: new Promise(() => {}) });
  for (const i of [0, 1, 2, 3]) c.take(frame(i));
  c.show(2);
  c.setDisplay({ invert: true });
  await new Promise((r) => setTimeout(r, 10));
  assert.equal(c.received, 4);
  assert.equal(painted.length, 0);
  assert.equal(events.filter(([t]) => t === "shown").length, 0);
});

/** A jump mid-group then a scroll on through it: the group's frames arrived with the jump, so the scroll asks nothing. */
test("a scroll through a group after a jump into it asks nothing", async () => {
  for (const g of [1, 8, 16]) {
    const { c, calls } = rig({ frames: 40, fillMode: false });
    // The downloader's answer to an ask mid-group: the asked frame, the rest of its group as frames nobody waits on.
    c.client.requestFrame = (i) => {
      calls.push(`ask ${i}`);
      for (let k = i - (i % g); k < Math.min(i - (i % g) + g, 40); k++) if (k !== i) c.take(frame(k));
      return Promise.resolve(frame(i));
    };
    await c.show(21);
    for (let i = 22; i < 21 - (21 % g) + g; i++) await c.show(i);
    assert.deepEqual(calls, ["ask 21"], `G = ${g}`);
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
  await r.c.showOptimal();
  const runs = r.labels().filter((q, k, a) => q !== a[k - 1]);
  assert.deepEqual(runs, ["optimal", "asking", "failed", "asking", "lossless", "optimal"]);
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
  r.c.exactClient = null;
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
  r.c.showOptimal();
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
