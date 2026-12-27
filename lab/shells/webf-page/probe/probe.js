// The trial's cases of docs/app/evidence/webf-runs-the-page.md §5, each logged as one `CASE <name> <JSON>` line.
const q = new URLSearchParams(location.search);
const say = (name, value) => console.log(`CASE ${name} ${JSON.stringify(value)}`);
const attempt = (f) => {
  try {
    return f();
  } catch (e) {
    return `throws ${e?.name}: ${e?.message}`;
  }
};

say("location", location.href);
say("URL.canParse", attempt(() => typeof URL.canParse));
say("Element.prototype.replaceChildren", attempt(() => "replaceChildren" in Element.prototype));
say("HTMLTableRowElement.prototype.insertCell", attempt(() => "insertCell" in HTMLTableRowElement.prototype));
for (const name of ["Worker", "WebAssembly", "OffscreenCanvas", "WebTransport", "VideoDecoder", "crypto", "PointerEvent", "TouchEvent"]) {
  say(`typeof ${name}`, attempt(() => typeof globalThis[name]));
}
say("crypto.randomUUID", attempt(() => typeof crypto.randomUUID));
say("webgl2", attempt(() => String(document.createElement("canvas").getContext("webgl2"))));
say("2d", attempt(() => String(document.createElement("canvas").getContext("2d"))));

const slider = document.getElementById("slider");
const layout = () => {
  say("slider", attempt(() => ({ type: slider.type, value: slider.value, rect: rectOf(slider) })));
  say("env(safe-area-inset-top)", attempt(() => ({ paddingTop: getComputedStyle(notch).paddingTop, rect: rectOf(notch) })));
  say("flutter-box", attempt(() => ({ tag: box.tagName, rect: rectOf(box), holder: rectOf(document.getElementById("holder")) })));
  say("pad", attempt(() => rectOf(pad)));
  say("area", attempt(() => ({ tag: area.tagName, rect: rectOf(area) })));
};
slider.addEventListener("input", () => say("slider input", slider.value));
slider.addEventListener("change", () => say("slider change", slider.value));

const notch = document.getElementById("notch");
const box = document.getElementById("box");
setTimeout(layout, 3000);

const pad = document.getElementById("pad");
const area = document.getElementById("area");
for (const type of ["touchstart", "touchmove", "touchend", "pointerdown", "pointermove", "pointerup", "mousedown", "mousemove", "click"]) {
  pad.addEventListener(type, () => hit(type));
  document.addEventListener(type, () => hit(`document ${type}`));
  area.addEventListener(type, () => hit(`area ${type}`));
}

for (const [name, binaryType] of [["websocket arraybuffer", "arraybuffer"], ["websocket default", null]]) {
  attempt(() => {
    const ws = new WebSocket(`ws://${q.get("host")}:${q.get("ws")}/`);
    if (binaryType) ws.binaryType = binaryType;
    ws.onmessage = (e) => say(name, attempt(() => describe(e.data)));
    ws.onerror = () => say(name, "error");
  });
}

const modules = [
  "/client/decode/wasm-glue.js", "/client/view/clock.js", "/client/view/controller.js", "/client/view/presets.js",
  "/client/view/view.js", "/client/viewer/fullscreen.js", "/client/viewer/dial-link.js", "/client/viewer/pair.js",
  "/client/viewer/screen.js", "/client/viewer/slider.js", "/client/viewer/touch.js", "/client/viewer/telemetry.js",
  "/client/view/store.js", "/client/viewer/strip.js", "/client/transport/consumer.js",
];
(async () => {
  for (const m of modules) {
    await import(m).then((ns) => say(`import ${m}`, `loads: ${Object.keys(ns).length} exports`), (e) => say(`import ${m}`, `${e?.name}: ${e?.message}`));
  }
})();

setTimeout(() => say("pad events", seen), 13000);

function rectOf(el) {
  const r = el.getBoundingClientRect();
  return [r.left, r.top, r.width, r.height].map(Math.round);
}

function describe(data) {
  const kind = Object.prototype.toString.call(data);
  if (data instanceof ArrayBuffer) return { kind, bytes: [...new Uint8Array(data)] };
  return { kind, size: data?.size ?? data?.length };
}
