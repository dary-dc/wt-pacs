import assert from "node:assert/strict";
import { touchOn } from "./touch.js";
function rig(n, { touchPoints = 5, start = 0, painted = true } = {}) {
  const on = {};
  const el = { addEventListener: (t, f) => (on[t] = f), setPointerCapture: () => {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 400, height: 800 }) };
  const button = { hidden: false, textContent: "" };
  const frames = [];
  const r = { current: start, shownAt: [], paused: 0, levels: [], pose: { zoom: 1, panX: 0, panY: 0 }, frames, button };
  touchOn(el, button, {
    slices: n,
    current: () => r.current,
    show: (i) => (r.shownAt.push(i), (r.current = i)),
    pause: () => (r.paused += 1),
    level: { from: (x, y) => (painted ? { x, y } : null), to: (d, x, y) => r.levels.push([x - d.x, y - d.y]) },
    pose: () => r.pose,
    setPose: (p) => (r.pose = p),
    frame: (f) => frames.push(f),
    touchPoints,
  });
  const ev = (pointerId, x, y, pointerType = "touch") => ({ pointerId, clientX: x, clientY: y, pointerType, button: 0 });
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
const res = {};
// P1 fast zigzag: every show one step from the slice before
{ const r = rig(280, { start: 140 }); let prev = 140, ok = true;
  const sh = r.shownAt; r.down(1, 200, 400);
  for (let k = 0; k < 200; k++) { r.move(1, 200, 400 + (k % 2 ? -300 : 300) * Math.random()); if (k % 3 == 0) r.refresh(); }
  r.up(1); r.settle();
  for (const i of sh) { if (Math.abs(i - prev) !== 1) ok = false; prev = i; }
  res.zigzag_no_leap = ok; }
// P2 another input moves the slice while the picture trails a lifted flick
{ const r = rig(280, { start: 0 }); r.down(1, 200, 0); r.move(1, 200, 800); r.up(1); r.refresh(); r.refresh();
  r.current = 200; /* the slider or End */ r.settle(); res.after_external_jump_to_200 = r.current; }
// P3 pinch then one finger moves: nothing; all up then one finger scrolls again
{ const r = rig(50, { start: 10 }); r.down(1, 100, 400); r.down(2, 300, 400); r.move(2, 350, 400); r.up(2); r.move(1, 100, 600); r.settle();
  res.pinch_left_finger_moves = r.current; r.up(1); r.down(3, 100, 400); r.move(3, 100, 480); r.settle(); res.after_all_up_scroll = r.current; }
// P4 second finger lands mid-trail: stops where it stands, pose continuous
{ const r = rig(280, { start: 0 }); r.down(1, 200, 0); r.move(1, 200, 400); r.refresh(); r.refresh(); r.refresh(); r.down(2, 200, 600); r.settle();
  res.second_finger_stops_at = r.current; const z = r.pose.zoom; r.move(2, 200, 601); res.pose_jump = Math.abs(r.pose.zoom - z) > 0.05; }
// P5 cancel of one pinch finger
{ const r = rig(50, { start: 10 }); r.down(1, 100, 400); r.down(2, 300, 400); r.cancel(2); r.move(1, 100, 600); r.settle(); res.pinch_cancel_left = r.current; }
// P6 a pen (mouse path) ignored by touch
{ const r = rig(50, { start: 10 }); r.down(1, 100, 400, "pen"); r.move(1, 100, 600, "pen"); r.settle(); res.pen = r.current; }
// P7 one slice series
{ const r = rig(1, { start: 0 }); r.down(1, 100, 400); r.move(1, 100, 600); r.move(1, 100, 0); r.settle(); res.one_slice = [r.current, r.shownAt.length]; }
// P8 lifted outside: pointerup off the canvas (captured) keeps trailing; a new finger continues from the hand's target
{ const r = rig(280, { start: 0 }); r.down(1, 200, 0); r.move(1, 200, 400); r.up(1); r.refresh(); r.down(2, 200, 0); r.move(2, 200, 80); r.settle(); res.strokes_add = r.current; }
console.log(JSON.stringify(res));
