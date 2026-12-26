// Lab only, added to a copy of the viewer's page: held_asks.py's arms run by the page itself, where no WebDriver reaches
// (WKWebView), its row posted to `report`. ?steps=500ms|after-restore&order=&round=&route=&token=&report=&frames=
// docs/app/evidence/features-by-route/probe.md §Protocol 4; the arms: docs/client/evidence/where-safari-holds-the-asks.md §13
const q = new URLSearchParams(location.search);
const arm = q.get("steps");
// held_asks.py's constants, in ms.
const EVERY = 500, STEPS = { "500ms": 7, "after-restore": 1 }, AFTER_RESTORE_STEPS = 7;
const FIRST_PAINT = 60_000, RESTORE_WAIT = 45_000, HOLD = 30_000, PAINT_WAIT = 60_000;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const $ = (id) => document.getElementById(id);

async function until(test, ms) {
  const deadline = Date.now() + ms;
  for (let v; Date.now() < deadline; await sleep(200)) if ((v = test())) return v;
  return null;
}

function watch() {
  const w = { log: [], probe: [], steps: [], beats: [] };
  const num = $("number"), st = $("status");
  let last = "";
  const note = () => {
    const r = { at: Date.now(), number: num.textContent, status: st.textContent };
    if (r.number + r.status !== last && w.log.length < 4000) (last = r.number + r.status, w.log.push(r));
  };
  for (const el of [num, st]) new MutationObserver(note).observe(el, { childList: true, characterData: true, subtree: true });
  new MutationObserver(() => w.probe.length < 4000 && w.probe.push(Date.now())).observe($("telemetry"), { childList: true, characterData: true, subtree: true });
  note();
  new BroadcastChannel("lab-beat").onmessage = (e) => w.beats.length < 40000 && w.beats.push({ ...e.data, got: Date.now() });
  return w;
}

async function step(w, count) {
  const from = w.steps.length;
  for (let k = 0; k < count; k++) {
    if (k) await sleep(w.steps[from].at + k * EVERY - Date.now());
    dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true, cancelable: true }));
    w.steps.push({ at: Date.now(), number: $("number").textContent });
  }
}

// The loss as the page shows it, and the view worker's first beat whose draws pass its last count before the loss.
function redrawn(w, since) {
  const lost = w.log.find((r) => r.at >= since && r.status.includes("context was lost"))?.at;
  if (!lost) return null;
  const view = w.beats.filter((b) => b.who.startsWith("view-worker") && "draws" in b);
  const before = view.filter((b) => b.got <= lost).at(-1)?.draws ?? 0;
  return [lost, view.find((b) => b.got > lost && b.draws > before)?.got ?? null];
}

async function run() {
  const row = { token: q.get("token"), phase: "steps", arm, order: +q.get("order"), round: +q.get("round"),
    browser: q.get("route"), version: navigator.userAgent, openedAt: Date.now() };
  const first = `1 / ${q.get("frames")}`;
  if (!(await until(() => $("number").textContent === first, FIRST_PAINT))) {
    return { ...row, error: `frame 1 not painted in ${FIRST_PAINT / 1000} s`, status: $("status").textContent };
  }
  const w = watch();
  row.firstStepAt = Date.now();
  await step(w, STEPS[arm]);
  if (arm === "after-restore") {
    const seen = await until(() => redrawn(w, row.firstStepAt)?.[1] && redrawn(w, row.firstStepAt), RESTORE_WAIT);
    [row.lostAt, row.redrawnAt] = seen ?? redrawn(w, row.firstStepAt) ?? [null, null];
    row.restepAt = Date.now();
    await step(w, AFTER_RESTORE_STEPS);
  }
  row.lastStepAt = Date.now();
  row.owed = $("number").textContent.split(" · ")[0];
  const since = row.restepAt ?? row.firstStepAt, hold = Date.now() + HOLD;
  const painted = () => w.log.find((r) => r.at >= since && r.number === row.owed)?.at ?? null;
  await until(() => painted() !== null && Date.now() > hold, PAINT_WAIT);
  row.paintedAt = painted();
  return { ...row, page: w, status: $("status").textContent };
}

async function report(row) {
  row.closedAt = Date.now();
  const body = JSON.stringify(row);
  try {
    await fetch(`${q.get("report")}/row`, { method: "POST", body });
  } catch (e) {
    window.webkit?.messageHandlers?.result?.postMessage(JSON.stringify({ ...row, page: undefined, postError: String(e) }));
  }
}

if (arm in STEPS) run().catch((e) => ({ token: q.get("token"), phase: "steps", arm, error: `page: ${e}` })).then(report);
