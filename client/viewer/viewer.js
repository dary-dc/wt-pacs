/** The product's page: metadata → fill → exactness → paint, with step, cine and a status line. client/README.md §The viewer */
import { built } from "/client/decode/wasm-glue.js";
import { now } from "/client/view/clock.js";
import { decodedBytes, FIT, memoryWindow, openingWant } from "/client/view/controller.js";
import { presetOf } from "/client/view/presets.js";
import { View } from "/client/view/view.js";
import { fullScreenOn } from "/client/viewer/fullscreen.js";
import { cacheOf, checkDial, dialOf } from "/client/viewer/dial-link.js";
import { checkPair, deliveryOf, levelOn, pairOf, withExact } from "/client/viewer/pair.js";
import { cacheText, labelOf, losslessAskable, lastError, markOf, numberOf, overlayText, panelOn, refusalMark, telemetryText, noticeOn, unfoldOnTap, withExtras, withheldMark } from "/client/viewer/screen.js";
import { RANGE_KEYS, sliceSlider } from "/client/viewer/slider.js";
import { touchOn } from "/client/viewer/touch.js";
import { breaksOf, byAddress, choice, choose, deviceOf, download, fromOf, linkTypeOf, reportOf, send, shownAt, softwareRenderer, stepsOf, tabBytes } from "/client/viewer/telemetry.js";

// The page: its elements and the link's switches; nothing fetched.
const q = new URLSearchParams(location.search);
const canvas = document.getElementById("view");
const statusEl = document.getElementById("status");
const numberEl = document.getElementById("number");
const markEl = document.getElementById("mark");
const qualityEl = document.getElementById("quality");
const losslessEl = document.getElementById("lossless");
const overlayEl = document.getElementById("overlay");
const barEl = document.getElementById("bar");
const sliceEl = document.getElementById("slice");
const telemetryEl = document.getElementById("telemetry");
const askEl = document.getElementById("ask");
const sendingEl = document.getElementById("sending");
const sendEl = sendingEl.querySelector("input");
statusEl.onclick = qualityEl.onclick = (e) => unfoldOnTap(barEl, e);
overlayEl.hidden = q.get("overlay") !== "1";
// The strip's line takes its room from the picture before the view is sized.
document.body.classList.toggle("strip", q.get("strip") === "1");
/** Chosen once, before the view is sized: a touch screen's controls come on a tap, a desktop keeps its bar. docs/design/phone-screen.md §4 A */
const tapMode = matchMedia("(pointer: coarse)").matches;
document.body.classList.toggle("tap", tapMode);
// Seen whenever the strip is, not only with the panel: over the strip, out of the bar.
const countsEl = document.getElementById("counts");
if (tapMode) document.body.append(countsEl);
// Its room is taken from the picture's top by watchRoom, before the view is sized.
const noticeEl = noticeOn(document);
// Only a host of several series opens one by `?series=`, and its `/` is their list.
document.getElementById("list").hidden = !q.has("series");
document.getElementById("list").href = withExtras("/", q);

// Started before the first await, beside the metadata, since the downloader's start carries the decoder: client/README.md §The viewer, *Opening*.
const builds = { dav1d: built("dav1d"), openjph: built("openjph") };
for (const b of Object.values(builds)) b.catch(() => {});

// The opening, in the order its data arrives. head.js's refusals (the series' name, a lab parameter, the client) come first, then the page's own.
const [levers, headTransport] = await Promise.all([globalThis.viewerLab, globalThis.viewerTransport]).catch((e) => refuse(e.message));
/** The viewer check's and a lab harness's: none in the product. lab/viewer/hooks.js */
const hooks = levers.hooks;
const options = levers.opts;
let dial, preset;
try {
  ({ preset, dial } = dialChecked(headTransport));
} catch (e) {
  await refuse(e.message, hooks);
}
const booted = View.boot();
/** Epoch ms of the page's start, for the lab's ledger: docs/client/evidence/view-worker-start.md §The view worker's start, timed. */
const boot = {};
let issuedAt = 0;
const dialling = dial && dialEarly(dial).catch((e) => ({ refused: `connect: ${e.message}` }));
// Read while the dial is tried, which a series the host does not serve may never end.
const served = await globalThis.viewerMetadata.catch((e) => {
  if (dialling) dialling.then((d) => d.downloader?.terminate());
  return refuse(e.message, hooks);
});
boot.metadata = now();
const dialled = await dialling;
const delivery = dialled?.refused ? dialled : await delivered(q.get("delivery") ?? "view").catch((e) => ({ refused: e.message }));
if (delivery.refused) {
  dialled?.downloader?.terminate();
  await refuse(delivery.refused, hooks);
}
const meta = delivery.meta;
const n = meta.frameCount;
/** Under a level series, its level pictures' decode: client/README.md §Deliveries. */
const levels = meta.resolutionPreview && { frames: meta.frameCount, level: meta.resolutionPreview.level };
const cineFps = 1000 / (meta.frameTimeMs ?? (meta.cineRate ? 1000 / meta.cineRate : 100));
const transport = delivery.transport ? { ...delivery.transport, client: headTransport.client, module: headTransport.module, fallback: headTransport.fallback } : headTransport;
const pairing = pairFetched(meta);
// Handled here too: a refusal usually settles while the session dials, and is reported after it.
pairing.catch(() => {});
// From the start, whatever the check later says, so the phone's bar never changes shape after the first picture.
document.body.classList.toggle("paired", meta.lossy !== undefined);

