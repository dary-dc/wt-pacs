/** The visit's gestures on the release's viewer, its own elements and handlers, the app's view under it: ?drive=1. docs/native/evidence/under-page-whole.md §Protocol */
const q = new URLSearchParams(location.search);
const $ = (id) => document.getElementById(id);
const frame = () => new Promise(requestAnimationFrame);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// Long enough that the app has dialled for 10 s by the mark, the page loaded within 2 s of its start.
const REFUSED_MS = 12_000;
// A driven pointer has no capture to take, which a finger's has: touch.js's capture is let fail, nothing else changes.
const capture = Element.prototype.setPointerCapture;
Element.prototype.setPointerCapture = function (id) {
  try { capture.call(this, id); } catch {}
};

const app = (m) => (globalThis.webkit?.messageHandlers?.appView ?? globalThis.appViewLink ?? globalThis.appViewStandIn).postMessage(JSON.stringify({ kind: "lab", ...m }));
const log = () => globalThis.appViewLog ?? [];
const seen = () => ({ number: $("number").textContent, quality: $("quality").hidden ? null : $("quality").textContent, mark: $("mark").textContent,
  lossless: !$("lossless").hidden, status: $("status").textContent, slider: Number($("slice").value) });

async function until(test, ms) {
  for (const end = performance.now() + ms; performance.now() < end; await sleep(100)) if (test()) return true;
  return false;
}
/**
 * Settled, from log entry `from` on: the slice under the hand painted (its number without "· …"), a `shown` back for each
 * show and display sent, or 3 s with none, and no message either way for 500 ms; at most 30 s.
 */
async function quiet(from = log().length) {
  const settled = () => !$("number").textContent.endsWith("…");
  const owed = () => {
    const part = log().slice(from);
    return part.filter((m) => m.way === "sent" && (m.kind === "show" || m.kind === "display")).length > part.filter((m) => m.kind === "shown").length;
  };
  for (let k = 0, at = -1, since = performance.now(); k < 300; k++, await sleep(100)) {
    if (log().length !== at) (at = log().length), (since = performance.now());
    const still = performance.now() - since;
    if (still >= 500 && settled() && (!owed() || still >= 3000)) return;
  }
}

/** One gesture's messages by way and kind, with their bytes, the frames the app painted for them, and what the reader sees after. */
async function gesture(name, act) {
  globalThis.driveAt = name;
  const from = log().length;
  const t0 = performance.now();
  await act();
  await quiet(from);
  const ms = Math.round(performance.now() - t0);
  const part = log().slice(from);
  const by = {};
  for (const m of part) {
    const k = `${m.way} ${m.kind}`;
    by[k] ??= { n: 0, bytes: 0 };
    by[k].n += 1;
    by[k].bytes += m.bytes;
  }
  const shown = part.filter((m) => m.kind === "shown");
  return { name, ms, messages: by, shown: shown.length, painted: shown.filter((m) => m.painted).length, differing: shown.reduce((n, m) => n + (m.differing ?? 0), 0),
    qualities: [...new Set(shown.map((m) => m.quality))], lastShown: shown.at(-1)?.i ?? null, seen: seen() };
}

const canvas = $("view");
const centre = () => {
  const b = canvas.getBoundingClientRect();
  return [b.left + b.width / 2, b.top + b.height / 2];
};
const pointer = (type, id, x, y) => canvas.dispatchEvent(new PointerEvent(type, { pointerId: id, pointerType: "touch", isPrimary: id === 1, bubbles: true, clientX: x, clientY: y }));

/** One finger, `moves` moves of (dx, dy) CSS px, one a refresh. */
async function drag(moves, dx, dy) {
  const [x0, y0] = centre();
  pointer("pointerdown", 1, x0, y0 - 100);
  for (let k = 1; k <= moves; k++) (await frame(), pointer("pointermove", 1, x0 + k * dx, y0 - 100 + k * dy));
  pointer("pointerup", 1, x0 + moves * dx, y0 - 100 + moves * dy);
}

/** Two fingers, their spread from `s0` to `s1` CSS px and their midpoint moved by (dx, dy), in `moves` moves. */
async function pinch(moves, s0, s1, dx, dy) {
  const [cx, cy] = centre();
  const at = (k) => {
    const s = s0 + ((s1 - s0) * k) / moves;
    return [[cx - s / 2 + (dx * k) / moves, cy + (dy * k) / moves], [cx + s / 2 + (dx * k) / moves, cy + (dy * k) / moves]];
  };
  at(0).forEach(([x, y], f) => pointer("pointerdown", f + 1, x, y));
  for (let k = 1; k <= moves; k++) (await frame(), at(k).forEach(([x, y], f) => pointer("pointermove", f + 1, x, y)));
  at(moves).forEach(([x, y], f) => pointer("pointerup", f + 1, x, y));
}

