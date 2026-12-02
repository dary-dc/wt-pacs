/** The product's page: metadata → fill → exactness → paint, with step, cine and a status line. client/README.md §The viewer */
import { DownloaderClient } from "/client/transport/consumer.js";
import { built } from "/client/decode/wasm-glue.js";
import { Painter } from "/client/paint/painter.js";
import { now } from "/client/view/clock.js";
import { asPainted, Controller, FIT, memoryWindow, wantFrom } from "/client/view/controller.js";
import { View, ViewWorker } from "/client/view/view.js";
import { checkPair, deliveryOf, levelOn, pairOf } from "/client/viewer/pair.js";
import { buttonOf, labelOf, lastError, markOf, overlayText, unfoldOnTap } from "/client/viewer/screen.js";
import { RANGE_KEYS, sliceSlider } from "/client/viewer/slider.js";

const q = new URLSearchParams(location.search);
const canvas = document.getElementById("view");
const statusEl = document.getElementById("status");
const markEl = document.getElementById("mark");
const qualityEl = document.getElementById("quality");
const losslessEl = document.getElementById("lossless");
const overlayEl = document.getElementById("overlay");
const barEl = document.getElementById("bar");
const sliceEl = document.getElementById("slice");
statusEl.onclick = qualityEl.onclick = (e) => unfoldOnTap(barEl, e);
// Beside the metadata, not after it, since the downloader's start carries the decoder: client/README.md §The viewer, *Opening*.
const builds = { dav1d: built("dav1d"), openjph: built("openjph") };
for (const b of Object.values(builds)) b.catch(() => {});

const lab = await Promise.all([globalThis.viewerLab, globalThis.viewerTransport])
  .then(([levers, transport]) => ({ ...levers, pinned: Boolean(levers.transport), transport }), (e) => ({ refused: e.message }));
// Where the frames are held and painted: on the page, or in the view worker. docs/adr/frame-path.md §3, *Built*
const where = q.get("view") ?? "page";
if (!lab.refused && !["page", "worker"].includes(where)) lab.refused = `refused: view ${JSON.stringify(where)} — page or worker`;
// Who writes the OPFS cache under `worker`, a lab lever refused where it cannot hold; none by default, as main: lab/viewer/levers.js
const writer = lab.writer;
/** The viewer check's and a lab harness's: none in the product. lab/viewer/hooks.js */
const hooks = lab.hooks;
if (lab.refused) {
  statusEl.textContent = `error: ${lab.refused}`;
  hooks?.report({ error: lab.refused });
  throw new Error(lab.refused);
}
const booted = where === "worker" && lab.opts.viewWorkerFirst ? ViewWorker.boot() : undefined;
const served = await globalThis.viewerMetadata;
/** Epoch ms of the page's start, for the lab's ledger: docs/adr/frame-path.md §7, *The view worker's start, timed*. */
const boot = { metadata: now() };
const delivery = await delivered(q.get("delivery") ?? "view").catch((e) => ({ refused: e.message }));
if (delivery.refused) {
  statusEl.textContent = `error: ${delivery.refused}`;
  hooks?.report({ error: delivery.refused });
  throw new Error(delivery.refused);
}
const meta = delivery.meta;
/** Under a level series, its level pictures' decode: client/README.md §Deliveries. */
const levels = meta.resolutionPreview && { frames: meta.frameCount, level: meta.resolutionPreview.level };