// What the view's events write: declared before the view, which emits while it connects.
let progress = { have: 0, total: n, seen: { exact: 0, inexact: 0, unchecked: 0, routes: {} }, fillMs: null };
let shown = null;
/** The slice withheld for good under the hand, when nothing is shown: its number is final. */
let withheldAt = null;
const errors = [];
const errorsWhenShown = new Map();
/** `errors.length` when the painter's context last came back. */
let restoredAt = 0;
let rendererName = "starting";
let userVoi = null;
let pose = FIT;
let invert = false;
let view = null;
/** Set once the exact series is connected: the lossless button shows only then. */
let exactConnected = false;
let pairRefused = false;
const openedAt = now();
const visit = { id: crypto.randomUUID(), openedAt, from: fromOf(q), steps: stepsOf(openedAt), breaks: breaksOf(openedAt), losslessPresses: 0, sent: 0, firstPictureMs: null, firstExactMs: null, telemetry: null, tabBytes: null, by: byAddress(q) ? "address" : null, sending: false, asked: false, polling: false, filled: false, fillSent: false };
hooks?.arm(() => ({ received: progress.have, errors }));
watchRoom();
const follow = sliceSlider(sliceEl, n, { show, pause: () => view.playing && toggleCine() });
const on = viewEvents();

boot.viewWorker = now();
view = new View(booted, canvas, { meta, decode: preset.decode, keepMs: preset.keepMs, size: size(), emit: (type, event) => on[type](event), lab: { watch: hooks?.watch, settle: levers.settle, check: hooks?.check, logCine: Boolean(levers.cine), held: levers.held } });
// A browser may end a left page's sessions only at the idle timeout, or keep them past its check of the page, and a page
// restored from the back-forward cache has none: docs/transport/evidence/admission.md §2026-12-22, §2026-12-27.
addEventListener("beforeunload", () => {
  view.close();
  // A navigation that unloads nothing (a 204, a download) leaves this page closed: the reader's next touch reloads it.
  for (const type of ["pointerdown", "keydown"]) addEventListener(type, () => location.reload(), { once: true });
});
addEventListener("pagehide", () => view.close());
addEventListener("pageshow", (e) => e.persisted && location.reload());
// The reader's controls, before the waits: a picture painted early answers them. docs/client/design.md §Rules
losslessEl.onclick = () => {
  visit.losslessPresses += 1;
  view.exact();
};
function showFrame(i) {
  const step = view.show(i);
  follow(view.current);
  status();
  return step;
}
/** A reader's step, which the telemetry records: cine's are the view worker's own. */
function show(i) {
  const at = now();
  const step = showFrame(i);
  visit.steps.step(at, view.current);
  return step;
}

const toggleFull = fullScreenOn(document.getElementById("full"));
const cineEl = document.getElementById("cine");
function toggleCine() {
  if (view.playing) view.pause();
  else (visit.steps.leave(), view.play(cineFps));
  cineEl.textContent = view.playing ? "❚❚" : "▶";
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
  f: toggleFull,
  0: reset, Escape: reset,
};
addEventListener("keydown", (e) => {
  const k = KEYS[e.key];
  // In full screen Escape is the browser's way out, not the reset.
  if (e.key === "Escape" && document.fullscreenElement) return;
  if (!k || e.target === cineEl || e.target === losslessEl || (e.target === sliceEl && RANGE_KEYS.has(e.key))) return;
  e.preventDefault();
  k();
});
canvas.addEventListener("wheel", (e) => {
  e.preventDefault();
  if (e.ctrlKey) zoom(e.deltaY < 0 ? 1.1 : 1 / 1.1);
  else show(view.current + Math.sign(e.deltaY));
}, { passive: false });

