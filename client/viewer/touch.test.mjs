// node client/viewer/touch.test.mjs — a finger scrolls the slices by distance, one a refresh; two pinch and pan; the button; a mouse untouched.
import assert from "node:assert/strict";
import { SLICE_PX, TAP_MS, TAP_PX, pinched, slicesBy, touchOn } from "./touch.js";

/** A canvas 400 × 800 CSS px at the page's origin, a bar button, a slice store of `n`, and a refresh run by hand. */
function rig(n, { touchPoints = 5, start = 0, painted = true } = {}) {
  const on = {};
  const el = { addEventListener: (t, f) => (on[t] = f), setPointerCapture: () => {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 400, height: 800 }) };
  const button = { hidden: false, textContent: "" };
  const frames = [];
  const r = { t: 0, taps: 0, current: start, shownAt: [], paused: 0, levels: [], pose: { zoom: 1, panX: 0, panY: 0 }, frames, button };
  touchOn(el, button, {
    slices: n,
    current: () => r.current,
    show: (i) => (r.shownAt.push(i), (r.current = i)),
    pause: () => (r.paused += 1),
    level: { from: (x, y) => (painted ? { x, y } : null), to: (d, x, y) => r.levels.push([x - d.x, y - d.y]) },
    pose: () => r.pose,
    setPose: (p) => (r.pose = p),
    tapped: () => (r.taps += 1),
    frame: (f) => frames.push(f),
    touchPoints,
  });
  const ev = (pointerId, x, y, pointerType = "touch") => ({ pointerId, clientX: x, clientY: y, pointerType, button: 0, timeStamp: r.t });
  r.down = (id, x, y, type) => on.pointerdown(ev(id, x, y, type));
  r.move = (id, x, y, type) => on.pointermove(ev(id, x, y, type));
  r.up = (id, type) => on.pointerup({ ...ev(id, 0, 0, type), type: "pointerup" });
  r.cancel = (id) => on.pointercancel({ ...ev(id, 0, 0), type: "pointercancel" });
  /** Runs one screen refresh: the frame callbacks queued before it. */
  r.refresh = () => frames.splice(0).forEach((f) => f());
  r.settle = () => {
    for (let k = 0; k < 1000 && frames.length; k++) r.refresh();
  };
  return r;
}

/** Travel to slices: 8 CSS px a slice, down the next, the rest carried so slow moves add up; the distance is the same for every series. */
assert.equal(SLICE_PX, 8);
assert.deepEqual(slicesBy(0, 7), { slices: 0, carry: 7 });
assert.deepEqual(slicesBy(7, 1), { slices: 1, carry: 0 });
assert.deepEqual(slicesBy(0, 20), { slices: 2, carry: 4 });
assert.deepEqual(slicesBy(0, -20), { slices: -2, carry: -4 });
for (const n of [50, 280]) {
  const r = rig(n, { start: 10 });
  r.down(1, 200, 400);
  for (let y = 401; y <= 480; y++) r.move(1, 200, y);
  r.settle();
  assert.equal(r.current, 20, `${n} slices: 80 px down is 10 slices`);
  r.move(1, 200, 456);
  r.settle();
  assert.equal(r.current, 17, `${n} slices: 24 px back up is 3 slices`);
}

/** By distance, never by position: a finger landing anywhere moves nothing until it moves. */
{
  const r = rig(50, { start: 25 });
  r.down(1, 200, 790);
  r.settle();
  assert.equal(r.current, 25);
  assert.deepEqual(r.shownAt, []);
}

