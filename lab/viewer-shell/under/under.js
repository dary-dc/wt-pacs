/** The viewer's slice controls over a picture the app paints beneath the page: no frame enters it. docs/native/evidence/paint-under-page.md */
import { sliceSlider } from "/client/viewer/slider.js";
import { touchOn } from "/client/viewer/touch.js";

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
const { count } = await handler.postMessage({ state: true });
let current = 0;
const sent = { show: 0 };
const replies = [];
const pending = new Set();

function show(i) {
  current = Math.max(0, Math.min(count - 1, i));
  follow(current);
  sent.show++;
  const asked = current;
  const reply = handler.postMessage({ show: asked }).then((r) => {
    replies.push({ asked, ...r });
    if (r.painted) numberEl.textContent = `${r.frame + 1} / ${count}`;
  });
  pending.add(reply);
  reply.finally(() => pending.delete(reply));
}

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

/** The app's state once it holds every frame, its fill has failed, or the deadline has passed. */
async function filled(deadline = performance.now() + 300_000) {
  for (;;) {
    const s = await handler.postMessage({ state: true });
    if (s.held === s.count || (s.ended && s.ended !== "filled") || performance.now() > deadline) return s;
    await new Promise((r) => setTimeout(r, 500));
  }
}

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