/** A mouse's or a pen's primary drag moves window and level, a secondary or shift drag pans; a finger is `touch.js`'s. */
let drag = null;
const dragFrom = (x, y, pan) => (shown?.i === view.current ? { x, y, pan, voi: shown.window, pose } : null);
function dragTo(d, x, y) {
  const dx = x - d.x;
  const dy = y - d.y;
  if (d.pan) pose = { ...d.pose, panX: d.pose.panX + dx, panY: d.pose.panY + dy };
  else {
    const k = Math.max(d.voi.width, 1) / 256;
    userVoi = { ...d.voi, width: Math.max(1, d.voi.width + dx * k), center: d.voi.center + dy * k };
  }
  display();
}
canvas.addEventListener("pointerdown", (e) => {
  if (e.pointerType === "touch" || shown?.i !== view.current) return;
  canvas.setPointerCapture(e.pointerId);
  drag = dragFrom(e.clientX, e.clientY, e.button !== 0 || e.shiftKey);
});
canvas.addEventListener("pointermove", (e) => drag && dragTo(drag, e.clientX, e.clientY));
canvas.addEventListener("pointerup", () => (drag = null));
canvas.addEventListener("pointercancel", () => (drag = null));
touchOn(canvas, document.getElementById("finger"), {
  slices: n, current: () => view.current, show, pause: () => view.playing && toggleCine(),
  level: { from: (x, y) => dragFrom(x, y, false), to: dragTo }, pose: () => pose, setPose: (p) => ((pose = p), display()),
  tapped: tapMode ? panelOn(barEl) : undefined,
});
// A tap's own click would press the control it brings up under the finger: client/README.md §The viewer, *A touch screen*.
if (tapMode) canvas.addEventListener("touchend", (e) => e.preventDefault());
canvas.addEventListener("contextmenu", (e) => e.preventDefault());
addEventListener("resize", () => view.resize(size()));

await connectView();
// A refused pair leaves the view, the reason on the status line, its label saying so and no lossless button.
const pair = await pairing.catch((e) => {
  pairRefused = true;
  if (shown) showQuality(shown);
  fail(e.message);
  hooks?.report({ error: e.message });
  return null;
});
sliceEl.hidden = false;
if (pair) exactOnView(pair);
panelsOn();
if (preset.decode === 1) showFrame(view.current);

