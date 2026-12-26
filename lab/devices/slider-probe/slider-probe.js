// The slice slider's box and value, the bottom inset and the bar's box, posted to serve.py at each change:
// docs/app/evidence/features-by-route/probe.md §Protocol 6.
const q = new URLSearchParams(location.search);
const slider = document.getElementById("slice");
const bar = document.getElementById("bar");
const inset = document.createElement("div");
inset.style.cssText = "position: fixed; left: 0; bottom: 0; width: 1px; height: env(safe-area-inset-bottom, 0px); visibility: hidden; pointer-events: none";
document.body.append(inset);

let down = null;
addEventListener("pointerdown", (e) => (down = { x: e.clientX, y: e.clientY }), true);
const box = (el) => {
  const r = el.getBoundingClientRect();
  return { x: r.x, y: r.y, w: r.width, h: r.height };
};
const state = () => ({
  token: q.get("token"), ua: navigator.userAgent, dpr: devicePixelRatio, iw: innerWidth, ih: innerHeight,
  slider: slider.hidden ? null : box(slider), value: Number(slider.value), max: Number(slider.max),
  writingMode: getComputedStyle(slider).writingMode, inset: inset.getBoundingClientRect().height,
  bar: bar.checkVisibility() ? box(bar) : null, down,
});

let last = "";
setInterval(() => {
  const s = JSON.stringify(state());
  if (s === last) return;
  last = s;
  fetch(`${q.get("report")}/row`, { method: "POST", body: s }).catch(() => {});
}, 250);