/** The ends: it stops at the last and the first slice, never wraps, and turns back at once once there. */
{
  const r = rig(50, { start: 45 });
  r.down(1, 200, 0);
  r.move(1, 200, 400);
  r.settle();
  assert.equal(r.current, 49);
  assert.ok(r.shownAt.every((i) => i >= 0 && i <= 49), "never wraps");
  r.move(1, 200, 407);
  r.move(1, 200, 399);
  r.settle();
  assert.equal(r.current, 48, "one slice back up from the end, with no overshoot to unwind, not even a part of a slice");
  r.move(1, 200, -2000);
  r.settle();
  assert.equal(r.current, 0);
  r.move(1, 200, -2007);
  r.move(1, 200, -1999);
  r.settle();
  assert.equal(r.current, 1, "and from the first slice alike");
  assert.ok(r.shownAt.every((i, k) => Math.abs(i - (k ? r.shownAt[k - 1] : 45)) === 1), "each slice the next one over: no wrap, no leap");
}

/** One slice a refresh, each in turn: a quick move of 10 slices is 10 refreshes, no slice passed; lifted, it shows the rest the hand covered and stops. */
{
  const r = rig(280, { start: 100 });
  r.down(1, 200, 100);
  r.move(1, 200, 180);
  assert.deepEqual(r.shownAt, [], "nothing shown before a refresh");
  r.refresh();
  assert.deepEqual(r.shownAt, [101]);
  r.refresh();
  r.refresh();
  assert.deepEqual(r.shownAt, [101, 102, 103]);
  r.up(1);
  r.settle();
  assert.deepEqual(r.shownAt, [101, 102, 103, 104, 105, 106, 107, 108, 109, 110], "the hand's distance, and no step past it");
  /** A finger landing again before the screen caught up adds to where the hand had reached: strokes add up. */
  const s = rig(280, { start: 100 });
  s.down(1, 200, 100);
  s.move(1, 200, 180);
  s.refresh();
  s.up(1);
  s.down(2, 200, 100);
  s.move(2, 200, 180);
  s.settle();
  assert.equal(s.current, 120);
  assert.ok(s.shownAt.every((i, k) => i === 101 + k), "every slice in turn");
}

/** A slice shown another way between two strokes (a key, the slider): the next stroke starts from it. */
{
  const r = rig(50, { start: 10 });
  r.down(1, 200, 100);
  r.move(1, 200, 116);
  r.settle();
  r.up(1);
  r.current = 30;
  r.down(1, 200, 100);
  r.move(1, 200, 108);
  r.settle();
  assert.equal(r.current, 31);
}

/** Another input during a lifted flick's trail wins: the slider, a key or cine moves the slice and the trail stops there, never walking back. */
for (const [input, move] of [
  ["the slider", (r) => (r.current = 250)],
  ["a key", (r) => (r.current -= 1)],
  ["cine", (r) => (r.current += 1)],
]) {
  const r = rig(280, { start: 0 });
  r.down(1, 200, 0);
  r.move(1, 200, 800);
  r.up(1);
  for (let k = 0; k < 5; k++) r.refresh();
  move(r);
  const moved = r.current;
  const shown = r.shownAt.length;
  if (input === "cine") for (let k = 0; k < 3; k++) r.refresh(), (r.current += 1);
  r.settle();
  assert.equal(r.shownAt.length, shown, `${input}: the trail shows nothing after it`);
  assert.equal(r.current, input === "cine" ? moved + 3 : moved, `${input}: the slice stays the other input's`);
}

/** A finger landing pauses cine. */
{
  const r = rig(50);
  r.down(1, 200, 100);
  assert.equal(r.paused, 1);
}

/** A second finger landing ends the first one's scroll where it stands and pinches from there; zoom by spread, about the midpoint. */
{
  const r = rig(280, { start: 100 });
  r.down(1, 100, 320);
  r.move(1, 100, 400);
  r.refresh();
  r.refresh();
  r.down(2, 300, 400);
  r.settle();
  assert.equal(r.current, 102, "the second finger stops the first's scroll where it stands");
  assert.deepEqual(r.pose, { zoom: 1, panX: 0, panY: 0 }, "a finger landing moves nothing");
  r.move(1, 100, 400);
  r.move(2, 300, 400);
  r.settle();
  assert.equal(r.current, 102, "two fingers never scroll");
  r.move(1, 0, 400);
  r.move(2, 400, 400);
  assert.equal(r.pose.zoom, 2);
  // The canvas centre is (200, 400); the midpoint (200, 400) stays put, so no pan.
  assert.deepEqual([r.pose.panX, r.pose.panY], [0, 0]);
  /** The second finger leaving: the first does nothing until every finger is up, then a finger scrolls afresh. */
  r.up(2);
  r.move(1, 0, 600);
  r.settle();
  assert.equal(r.current, 102);
  assert.equal(r.pose.zoom, 2);
  r.up(1);
  r.down(3, 200, 400);
  r.move(3, 200, 408);
  r.settle();
  assert.equal(r.current, 103);
}