/** The telemetry's report: sent at each hide and once at the fill while it is on; the button saves it either way. */
function report() {
  const page = { frames: n, codec: meta.codec ?? "htj2k", delivery: delivery.name, client: transport.client, preset: preset.name,
    fillFrames: preset.decode === 1 ? null : progress.total, from: visit.from, by: visit.by, firstPictureMs: visit.firstPictureMs,
    firstExactMs: visit.firstExactMs, progress, errors, losslessPresses: visit.losslessPresses,
    memory: { windowFrames: memoryWindow(meta), frameBytes: decodedBytes(meta), tabBytes: visit.tabBytes, discarded: document.wasDiscarded } };
  const device = deviceOf(navigator, { width: screen.width, height: screen.height, dpr: self.devicePixelRatio || 1 }, rendererName === "starting" ? null : rendererName);
  return reportOf({ visit: visit.id, openedAt: visit.openedAt, at: now(), sent: visit.sent, page, telemetry: visit.telemetry, device, steps: visit.steps, breaks: visit.breaks });
}
function sendNow() {
  visit.sent += 1;
  send(report(), transport.reports_url);
}
/** Telemetry on or off, `by` the user, whose choice is kept on this device, or the address, which keeps nothing. */
function sending(on, by = "user") {
  if (by === "user") choose(on);
  visit.sending = on;
  visit.by = on ? by : null;
  askEl.hidden = true;
  if (by === "user") sendingEl.hidden = false;
  sendEl.checked = on;
  if (on) polled();
  sendFilled();
}
/** Once a visit, when the fill has ended and telemetry is on, whichever came last: a tab killed while visible after it still leaves its delivery's times. */
async function sendFilled() {
  if (!visit.filled || !visit.sending || visit.fillSent) return;
  visit.fillSent = true;
  // Asked at rest, never at a hide: it resolves at a garbage collection, after that hide's beacon is gone.
  tabBytes().then((b) => (visit.tabBytes = b));
  visit.telemetry = await view.telemetry().catch(() => visit.telemetry);
  sendNow();
}
function askOnce() {
  if (visit.asked || visit.by === "address") return;
  visit.asked = true;
  // Offered only where the transport file names where reports are kept: docs/adr/telemetry-in-production.md §10.
  if (!transport.reports_url) return;
  const chosen = choice();
  if (chosen === null) askEl.hidden = false;
  else sending(chosen);
}
document.getElementById("ask-send").onclick = () => sending(true);
document.getElementById("ask-keep").onclick = () => sending(false);
sendEl.onchange = () => sending(sendEl.checked);
/** A break's frame owed: the reader's frame has no picture on screen. */
function owed() {
  return shown === null || shown.i !== view.current;
}
function broke(cause, detail = null) {
  visit.breaks.add(now(), cause, detail, owed());
}
let hiddenAt = null;
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible" && hiddenAt !== null) broke("back", Math.round(now() - hiddenAt));
  hiddenAt = document.visibilityState === "hidden" ? now() : null;
  if (hiddenAt !== null && visit.sending) sendNow();
});
addEventListener("online", () => broke("online"));
addEventListener("offline", () => broke("offline"));
let linkType = linkTypeOf(navigator.connection?.type);
navigator.connection?.addEventListener?.("change", () => {
  const type = linkTypeOf(navigator.connection.type);
  if (type !== linkType) broke("type", (linkType = type));
});
document.getElementById("report").onclick = async () => {
  visit.telemetry = await view.telemetry().catch(() => visit.telemetry);
  download(report());
};

await hooks?.run({ n, decode: preset.decode, view, progress: () => progress, errors, shown: () => shown, show, toggleCine, cineFps,
  rendererName: () => rendererName, boot, issuedAt });

// The opening's steps, in call order.

/** Shows why the page does not open, tells a lab harness, and stops the page: awaited, it never settles. */
function refuse(why, hooks) {
  statusEl.textContent = `error: ${why}`;
  const mark = refusalMark(why);
  markEl.className = mark.className;
  markEl.textContent = mark.text;
  hooks?.report({ error: why });
  return new Promise(() => {});
}
/** The link's preset, and its dial, null for a link that does not dial or where the lab pins the transport; throws the first of the page's own refusals. */
function dialChecked(transport) {
  return { preset: presetOf(q), dial: transport.wt_url === undefined ? dialOf(q, q.get("series"), location.hostname) : null };
}
/** The downloader started and dialled on the link's fields alone, its own host's certificate trusted, before the view exists. */
async function dialEarly({ url, meta: m }) {
  const opts = await startOf(m, url, globalThis.viewerSeries.transport);
  await levers.started?.();
  issuedAt = boot.connect = now();
  return View.dial(withExact(url, m), "", opts);
}
/** What the downloader of series `m` at `url` starts with: its decoder, digests, groups and cache, and the view worker's first want. */
async function startOf(m, url, file, levels) {
  const { refuseWebCodecs, ...forDownloader } = options;
  // An optimal-quality series is grey and unsplit at its depth: docs/av1/payload-format.md §Optimal quality
  const decoder = forDownloader.decoder ?? (m.codec === "av1"
    ? { codec: "av1", refuseWebCodecs, ...(m.lossy?.depth && { layouts: [`g${m.lossy.depth}`] }), ...(await builds.dav1d) }
    : { ...(await builds.openjph), levels });
  const n = m.frameCount;
  // By entry: a level series' level pictures have none, its wholes their frame's.
  const digests = m.digests?.algorithm !== "xxh3-64" ? undefined : levels ? [...Array(n).fill(null), ...m.digests.frames] : m.digests.frames;
  return {
    transport: headTransport.module,
    fallback: headTransport.fallback,
    // The file follows a restarted server; a pair the lab named stays pinned. Absolute: the downloader would resolve it against its own script.
    transportFile: levers.transport ? undefined : new URL(file, location).href,
    digests,
    ...(m.lossy?.g > 1 && { groupLength: m.lossy.g, frameCount: n }),
    ...(levels && { levels }),
    cache: cacheOf(url, m),
    keepMs: preset.keepMs,
    ...forDownloader,
    decoder,
    firstWant: openingWant(n, preset, levers.held ?? memoryWindow(m), m.lossy?.g),
  };
}
/** The series `name` delivers of the one served: client/README.md §Deliveries. A level series whose frame fits the canvas falls back to the exact series. */
async function delivered(name, fellBack) {
  if (dial) checkDial(dial, served, await globalThis.viewerTransportFile, headTransport.client);
  const at = deliveryOf(served, name);
  if (!at) return { name, meta: served, transportFile: globalThis.viewerSeries.transport };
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
  if (!levelOn(m, screen, level)) return delivered("exact", `the frame shrinks by under 2^${level} onto ${screen.width}×${screen.height}`);
  if (preset.keepMs) throw new Error(`refused: ${preset.name} under delivery level — a keep part is not built for a level series`);
  return { name, meta: m, transport, transportFile: at.transport };
}
/**
 * An optimal-quality series is shown at optimal quality, each frame exact on request from its exact series, fetched and
 * checked while the session dials; the lossless button waits for the check, the first picture does not:
 * docs/client/evidence/pair-check-place.md.
 */