/** The series `name` delivers of the one served: client/README.md §Deliveries. A level series whose frame fits the canvas falls back to the exact series. */
async function delivered(name, fellBack) {
  const at = deliveryOf(served, name);
  if (!at) return { name, meta: served, transportFile: "/wt/dev-transport.json" };
  const [m, transport] = await Promise.all([at.metadata, at.transport].map((u) => fetch(u).then((r) => {
    if (!r.ok) throw new Error(`refused: ${u} answered ${r.status}`);
    return r.json();
  })));
  checkPair(served, m);
  if (name !== "level") return { name, meta: m, transport, transportFile: at.transport, fellBack };
  const level = m.resolutionPreview?.level;
  if (!Number.isInteger(level) || level < 1) throw new Error(`refused: level series ${at.id} has resolutionPreview ${JSON.stringify(m.resolutionPreview)} — a whole level ≥ 1`);
  const dpr = self.devicePixelRatio || 1;
  const screen = { width: canvas.clientWidth * dpr, height: canvas.clientHeight * dpr };
  return levelOn(m, screen, level) ? { name, meta: m, transport, transportFile: at.transport } : delivered("exact", `the frame shrinks by under 2^${level} onto ${screen.width}×${screen.height}`);
}
const n = meta.frameCount;
// An optimal-quality series is shown at optimal quality, each frame exact on request from its exact series; fetched while
// the session dials, nothing painted before its check passes.
const pairing = (async () => {
  const p = pairOf(meta);
  if (!p) return null;
  const [exactMeta, exactTransport] = await Promise.all([p.metadata, p.transport].map((u) => fetch(u).then((r) => {
    if (!r.ok) throw new Error(`refused: ${u} answered ${r.status}`);
    return r.json();
  })));
  checkPair(meta, exactMeta);
  return { ...p, meta: exactMeta, transport: exactTransport };
})();
// A failed check holds every paint for good.
const paintAfter = pairing.then(() => (boot.pair = now()), () => new Promise(() => {}));
const fillMode = q.get("fill") !== "0";
const transport = delivery.transport ? { ...delivery.transport, client: lab.transport.client, module: lab.transport.module } : lab.transport;
// Absolute: the downloader's worker would resolve a relative URL against its own script.
const transportFile = new URL(delivery.transportFile, location).href;

hooks?.arm(() => ({ received: progress.have, errors }));
let progress = { have: 0, total: n, seen: { exact: 0, inexact: 0, unchecked: 0, routes: {} }, fillMs: null };
let shown = null;
const errors = [];
let issuedAt = 0;
let rendererName = "starting";
let userVoi = null;
let pose = FIT;
let invert = false;
let view = null;
const follow = sliceSlider(sliceEl, n, { show, pause: () => view.playing && toggleCine() });

function fail(why) {
  errors.push(why);
  status();
}

/** What the controller tells the page, from here or from the view worker: never a frame. */
const on = {
  renderer: ({ renderer, error }) => ((rendererName = renderer ?? error), status()),
  progress: (p) => ((progress = p), status()),
  shown: (s) => {
    shown = s;
    const mark = markOf(s);
    markEl.className = mark.className;
    markEl.textContent = mark.text;
    showQuality(s);
    follow(view?.current ?? s.i);
    status();
  },
  withheld: ({ i }) => {
    shown = null;
    markEl.className = markEl.textContent = "";
    showQuality({ quality: null });
    follow(view?.current ?? i);
    status();
  },
  failed: ({ scope, i, reason }) => fail(scope === "frame" ? `frame ${i}: ${reason}` : `${scope}: ${reason}`),
};
const emit = (type, event) => on[type](event);
const size = () => ({ width: canvas.clientWidth, height: canvas.clientHeight, dpr: self.devicePixelRatio || 1 });

let controller = null;
let worker = null;
if (where === "page") {
  const painter = new Painter(canvas, { onLost: (why) => fail(`painter: ${why}`), lab: { settle: lab.settle } });
  painter.renderer.then((r) => ((boot.gl = now()), emit("renderer", { renderer: r })), (e) => emit("renderer", { error: e.message }));
  controller = new Controller({ meta, fillMode, emit, size: size(), paintAfter, paint: (f, d, o) => painter.paint(f && asPainted(f.info), d, o) });
} else {
  boot.viewWorker = now();
  worker = new ViewWorker(canvas, { meta, fillMode, size: size(), emit, paintAfterPair: true,
    lab: { watch: hooks?.watch, settle: lab.settle, check: hooks?.check, booted, glAfterDial: Boolean(lab.opts.glAfterDial) } });
  paintAfter.then(() => worker.paired());
}