const key = (k) => document.body.dispatchEvent(new KeyboardEvent("keydown", { key: k, bubbles: true }));
function jump(i) {
  $("slice").value = String(i);
  $("slice").dispatchEvent(new Event("input"));
}
/** The panel up, as a tap brings it on a phone, so its buttons can be pressed. */
const panel = () => $("bar").classList.add("shown");

async function filled() {
  const t0 = performance.now();
  const ended = () => log().some((m) => m.way === "received" && m.kind === "failed");
  const done = await until(() => ended() || (log().some((m) => m.kind === "progress") && /fill \d+ ms|on demand/.test($("status").textContent)), 300_000);
  return { done, waitedMs: Math.round(performance.now() - t0), status: $("status").textContent };
}

/** What the page asked of its host: each resource, how it was asked and its answer. */
const resources = () => performance.getEntriesByType("resource").map((e) => ({ path: new URL(e.name).pathname, by: e.initiatorType, status: e.responseStatus ?? null }));

async function mark(name, record) {
  await quiet();
  const b = canvas.getBoundingClientRect();
  const box = (el) => {
    const r = el.getBoundingClientRect();
    return { left: r.left, top: r.top, width: r.width, height: r.height };
  };
  const controls = Object.fromEntries(["number", "slice", "bar", "quality"].filter((k) => !$(k).hidden && $(k).getBoundingClientRect().width).map((k) => [k, box($(k))]));
  app({ mark: name, page: { ...record, picture: { left: b.left, top: b.top, width: b.width, height: b.height }, controls, dpr: devicePixelRatio,
    innerWidth, innerHeight, shown: seen(), sent: log().filter((m) => m.way === "sent").length, received: log().filter((m) => m.way === "received").length,
    log: log().map(({ t, way, kind, bytes, i, quality, differing, painted }) => [Math.round(t), way, kind, bytes, i ?? null, quality ?? null, differing ?? null, painted ?? null]),
    resources: resources() } });
}

// A view server that accepts each session and closes it: the app's dials over REFUSED_MS, and nothing else.
if (q.get("drive") === "1" && q.has("refused")) {
  await sleep(REFUSED_MS);
  app({ mark: "refused" });
} else if (q.get("drive") === "1" && q.has("owed")) {
  // Sent away while the fill owes frames: the host stops the view's server at the first frame; back, the fill's end.
  if (await until(() => /received [1-9]/.test($("status").textContent), 120_000)) app({ mark: "filling" });
  await mark("before", { owed: true });
  globalThis.wholeReturn = async () => mark("return", { fill: await filled() });
} else if (q.get("drive") === "1") {
  // The network change's and the server's end's visits: the host is told once the first frame has landed, and turns Wi-Fi off
  // or ends the view's server.
  if ((q.has("change") || q.has("ended")) && await until(() => /received [1-9]/.test($("status").textContent), 120_000)) app({ mark: "filling" });
  // The server's end: slices the fill has not reached are asked, the last first, one each 50 ms, so an ask meets the ended session.
  if (q.has("ended")) for (let k = 0, n = Number($("slice").max) + 1; k < 40; k++) (jump(n - 1 - k), await sleep(50));
  const fill = await filled();
  const n = Number($("slice").max) + 1;
  const steps = [];
  steps.push(await gesture("step", () => key("ArrowDown")));
  steps.push(await gesture("scroll", () => drag(12, 0, 16)));
  steps.push(await gesture("jump", () => jump(Math.floor((2 * n) / 3))));
  panel();
  steps.push(await gesture("contrast", async () => {
    $("finger").click();
    await drag(10, 8, 4);
    $("finger").click();
  }));
  steps.push(await gesture("zoom", () => pinch(10, 100, 200, 0, 0)));
  steps.push(await gesture("pan", () => pinch(10, 150, 150, 40, 30)));
  steps.push(await gesture("reset", () => key("0")));
  panel();
  steps.push(await gesture("cine", async () => {
    $("cine").click();
    await sleep(2000);
    $("cine").click();
  }));
  panel();
  if (q.has("exactdown")) {
    // The exact series' server stopped by the host before the press: steps after it into slices no gesture reached (from
    // the scroll's end), then the lossless frame's failure.
    steps.push(await gesture("unreached", () => jump(steps[1].lastShown)));
    app({ mark: "exactdown" });
    await sleep(3000);
    steps.push(await gesture("lossless", () => $("lossless").click()));
    for (let k = 1; k <= 5; k++) steps.push(await gesture(`after-${k}`, () => key("ArrowDown")));
    await until(() => log().some((m) => m.way === "received" && m.kind === "failed"), 60_000);
  } else {
    steps.push(await gesture("lossless", async () => {
      if ($("lossless").hidden) return;
      $("lossless").click();
      await until(() => $("quality").classList.contains("lossless"), 30_000);
    }));
  }
  await mark("before", { fill, steps, n });
  /** Called by the app once it is back and has painted again. */
  globalThis.wholeReturn = async () => {
    const back = [await gesture("step", () => key("ArrowDown"))];
    await mark("return", { steps: back });
  };
}
