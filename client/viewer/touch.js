/** Touch on the picture: one finger scrolls the slices (or moves window and level), two pinch to zoom and pan. client/README.md §The viewer, *Touch* */

/** CSS px of a finger's travel a slice, every series alike: docs/client/evidence/finger-scroll.md §2. */
export const SLICE_PX = 8;
/** A tap strays under this many CSS px from where it landed and lifts within `TAP_MS` ms: docs/design/phone-screen.md §3. */
export const TAP_PX = 8;
export const TAP_MS = 400;

/** The whole slices a vertical move `dy` (CSS px, down positive) adds to `carry`, and the rest to carry on. */
export function slicesBy(carry, dy) {
  const total = carry + dy;
  const slices = Math.trunc(total / SLICE_PX);
  return { slices, carry: total - slices * SLICE_PX };
}

const spread = ([a, b]) => Math.max(1, Math.hypot(b[0] - a[0], b[1] - a[1]));
const mid = ([a, b]) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];

/** `pose` zoomed by the fingers' spread and panned so the point under their midpoint stays under it; points from the canvas centre, CSS px. */
export function pinched(pose, from, to) {
  const f = spread(to) / spread(from);
  const [m0, m1] = [mid(from), mid(to)];
  return { ...pose, zoom: pose.zoom * f, panX: m1[0] + f * (pose.panX - m0[0]), panY: m1[1] + f * (pose.panY - m0[1]) };
}

/**
 * Listens on `el` for touch pointers alone and names one finger's role on `button`.
 * `level.from(x, y)` starts a window-and-level drag (null when no frame is shown), `level.to(drag, x, y)` moves it; `tapped()` is called at a tap's lift.
 */
export function touchOn(el, button, { slices, current, show, pause, level, pose, setPose, tapped = () => {}, frame = requestAnimationFrame, touchPoints = navigator.maxTouchPoints }) {
  const at = new Map();
  /** null, or what the fingers down are doing: `scroll`, `level`, `pinch`, or `spent` (a pinch's leftover finger). */
  let gesture = null;
  /** The slice the hand has reached and the screen is stepping to, one a refresh; null once there or stopped. */
  let target = null;
  /** The slice the trail last showed or started from; the slice anywhere else means another input moved it, and that input wins. */
  let last = null;
  /** The one finger down while it may still be a tap: where and when it landed. */
  let tap = null;
  let windowMode = false;
  let stepping = false;

  button.hidden = !(touchPoints > 0);
  const name = () => (button.ariaLabel = button.title = windowMode ? "finger: window" : "finger: slices");
  name();
  button.onclick = () => ((windowMode = !windowMode), name());

  const fromCentre = (id) => {
    const r = el.getBoundingClientRect();
    const [x, y] = at.get(id);
    return [x - r.left - r.width / 2, y - r.top - r.height / 2];
  };
  function step() {
    stepping = false;
    if (target === null || current() !== last) return void (target = null);
    if (target !== current()) show(current() + Math.sign(target - current()));
    last = current();
    if (target === current()) target = null;
    else (stepping = true), frame(step);
  }

  el.addEventListener("pointerdown", (e) => {
    if (e.pointerType !== "touch") return;
    el.setPointerCapture(e.pointerId);
    at.set(e.pointerId, [e.clientX, e.clientY]);
    tap = at.size === 1 ? { id: e.pointerId, x: e.clientX, y: e.clientY, t: e.timeStamp } : null;
    if (at.size === 1 && windowMode) gesture = { kind: "level", id: e.pointerId, drag: level.from(e.clientX, e.clientY) };
    else if (at.size === 1) {
      pause();
      gesture = { kind: "scroll", id: e.pointerId, y: e.clientY, carry: 0 };
    } else if (at.size === 2) {
      target = null;
      const ids = [...at.keys()];
      gesture = { kind: "pinch", ids, from: ids.map(fromCentre), pose: pose() };
    }
  });
  el.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "touch" || !at.has(e.pointerId)) return;
    at.set(e.pointerId, [e.clientX, e.clientY]);
    if (tap && Math.hypot(e.clientX - tap.x, e.clientY - tap.y) >= TAP_PX) tap = null;
    if (gesture?.kind === "pinch" && gesture.ids.includes(e.pointerId)) setPose(pinched(gesture.pose, gesture.from, gesture.ids.map(fromCentre)));
    if (gesture?.id !== e.pointerId) return;
    if (gesture.kind === "level") return gesture.drag && level.to(gesture.drag, e.clientX, e.clientY);
    const { slices: by, carry } = slicesBy(gesture.carry, e.clientY - gesture.y);
    if (by) tap = null;
    if (target === null) last = current();
    target = Math.min(slices - 1, Math.max(0, (target ?? current()) + by));
    // At an end a push past it is dropped, so a move back turns at once.
    const past = (target === slices - 1 && carry > 0) || (target === 0 && carry < 0);
    Object.assign(gesture, { y: e.clientY, carry: past ? 0 : carry });
    if (!stepping) (stepping = true), frame(step);
  });
  const lift = (e) => {
    if (!at.delete(e.pointerId)) return;
    if (e.type === "pointercancel") (target = null), (tap = null);
    if (tap?.id === e.pointerId && e.timeStamp - tap.t < TAP_MS) tapped();
    tap = null;
    if (at.size === 0) gesture = null;
    else if (gesture?.kind === "pinch" && gesture.ids.includes(e.pointerId)) gesture = { kind: "spent" };
  };
  el.addEventListener("pointerup", lift);
  el.addEventListener("pointercancel", lift);
}