/** The quality label says what is painted, as the controller judged it; the overlay, `?overlay=1`, how it got here. */
function showQuality({ quality, about }) {
  qualityEl.hidden = !quality;
  const label = labelOf(quality);
  qualityEl.className = label.className;
  qualityEl.textContent = label.text;
  losslessEl.textContent = buttonOf(quality);
  if (!overlayEl.hidden) overlayEl.textContent = about ? overlayText(about, quality, meta.lossy) : "";
}
overlayEl.hidden = q.get("overlay") !== "1";

function status() {
  const soft = /swiftshader|llvmpipe|software|basic render/i.test(rendererName) ? " (software)" : "";
  const routes = Object.entries(progress.seen.routes).map(([p, k]) => `${p} ${k}`).join(", ") || "none yet";
  statusEl.textContent = [
    `frame ${(view?.current ?? 0) + 1} of ${n}`,
    `client ${transport.client}`,
    `delivery ${delivery.name}${delivery.fellBack ? ` (resolution preview not used: ${delivery.fellBack})` : ""}`,
    `view ${where}`,
    `received ${progress.have}, exact ${progress.seen.exact}, not exact ${progress.seen.inexact}, no digest ${progress.seen.unchecked}`,
    `routes: ${routes}`,
    `codec ${meta.codec ?? "htj2k"}`,
    `renderer ${rendererName}${soft}`,
    ...(shown?.firstShownMs != null ? [`first picture ${Math.round(shown.firstShownMs)} ms`] : []),
    progress.fillMs !== null ? `fill ${Math.round(progress.fillMs)} ms` : fillMode ? "filling" : "on demand",
    ...[lastError(errors, shown)].filter(Boolean).map((e) => `error: ${e}`),
  ].join(" · ");
}

const options = lab.opts;
const decoder = options.decoder ?? (meta.codec === "av1"
  ? { codec: "av1", optimal: meta.lossy !== undefined, refuseWebCodecs: options.refuseWebCodecs, ...(await builds.dav1d) }
  : { ...(await builds.openjph), levels });
// By entry: a level series' level pictures have none, its wholes their frame's.
const digests = meta.digests?.algorithm !== "xxh3-64" ? undefined : levels ? [...Array(n).fill(null), ...meta.digests.frames] : meta.digests.frames;
const groups = meta.lossy?.g > 1 ? { groupLength: meta.lossy.g, frameCount: n } : {};
// A lab harness slows the CPU from here: lab/viewer/levers.js.
await lab.started?.();
issuedAt = now();
boot.connect = issuedAt;
const connectOpts = {
  transport: transport.module,
  ...(fillMode && controller && { fill: controller.want() }),
  // The file follows a restarted server; a pair the lab named stays pinned.
  transportFile: lab.pinned ? undefined : transportFile,
  digests,
  ...groups,
  ...(levels && { levels }),
  ...options,
  decoder,
};
try {
  // What the page dials with, under the lab's `pageDials`: the view worker's first want, unless a cache or a half-held store shapes it.
  const firstWant = options.pageDials && !writer && !options.holdEveryOther ? wantFrom(0, n, fillMode, Boolean(options.waitAhead), memoryWindow(meta), meta.lossy?.g) : undefined;
  if (worker) await worker.connect(transport.wt_url, transport.cert_sha256, { ...connectOpts, writer, firstWant }, issuedAt);
  else {
    controller.issuedAt = issuedAt;
    const client = await DownloaderClient.connect(transport.wt_url, transport.cert_sha256, {
      ...connectOpts,
      onFrame: (f) => controller.take(f),
      onError: ({ frameIndex, reason, lost }) => controller.refused(frameIndex, reason, lost),
    });
    controller.link(client, connectOpts.fill ?? []);
  }
} catch (e) {
  fail(`connect: ${e.message}`);
  hooks?.failed(String(e.message));
  throw e;
}

const pair = await pairing.catch((e) => {
  fail(e.message);
  hooks?.report({ error: e.message });
  (worker ?? controller.client).close();
  throw e;
});
view = new View(n, controller ?? worker);
sliceEl.hidden = false;
if (pair) connectExact();