/** A third finger is ignored: landing and leaving, it neither moves the pose nor ends the pinch. */
{
  const r = rig(50, { start: 5 });
  r.down(1, 100, 400);
  r.down(2, 300, 400);
  r.down(3, 200, 100);
  r.move(3, 200, 700);
  assert.deepEqual(r.pose, { zoom: 1, panX: 0, panY: 0 });
  r.up(3);
  r.move(1, 0, 400);
  r.move(2, 400, 400);
  assert.equal(r.pose.zoom, 2);
  assert.equal(r.current, 5);
}

/** The pinch keeps the picture's point under the fingers' midpoint under it, and a two-finger drag pans by the midpoint's move. */
{
  const pose = { zoom: 1, panX: 10, panY: -20, rotate: 90 };
  const z = pinched(pose, [[-50, 0], [50, 0]], [[-100, 0], [100, 0]]);
  assert.deepEqual(z, { zoom: 2, panX: 20, panY: -40, rotate: 90 });
  const off = pinched(pose, [[50, 50], [150, 50]], [[50, 50], [250, 50]]);
  // Midpoint 100 → 150, spread 2×: the image point under (100, 50), at offset (90, 70) from the image centre, stays under the midpoint.
  assert.deepEqual(off, { zoom: 2, panX: 150 - 2 * 90, panY: 50 - 2 * 70, rotate: 90 });
  const pan = pinched(pose, [[0, 0], [100, 0]], [[30, 40], [130, 40]]);
  assert.deepEqual(pan, { zoom: 1, panX: 40, panY: 20, rotate: 90 });
}

/** The finger button: one finger moves window and level and back; it names what a finger does; a pinch still zooms in either. */
{
  const r = rig(50, { start: 5 });
  assert.equal(r.button.hidden, false);
  assert.equal(r.button.textContent, "finger: slices");
  r.button.onclick();
  assert.equal(r.button.textContent, "finger: window");
  r.down(1, 100, 100);
  r.move(1, 130, 160);
  r.settle();
  assert.equal(r.current, 5, "no scroll in window mode");
  assert.deepEqual(r.levels, [[30, 60]]);
  assert.equal(r.paused, 0, "window and level leave cine alone");
  r.down(2, 300, 100);
  r.move(1, 0, 100);
  assert.deepEqual(r.levels, [[30, 60]], "the second finger ends window and level where it stands");
  r.up(1);
  r.up(2);
  r.button.onclick();
  assert.equal(r.button.textContent, "finger: slices");
  r.down(1, 100, 100);
  r.move(1, 100, 116);
  r.settle();
  assert.equal(r.current, 7);
}

/** Window and level on a finger landing before any frame is shown: nothing moves, nothing throws. */
{
  const r = rig(50, { painted: false });
  r.button.onclick();
  r.down(1, 100, 100);
  r.move(1, 150, 150);
  assert.deepEqual(r.levels, []);
}

/** Hidden where there is no touch. */
assert.equal(rig(50, { touchPoints: 0 }).button.hidden, true);

/** A mouse and a pen are not this module's: they move no slice, no window, no pose. */
for (const type of ["mouse", "pen"]) {
  const r = rig(50, { start: 5 });
  r.down(1, 100, 100, type);
  r.move(1, 100, 300, type);
  r.down(2, 300, 100, type);
  r.move(2, 400, 100, type);
  r.settle();
  assert.equal(r.current, 5, type);
  assert.deepEqual(r.levels, [], type);
  assert.deepEqual(r.pose, { zoom: 1, panX: 0, panY: 0 }, type);
  assert.equal(r.paused, 0, type);
}