async function pairFetched(meta) {
  const p = pairOf(meta);
  if (!p) return null;
  const r = await fetch(p.metadata);
  if (!r.ok) throw new Error(`refused: ${p.metadata} answered ${r.status}`);
  const exactMeta = await r.json();
  checkPair(meta, exactMeta);
  boot.pair = now();
  return { ...p, meta: exactMeta };
}
/** The view joins the early dial, or starts its downloader and dials now; a failure is shown and stops the page. */
async function connectView() {
  try {
    if (dialled) await view.join(dialled, issuedAt);
    else {
      const opts = { ...(await startOf(meta, transport.wt_url, delivery.transportFile, levels)), wsUrl: transport.ws_url };
      // A lab harness slows the CPU from here: lab/viewer/levers.js.
      await levers.started?.();
      issuedAt = boot.connect = now();
      await view.connect(withExact(transport.wt_url, meta), transport.cert_sha256, opts, issuedAt);
    }
  } catch (e) {
    fail(`connect: ${e.message}`);
    hooks?.failed(String(e.message));
    throw e;
  }
}
/** Entry `n + i` of the view's series is slice i's exact frame, on the view's downloader. */
async function exactOnView(pair) {
  try {
    await view.exactOnView({ from: n, decoder: await builds.openjph, digests: pair.meta.digests.frames });
    exactConnected = true;
    losslessEl.hidden = !losslessAskable(qualityEl.className);
  } catch (e) {
    fail(`lossless: ${e.message}`);
  }
}
/** `?telemetry=1`, on with its panel, and `?strip=1`, the window live; off, the strip's module is not even loaded. */
function panelsOn() {
  // The address shows what it sends: docs/adr/telemetry-in-production.md §8.
  if (byAddress(q)) {
    telemetryEl.hidden = false;
    sending(true, "address");
    // The bar's box, which says it sends, only where the host keeps reports.
    if (transport.reports_url) sendingEl.hidden = false;
    else sending(false, "address");
  }
  if (q.get("strip") === "1") import("/client/viewer/strip.js").then(({ runStrip }) => runStrip(document.getElementById("strip"), countsEl, barEl, view));
}

// What the view tells the page.

