// Lab only, added to a scratch tree's viewer page by cell.sh: runs one visit of docs/app/evidence/iphone-cell.md and
// posts its rows to the Mac. ?cell=fill|steps&token=&report=
const q = new URLSearchParams(location.search);
const visit = q.get("cell");
const token = q.get("token");
// ms: the steps' pace and how long a frame may take to paint (iphone-cell.md §The table, rows 2 and 5).
const EVERY = 500, STEPS = 14, PAINT_WAIT = 20_000, FIRST_PAINT = 120_000, AWAY = 30_000, FILL_WAIT = 600_000;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const $ = (id) => document.getElementById(id);
const post = (kind, body = {}) =>
  fetch(q.get("report"), { method: "POST", body: JSON.stringify({ token, visit, kind, at: Date.now(), ...body }) }).catch(() => {});

async function until(test, ms) {
  const deadline = Date.now() + ms;
  for (let v; Date.now() < deadline; await sleep(50)) if ((v = test())) return v;
  return null;
}

/** What a reader sees, each change stamped; the view worker's beats (lab/redial-after-drop/beat.js). */
function watch() {
  const w = { log: [], beats: [] };
  let last = "";
  const note = () => {
    const r = { at: Date.now(), number: $("number").textContent, overlay: $("overlay").textContent };
    if (r.number + r.overlay !== last && w.log.length < 4000) (last = r.number + r.overlay, w.log.push(r));
  };
  for (const el of [$("number"), $("overlay")]) new MutationObserver(note).observe(el, { childList: true, characterData: true, subtree: true });
  note();
  new BroadcastChannel("lab-beat").onmessage = (e) => e.data.who.startsWith("view-worker") && "draws" in e.data && w.beats.length < 40000 && w.beats.push(Date.now());
  return w;
}

const total = () => Number(/^\d+ \/ (\d+)/.exec($("number").textContent)?.[1] ?? NaN);
const decodeMs = (overlay) => Number(/decode ([\d.]+) ms/.exec(overlay)?.[1] ?? NaN);
const paintedAt = (w, since, k) => w.log.find((r) => r.at >= since && r.number === `${k} / ${total()}`) ?? null;

async function ask(w, act, k) {
  const at = Date.now();
  act();
  const seen = await until(() => paintedAt(w, at, k), PAINT_WAIT);
  return { frame: k, at, paintedMs: seen && seen.at - at, decodeMs: seen ? decodeMs(seen.overlay) : null };
}

function slider(i) {
  const el = $("slice");
  el.value = String(i);
  el.dispatchEvent(new Event("input"));
}

async function steps() {
  const w = watch();
  const first = await until(() => $("number").textContent === `1 / ${total()}`, FIRST_PAINT);
  if (!first) return post("row", { error: `frame 1 not painted in ${FIRST_PAINT / 1000} s`, status: $("status").textContent });
  // The page takes keys from the task that shows its slider, which can come after frame 1 (iphone-cell.md, amended).
  await until(() => !$("slice").hidden, FIRST_PAINT);
  const n = total(), t0 = Date.now(), stepped = [];
  post("stepping");
  // Each step's frame is the one the page says it asked, read at once, as paint-steps.js reads it.
  for (let k = 0; k < STEPS; k++) {
    await sleep(t0 + k * EVERY - Date.now());
    const at = Date.now(), was = $("number").textContent;
    dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true, cancelable: true }));
    const now = $("number").textContent;
    stepped.push({ frame: Number(now.split(" / ")[0]), at, taken: now !== was });
  }
  await until(() => paintedAt(w, stepped.at(-1).at, stepped.at(-1).frame), PAINT_WAIT);
  for (const s of stepped) {
    const seen = paintedAt(w, s.at, s.frame);
    Object.assign(s, { paintedMs: seen && seen.at - s.at, decodeMs: seen ? decodeMs(seen.overlay) : null });
  }
  const jump = await ask(w, () => slider(n - 1), n);
  const edges = [t0, ...w.beats.filter((b) => b >= t0), Date.now()];
  const silenceMs = Math.max(...edges.slice(1).map((b, k) => b - edges[k]));
  await post("row", { n, steps: stepped, jump, silenceMs, beats: w.beats.length, status: $("status").textContent, log: w.log.slice(0, 400) });

  // Away and back: the Mac opens another app on this row, then this one again (iphone-cell.md §The visits).
  let hidden = null;
  const back = new Promise((resolve) => addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") hidden = Date.now();
    else if (hidden) resolve(Date.now() - hidden);
  }));
  const awayMs = await Promise.race([back, sleep(AWAY * 6).then(() => null)]);
  if (awayMs === null) return post("return", { error: "never sent away and back" });
  await sleep(1000);
  const asked = await ask(w, () => slider((n >> 1) - 1), n >> 1);
  post("return", { awayMs, asked, status: $("status").textContent });
}

async function fill() {
  const result = await until(() => globalThis.__viewerResult, FILL_WAIT);
  post("row", { page: result ?? { error: `no result in ${FILL_WAIT / 1000} s` } });
}

post("hello", { userAgent: navigator.userAgent, isolated: globalThis.crossOriginIsolated, path: location.pathname });
if (visit === "steps") steps();
else if (visit === "fill") fill();
