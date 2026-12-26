/**
 * The viewer's slice controls over a picture the app paints beneath the page: no frame enters it. `timed`: the phone's
 * own fingers step it, the controls hidden and never written, so the picture is all a step presents; with `arm=page` the
 * page paints the app's samples itself.
 * docs/native/evidence/paint-under-page.md
 */
import { sliceSlider } from "/client/viewer/slider.js";
import { touchOn } from "/client/viewer/touch.js";
import { Painter } from "/client/paint/painter.js";

/** Android's listener (`addWebMessageListener`) has no reply but its proxy's: the app answers in the order asked. */
function replying(listener) {
  const waiting = [];
  listener.onmessage = (e) => waiting.shift()(JSON.parse(e.data));
  return { postMessage: (m) => new Promise((resolve) => { waiting.push(resolve); listener.postMessage(JSON.stringify(m)); }) };
}

const handler = window.webkit?.messageHandlers.under ?? replying(window.under);
const view = document.getElementById("view");
const numberEl = document.getElementById("number");
const sliceEl = document.getElementById("slice");
const query = new URLSearchParams(location.search);
const { count } = await handler.postMessage({ state: true });
let current = 0;
const sent = { show: 0 };
const replies = [];
const pending = new Set();
/** A timed visit's shows: the frame asked, `performance.now()` when asked and answered, painted, the finger's moves before it. */
const timeline = [];
let moved = 0;

/** The app's state once it holds every frame, its fill has failed, or the deadline has passed. */
async function filled(deadline = performance.now() + 300_000) {
  for (;;) {
    const s = await handler.postMessage({ state: true });
    if (s.held === s.count || (s.ended && s.ended !== "filled") || performance.now() > deadline) return s;
    await new Promise((r) => setTimeout(r, 500));
  }
}

const loaded = query.has("timed") ? await filled() : null;
const ownPaint = query.get("arm") === "page" ? await pagePainter().catch((e) => ({ error: `${e.message ?? e}` })) : null;
if (ownPaint?.error) await handler.postMessage({ mark: "ready", page: { error: ownPaint.error } });

/** The app's decoded samples painted by the product's painter in this page, the app's picture taken away. */
async function pagePainter() {
  const metadata = await (await fetch("/series/metadata")).json();
  const shared = crossOriginIsolated;
  const frames = [];
  for (let i = 0; i < count; i++) {
    const answer = await fetch(`/frames/${i}`);
    if (!answer.ok) throw new Error(`frame ${i}: ${answer.status}`);
    let pixels = await answer.arrayBuffer();
    if (shared) {
      const into = new SharedArrayBuffer(pixels.byteLength);
      new Uint8Array(into).set(new Uint8Array(pixels));
      pixels = into;
    }
    frames.push({ pixels, width: metadata.width, height: metadata.height, bits: metadata.bitsStored, components: metadata.channels ?? 1,
      signed: metadata.signed ?? false });
  }
  const canvas = document.getElementById("picture");
  canvas.hidden = false;
  const painter = new Painter(canvas);
  const renderer = await painter.renderer;
  await handler.postMessage({ under: false });
  const display = displayOf(metadata, frames[0]);
  return { paint: (i) => painter.paint(frames[i], display), renderer, shared };
}

/** As the app's painter opens a series (lab/app-painter `display`): the metadata's first window, else the frame's range. */
function displayOf(m, f) {
  const w = m.window ?? {};
  let [center, width] = [w.center?.[0], w.width?.[0]];
  if (center === undefined || width === undefined) {
    const View = f.bits > 8 ? (f.signed ? Int16Array : Uint16Array) : f.signed ? Int8Array : Uint8Array;
    let [lo, hi] = [Infinity, -Infinity];
    for (const v of new View(f.pixels)) (lo = Math.min(lo, v)), (hi = Math.max(hi, v));
    [center, width] = [(lo + hi) / 2, Math.abs(hi - lo) + 1];
  }
  return { photometric: m.photometric ?? (f.components === 3 ? "RGB" : "MONOCHROME2"), invert: false,
    rescale: { slope: m.rescale?.slope ?? 1, intercept: m.rescale?.intercept ?? 0 },
    voi: { center, width: Math.max(1, width), function: w.function ?? "LINEAR" },
    view: { fit: true, zoom: 1, panX: 0, panY: 0, rotate: 0, flipH: false, flipV: false } };
}