/** What the view worker tells the page: never a frame. */
function viewEvents() {
  return {
    renderer: ({ renderer, error }) => ((rendererName = renderer ?? error), status()),
    progress: (p) => {
      progress = p;
      status();
      visit.filled ||= p.fillMs !== null;
      sendFilled();
    },
    shown: (s) => {
      shown = s;
      errorsWhenShown.set(s.i, errors.length);
      shownAt(visit, s);
      visit.steps.painted(s.drawnMs + issuedAt, s.i);
      visit.breaks.painted(s.drawnMs + issuedAt);
      const mark = markOf(s);
      markEl.className = mark.className;
      markEl.textContent = mark.text;
      showQuality(s);
      follow(view.current);
      askOnce();
      status();
    },
    withheld: (w) => unshown(null, withheldMark(w), w.i),
    waiting: () => unshown("waiting"),
    restored: () => ((restoredAt = errors.length), status()),
    step: (w) => visit.steps.told(w),
    ended: ({ cause, code }) => broke(cause, code),
    failed: ({ scope, i, reason }) => fail(scope === "frame" ? `frame ${i + 1}: ${reason}` : `${scope}: ${reason}`),
  };
}
function fail(why) {
  errors.push(why);
  askOnce();
  status();
}
/** The slice under the hand has no picture: the label says why, `mark` the failure that withheld slice `at`. */
function unshown(quality, mark = { className: "", text: "" }, at = null) {
  shown = null;
  withheldAt = at;
  markEl.className = mark.className;
  markEl.textContent = mark.text;
  showQuality({ quality });
  follow(view.current);
  status();
}
/** The quality label says what is painted, as the controller judged it; the overlay, `?overlay=1`, how it got here. */
function showQuality({ quality, about }) {
  qualityEl.hidden = !quality;
  const label = labelOf(pairRefused && quality === "optimal" ? "unpaired" : quality);
  qualityEl.className = label.className;
  qualityEl.textContent = label.text;
  losslessEl.hidden = !exactConnected || !losslessAskable(quality);
  if (!overlayEl.hidden) overlayEl.textContent = about ? overlayText(about, quality, meta.lossy) : "";
}
function status() {
  numberEl.textContent = numberOf(view?.current ?? 0, n, shown?.i ?? withheldAt);
  const soft = softwareRenderer(rendererName) ? " (software)" : "";
  const routes = Object.entries(progress.seen.routes).map(([p, k]) => `${p} ${k}`).join(", ") || "none yet";
  statusEl.textContent = [
    `frame ${(view?.current ?? 0) + 1} of ${n}`,
    `client ${transport.client}`,
    `delivery ${delivery.name}${delivery.fellBack ? ` (resolution preview not used: ${delivery.fellBack})` : ""}`,
    `received ${progress.have}, exact ${progress.seen.exact}, not exact ${progress.seen.inexact}, no digest ${progress.seen.unchecked}`,
    `routes: ${routes}`,
    `codec ${meta.codec ?? "htj2k"}`,
    `renderer ${rendererName}${soft}`,
    ...(shown?.firstShownMs != null ? [`first picture ${Math.round(shown.firstShownMs)} ms`] : []),
    progress.fillMs !== null ? `fill ${Math.round(progress.fillMs)} ms${progress.failed ? `, ${progress.failed} failed` : ""}` : preset.decode === 1 ? "on demand" : "filling",
    ...[lastError(errors, shown, errorsWhenShown, restoredAt)].filter(Boolean).map((e) => `error: ${e}`),
  ].join(" · ");
}
function size() {
  return { width: canvas.clientWidth, height: canvas.clientHeight, dpr: self.devicePixelRatio || 1 };
}
/** Sets a height index.html's layout takes from the picture, and resizes the view if the picture's room changed. */
function makeRoom(name, element) {
  const before = canvas.clientHeight;
  document.body.style.setProperty(name, `${element.getBoundingClientRect().height}px`);
  if (canvas.clientHeight !== before) view?.resize(size());
}
/** The notice's, the bar's or the counts' height followed, once `delivered` has measured the canvas. */
function watchRoom() {
  if (noticeEl) {
    makeRoom("--notice", noticeEl);
    new ResizeObserver(() => makeRoom("--notice", noticeEl)).observe(noticeEl);
  }
  // The folded bar's height, for index.html's phone layout; unfolded, the bar lies over the picture.
  if (!tapMode) new ResizeObserver(() => barEl.classList.contains("unfolded") || makeRoom("--bar", barEl)).observe(barEl);
  // On a touch screen the counts' row, however many lines it wraps to, lies between the strip's line and the panel.
  else new ResizeObserver(() => !countsEl.clientHeight || makeRoom("--counts", countsEl)).observe(countsEl);
}
/** The telemetry, polled once a second while it is on, the poll after the last one's answer: the panel's text, and the report's counts at a hide. */
async function poll() {
  const before = visit.telemetry;
  try {
    visit.telemetry = await view.telemetry();
    telemetryEl.textContent = telemetryText(visit.telemetry, before);
    telemetryEl.title = cacheText(visit.telemetry);
  } catch (e) {
    telemetryEl.textContent = `telemetry: ${e?.message ?? e}`;
  }
  if (visit.sending || !telemetryEl.hidden) setTimeout(poll, 1000);
  else visit.polling = false;
}
function polled() {
  if (visit.polling) return;
  visit.polling = true;
  poll();
}