/** A cancelled touch (the phone turned, the browser took it) ends the gesture as a lift does. */
{
  const r = rig(50, { start: 5 });
  r.down(1, 100, 100);
  r.move(1, 100, 180);
  r.cancel(1);
  r.settle();
  assert.deepEqual(r.shownAt, []);
}


/** A tap: one finger that never strays 8 px from where it landed, steps no slice and lifts within 400 ms; the controls' toggle. docs/design/phone-screen.md §3 */
{
  assert.equal(TAP_PX, 8);
  assert.equal(TAP_MS, 400);
  const tapOf = (moves, { lift = 100, start = 25, window = false } = {}) => {
    const r = rig(50, { start });
    if (window) r.button.onclick();
    r.down(1, 200, 400);
    for (const [x, y] of moves) r.move(1, 200 + x, 400 + y), r.settle();
    r.t = lift;
    r.up(1);
    return r;
  };
  assert.equal(tapOf([]).taps, 1, "a still touch is a tap");
  assert.equal(tapOf([[5, 5]]).taps, 1, "7.1 px away is a tap");
  assert.equal(tapOf([[0, 7], [0, 0]]).taps, 1, "7 px down and back is a tap");
  assert.equal(tapOf([[0, 8]]).taps, 0, "8 px away is not");
  assert.equal(tapOf([[6, 6]]).taps, 0, "8.5 px diagonally is not");
  const back = tapOf([[0, 8], [0, 16], [0, 8], [0, 0]]);
  assert.equal(back.taps, 0, "down and back, lifting where it landed, is not: the largest distance counts");
  assert.ok(back.shownAt.length >= 2, "and it stepped");
  assert.equal(tapOf([[TAP_PX, 0]]).taps, 0, "a sideways swipe of 8 px is not, though it steps nothing");
  assert.equal(tapOf([], { lift: TAP_MS }).taps, 0, "a hold of 400 ms is not");
  assert.equal(tapOf([], { lift: TAP_MS - 1 }).taps, 1, "399 ms is");
  assert.equal(tapOf([[0, 20]], { start: 49 }).taps, 0, "a push past the last slice is not, though it stepped nothing");
  assert.equal(tapOf([[0, -5]], { start: 0 }).taps, 1, "one of under 8 px past the first slice is");
  const turned = tapOf([[0, 7], [0, -1]], { start: 49 });
  assert.deepEqual(turned.shownAt, [48], "at the last slice, 7 px past it dropped and 8 px back up steps a slice, 1 px from the landing");
  assert.equal(turned.taps, 0, "so a touch that stepped is not a tap, however near it lifts");
  assert.equal(tapOf([[0, 3]], { window: true }).taps, 1, "window mode taps the same");
  assert.equal(tapOf([[0, 9]], { window: true }).taps, 0, "and a level drag is not a tap");
}
/** A second finger makes no tap, however short, nor does a cancelled touch; a tap during cine pauses it as any landing does. */
{
  const r = rig(50, { start: 25 });
  r.down(1, 200, 400);
  r.down(2, 260, 400);
  r.up(2);
  r.up(1);
  assert.equal(r.taps, 0, "two fingers");
  r.down(3, 200, 400);
  r.up(3);
  assert.equal(r.taps, 1, "a tap after them");
  r.down(4, 200, 400);
  r.cancel(4);
  assert.equal(r.taps, 1, "a cancelled touch");
  const before = r.paused;
  r.down(5, 200, 400);
  r.up(5);
  assert.equal(r.paused, before + 1, "the landing paused cine");
  assert.equal(r.taps, 2, "and the tap still counts");
}
/** A mouse never taps. */
{
  const r = rig(50);
  r.down(1, 200, 400, "mouse");
  r.up(1, "mouse");
  assert.equal(r.taps, 0);
}
console.log("touch: ok");