const paintOf = (asked) => ownPaint
  ? ownPaint.paint(asked).then(() => ({ frame: asked, painted: true }), (e) => ({ frame: asked, painted: false, reason: e.message }))
  : handler.postMessage({ show: asked });

function show(i) {
  current = Math.max(0, Math.min(count - 1, i));
  if (!loaded) follow(current);
  sent.show++;
  const asked = current;
  const at = performance.now();
  const reply = paintOf(asked).then((r) => {
    if (loaded) timeline.push([asked, at, performance.now(), r.painted, moved]);
    replies.push({ asked, ...r });
    if (r.painted && !loaded) numberEl.textContent = `${r.frame + 1} / ${count}`;
  });
  pending.add(reply);
  reply.finally(() => pending.delete(reply));
}

view.addEventListener("pointermove", () => moved++);
const follow = sliceSlider(sliceEl, count, { show, pause: () => {} });
// A driven pointer has no capture to take; a finger's does.
const target = {
  addEventListener: (type, f) => view.addEventListener(type, f),
  setPointerCapture: (id) => { try { view.setPointerCapture(id); } catch {} },
  getBoundingClientRect: () => view.getBoundingClientRect(),
};
touchOn(target, document.getElementById("finger"), {
  slices: count, current: () => current, show, pause: () => {},
  level: { from: () => null, to: () => {} }, pose: () => ({ zoom: 1, panX: 0, panY: 0 }), setPose: () => {},
});
show(0);

async function settled() {
  while (pending.size) await Promise.all([...pending]);
  await new Promise((r) => setTimeout(r, 300));
}

const pointer = (type, y) => view.dispatchEvent(new PointerEvent(type, {
  pointerId: 7, pointerType: "touch", isPrimary: true, bubbles: true, clientX: innerWidth / 2, clientY: y,
}));

/** One finger down the picture by `moves` × `px` CSS px, a move a refresh: `touch.js` steps a slice each 8 px. */
async function scroll(moves, px) {
  const y0 = innerHeight / 3;
  pointer("pointerdown", y0);
  for (let k = 1; k <= moves; k++) {
    await new Promise(requestAnimationFrame);
    pointer("pointermove", y0 + k * px);
  }
  pointer("pointerup", y0 + moves * px);
  for (let still = 0, at = current; still < 30; still = current === at ? still + 1 : 0, at = current) await new Promise(requestAnimationFrame);
  await settled();
}

function jump(i) {
  sliceEl.value = String(i);
  sliceEl.dispatchEvent(new Event("input"));
  return settled();
}

/** One gesture's messages: those the page sent and the frames the app painted for them. */
async function gesture(name, act) {
  const [shows, from] = [sent.show, replies.length];
  await act();
  const r = replies.slice(from);
  return { name, messages: sent.show - shows, painted: r.filter((x) => x.painted).length, notPainted: r.filter((x) => !x.painted),
    differing: r.reduce((n, x) => n + (x.differing ?? 0), 0), last: current, lastReply: r.at(-1) ?? null };
}

const rect = (el) => {
  const b = el.getBoundingClientRect();
  return { left: b.left, top: b.top, width: b.width, height: b.height };
};
const controls = () => ({ slice: rect(sliceEl), finger: rect(document.getElementById("finger")), number: rect(numberEl), dpr: devicePixelRatio,
  innerWidth, innerHeight });

async function mark(name, record) {
  await settled();
  return handler.postMessage({ mark: name, page: { ...record, controls: controls(), shown: current, asked: sent.show, unpainted: replies.filter((x) => !x.painted).length } });
}

if (new URLSearchParams(location.search).has("drive")) {
  const loaded = await filled();
  const steps = [];
  steps.push(await gesture("scroll", () => scroll(12, 16)));
  steps.push(await gesture("jump", () => jump(Math.floor((count * 2) / 3))));
  await mark("before", { loaded, steps });
  /** Called by the app once it is back and has painted again. */
  globalThis.underReturn = async () => {
    const back = [await gesture("jump", () => jump(1))];
    return mark("return", { steps: back });
  };
}

if (loaded) {
  document.body.classList.add("timed");
  await settled();
  await mark("ready", { loaded, renderer: ownPaint?.renderer ?? null, shared: ownPaint?.shared ?? null });
  /** The phone's finger lifted: the visit's shows, for the app to write beside its touches. */
  view.addEventListener("pointerup", async () => {
    await new Promise((r) => setTimeout(r, 500));
    await mark("timed", { timeline, timeOrigin: performance.timeOrigin });
  });
}
