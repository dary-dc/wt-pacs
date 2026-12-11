// One visit of the deployed page and one jump during its fill, timed from the input to the jumped frame's paint on the
// page's clock (from its navigation); then the fill's end. ASK-BOUND's cells (docs/client/evidence/ask-during-a-fill.md):
// J1 to the last frame and J3 to frame 20, 300 ms after frame 0 is shown; F, the fill alone; O, the fill through a host-side
// outage (lab/host/outage.sh), with its longest silence between frames, watched through the client's "asked again" (a frame
// lost and wanted again, not given up) to the fill's end. Prints one `jump {…}` line.
//
//   NODE_PATH=$(npm root -g) node lab/net-client/jump.mjs --url 'https://host/?series=ID&client=ts' --cell J1
import { createRequire } from "node:module";

const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : undefined; };
const CELLS = { J1: { last: true, afterMs: 300 }, J3: { to: 20, afterMs: 300 }, F: {}, O: { silence: true, waitMs: 600_000, through: "asked again" } };
const cell = CELLS[arg("--cell")];
if (!arg("--url") || !cell) {
  console.log("jump.mjs --url URL --cell J1|J3|F|O");
  process.exit(2);
}

/** The view worker's events as the page hears them, on the page's clock. */
function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, fillMs: m.fillMs, have: m.have, total: m.total, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

/** The first frame-0 paint, the jumped frame's paint after `t0`, or the fill's end; or the first failure not `through`. */
const waitFor = (page, want) => page.waitForFunction(({ kind, to, t0, through }) => {
  const e = globalThis.__events ?? [];
  const bad = e.find((x) => x.type === "failed" && !(through && x.reason?.includes(through)));
  if (bad) return { error: `${bad.scope}: ${bad.reason}` };
  const pick = { shown: (x) => x.type === "shown" && x.i === 0, jumped: (x) => x.type === "shown" && x.i === to && x.t >= t0,
    filled: (x) => x.type === "progress" && x.fillMs != null }[kind];
  return e.find(pick) ?? null;
}, { through: cell.through ?? null, ...want }, { timeout: cell.waitMs ?? 180_000, polling: 5 }).then((h) => h.jsonValue());

/** The longest wait between two progress events or the last and the visit's end, its ends on the wall clock (UTC ms), the
 * frames held before it, and each failure's UTC ms. */
function longestSilence() {
  const e = globalThis.__events ?? [];
  const p = e.filter((x) => x.type === "progress");
  if (p.length) p.push({ t: performance.now(), have: p.at(-1).have, total: p.at(-1).total, end: true });
  let best = null;
  for (let k = 1; k < p.length; k++) {
    if (!best || p[k].t - p[k - 1].t > best.gapMs) best = { gapMs: Math.round(p[k].t - p[k - 1].t), from: p[k - 1], to: p[k] };
  }
  const utc = (x) => Math.round(performance.timeOrigin + x.t);
  const last = p.at(-1);
  const failedUtc = e.filter((x) => x.type === "failed").map(utc);
  return best
    ? { gapMs: best.gapMs, gapFromUtc: utc(best.from), gapToUtc: utc(best.to), gapToEnd: !!best.to.end, haveBefore: best.from.have, have: last.have, total: last.total, failedUtc }
    : { gapMs: null, have: last?.have ?? 0, total: last?.total ?? null, failedUtc };
}

const args = (process.env.CHROME_ARGS ?? "").split(" ").filter(Boolean);
const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ args });
const row = { cell: arg("--cell") };
let jumpedAt = null;
let page;
try {
  page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
  // A page error ends the visit at once: a handshake refused during a server's recreate otherwise waits out the 180 s.
  let refuse;
  const pageFailed = new Promise((_, reject) => (refuse = reject));
  pageFailed.catch(() => {});
  page.on("pageerror", (e) => { row.pageError ??= e.message; refuse(new Error(`page error: ${e.message}`)); });
  const first = (p, want) => Promise.race([waitFor(p, want), pageFailed]);
  await page.addInitScript(watch);
  await page.goto(arg("--url"), { waitUntil: "commit" });
  const shown = await first(page, { kind: "shown" });
  if (shown.error) throw new Error(shown.error);
  row.firstShownMs = Math.round(shown.t);
  if (cell.afterMs !== undefined) {
    const to = cell.last ? Number(await page.$eval("#slice", (el) => el.max)) : cell.to;
    const t0 = await page.evaluate(async ({ at, to }) => {
      await new Promise((ok) => setTimeout(ok, at - performance.now()));
      const el = document.getElementById("slice");
      el.value = String(to);
      el.dispatchEvent(new Event("input"));
      return performance.now();
    }, { at: shown.t + cell.afterMs, to });
    const jumped = await first(page, { kind: "jumped", to, t0 });
    if (jumped.error) throw new Error(jumped.error);
    Object.assign(row, { to, jumpMs: Math.round(jumped.t - t0) });
    jumpedAt = t0;
  }
  const filled = await first(page, { kind: "filled" });
  if (filled.error) throw new Error(filled.error);
  row.fillMs = Math.round(filled.fillMs);
  // A jump after the fill's end times a held frame, not an ask behind the fill.
  if (jumpedAt !== null && filled.t < jumpedAt) row.afterFill = true;
} catch (e) {
  row.error = e.message.split("\n")[0];
} finally {
  if (cell.silence && page) Object.assign(row, await page.evaluate(longestSilence).catch((e) => ({ silenceError: e.message })));
  await browser.close();
}
console.log(`jump ${JSON.stringify(row)}`);
process.exit(row.error ? 1 : 0);