/** The exact series on its own downloader: no fill, one decoder, a frame asked only when the reader asks it. */
async function connectExact() {
  const opts = {
    transport: transport.module,
    transportFile: new URL(`/wt/${pair.id}/dev-transport.json`, location).href,
    digests: pair.meta.digests.frames,
    decoders: 1,
    decoder: await builds.openjph,
  };
  try {
    if (worker) await worker.connectExact(pair.transport.wt_url, pair.transport.cert_sha256, opts);
    else controller.exactClient = await DownloaderClient.connect(pair.transport.wt_url, pair.transport.cert_sha256, opts);
    losslessEl.hidden = false;
  } catch (e) {
    fail(`lossless: ${e.message}`);
  }
}
losslessEl.onclick = () => (/lossless|asking/.test(qualityEl.className) ? view.optimal() : view.exact());
function show(i) {
  const step = view.show(i);
  follow(view.current);
  status();
  return step;
}
if (!fillMode) show(0);

const cineEl = document.getElementById("cine");
const cineFps = 1000 / (meta.frameTimeMs ?? (meta.cineRate ? 1000 / meta.cineRate : 100));
function toggleCine() {
  if (view.playing) view.pause();
  else view.play(cineFps);
  cineEl.textContent = view.playing ? "❚❚ cine" : "▶ cine";
}
cineEl.onclick = toggleCine;

const display = () => view.setDisplay({ window: userVoi, invert, pose });
function reset() {
  pose = FIT;
  invert = false;
  userVoi = null;
  display();
}
const zoom = (by) => ((pose = { ...pose, zoom: pose.zoom * by }), display());
const KEYS = {
  ArrowRight: () => show(view.current + 1), ArrowDown: () => show(view.current + 1), PageDown: () => show(view.current + 1),
  ArrowLeft: () => show(view.current - 1), ArrowUp: () => show(view.current - 1), PageUp: () => show(view.current - 1),
  Home: () => show(0), End: () => show(n - 1), " ": toggleCine, "+": () => zoom(1.25), "=": () => zoom(1.25), "-": () => zoom(0.8),
  r: () => ((pose = { ...pose, rotate: (pose.rotate + 90) % 360 }), display()),
  h: () => ((pose = { ...pose, flipH: !pose.flipH }), display()),
  v: () => ((pose = { ...pose, flipV: !pose.flipV }), display()),
  i: () => ((invert = !invert), display()),
  l: () => losslessEl.hidden || losslessEl.click(),
  0: reset, Escape: reset,
};
addEventListener("keydown", (e) => {
  const k = KEYS[e.key];
  if (!k || e.target === cineEl || e.target === losslessEl || (e.target === sliceEl && RANGE_KEYS.has(e.key))) return;
  e.preventDefault();
  k();
});
canvas.addEventListener("wheel", (e) => {
  e.preventDefault();
  if (e.ctrlKey) zoom(e.deltaY < 0 ? 1.1 : 1 / 1.1);
  else show(view.current + Math.sign(e.deltaY));
}, { passive: false });

/** A primary drag moves window and level, a secondary or shift drag pans: pointer events, so a touch drags too. */
let drag = null;
canvas.addEventListener("pointerdown", (e) => {
  if (shown?.i !== view.current) return;
  canvas.setPointerCapture(e.pointerId);
  drag = { x: e.clientX, y: e.clientY, pan: e.button !== 0 || e.shiftKey, voi: shown.window, pose };
});
canvas.addEventListener("pointermove", (e) => {
  if (!drag) return;
  const dx = e.clientX - drag.x;
  const dy = e.clientY - drag.y;
  if (drag.pan) pose = { ...drag.pose, panX: drag.pose.panX + dx, panY: drag.pose.panY + dy };
  else {
    const k = Math.max(drag.voi.width, 1) / 256;
    userVoi = { ...drag.voi, width: Math.max(1, drag.voi.width + dx * k), center: drag.voi.center + dy * k };
  }
  display();
});
canvas.addEventListener("pointerup", () => (drag = null));
canvas.addEventListener("pointercancel", () => (drag = null));
canvas.addEventListener("contextmenu", (e) => e.preventDefault());
addEventListener("resize", () => view.resize(size()));

await hooks?.run({ n, fillMode, view, worker, controller, progress: () => progress, errors, shown: () => shown, show, toggleCine, cineFps,
  rendererName: () => rendererName, boot, issuedAt });
