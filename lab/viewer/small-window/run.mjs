// Nearby under a small memory window, on the product's viewer in headless Chromium: docs/client/evidence/nearby-small-window.md
//
//   NODE_PATH=$(npm root -g) node lab/viewer/small-window/run.mjs URL N G HELD [--client ts|ws] [--label L] >> rows.jsonl
//     URL the page's origin, its pair already served (scripts/demo-pair.sh); N frames in groups of G; HELD the window, ?held=
import { createRequire } from "node:module";
import { expectedAfter } from "./expected.mjs";

const [origin, N, G, HELD] = process.argv.slice(2);
const n = Number(N), g = Number(G), held = Number(HELD);
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const client = arg("--client", "ts");
const label = arg("--label", "");
const { chromium } = createRequire(import.meta.url)("playwright");

/** In the page: every view worker message the page reads, its events timed, its last strip and telemetry kept. */
function tap() {
  globalThis.__events = [];
  globalThis.__steps = [];
  addEventListener("keydown", () => globalThis.__steps.push(performance.now()), { capture: true });
  addEventListener("input", () => globalThis.__steps.push(performance.now()), { capture: true });
  const at = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return at.get.call(this); },
    set(h) {
      at.set.call(this, (e) => {
        const d = e.data;
        if (d?.kind === "event" && d.type !== "progress") globalThis.__events.push({ t: performance.now(), type: d.type, i: d.i, quality: d.quality });
        if (d?.value?.states) globalThis.__strip = d.value;
        if (d?.value?.arrivals) globalThis.__telemetry = { arrivals: d.value.arrivals, fromCache: d.value.fromCache, cached: d.value.cached };
        return h.call(this, e);
      });
    },
  });
}

const browser = await chromium.launch({ args: ["--ignore-certificate-errors"] });
const page = await (await browser.newContext({ viewport: { width: 1024, height: 768 } })).newPage();
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
await page.addInitScript(tap);
await page.goto(`${origin}/?telemetry=1&strip=1&held=${held}&client=${client}`);
await page.waitForFunction(() => globalThis.__events?.some((e) => e.type === "shown"), null, { timeout: 30000 });

const steps = [];
const ev = () => page.evaluate(() => ({ events: globalThis.__events.length, steps: globalThis.__steps.length, strip: globalThis.__strip, telemetry: globalThis.__telemetry }));
const key = async (k, i) => { steps.push(i); await page.keyboard.press(k); };
const slider = async (i) => { steps.push(i); await page.$eval("#slice", (el, v) => { el.value = v; el.dispatchEvent(new Event("input", { bubbles: true })); }, String(i)); };
const current = () => page.evaluate(() => Number(document.getElementById("status").textContent.match(/^frame (\d+)/)[1]) - 1);

/** Until nothing is on its way and the strip has caught up, or 15 s: what the strip shows then. */
async function settled() {
  const until = Date.now() + 15000;
  let s;
  do {
    await page.waitForTimeout(250);
    s = (await ev()).strip;
  } while (Date.now() < until && (!s || s.states.includes(1) || s.current !== ((steps.at(-1) ?? 0) + n) % n));
  await page.waitForTimeout(1200);
  return ev();
}

const rows = [];
let before = await settled();
async function gesture(name, act) {
  const from = before.events;
  await act();
  const after = await settled();
  const evs = (await page.evaluate((k) => globalThis.__events.slice(k), from));
  const stepAt = await page.evaluate((k) => globalThis.__steps.slice(k), before.steps);
  const asked = steps.slice(steps.length - stepAt.length).map((i) => (i + n) % n);
  // Each step's wait: from its key or slider input to its frame's first paint after it, in ms.
  const waits = asked.map((i, k) => { const e = evs.find((x) => x.type === "shown" && x.i === i && x.t >= stepAt[k]); return e ? e.t - stepAt[k] : null; });
  const painted = waits.filter((w) => w !== null);
  const heldNow = after.strip.states.flatMap((s, i) => (s === 3 ? [i] : []));
  const expected = expectedAfter({ n, g, held, steps: steps.map((i) => (i + n) % n) });
  rows.push({
    label, client, n, g, held, gesture: name, at: new Date().toISOString(),
    held_frames: heldNow.length, expected_frames: expected.length, held_is_expected: heldNow.join() === expected.join(),
    missing: expected.filter((i) => !heldNow.includes(i)), extra: heldNow.filter((i) => !expected.includes(i)),
    coming: after.strip.states.filter((s) => s === 1).length,
    link_frames: after.telemetry.arrivals.frames - before.telemetry.arrivals.frames,
    link_bytes: after.telemetry.arrivals.bytes - before.telemetry.arrivals.bytes,
    from_cache: after.telemetry.fromCache - before.telemetry.fromCache,
    steps: asked.length, steps_painted: painted.length, steps_over_50ms: painted.filter((w) => w > 50).length, slowest_step_ms: painted.length ? Math.round(Math.max(...painted)) : null,
    waiting: evs.filter((e) => e.type === "waiting").length, withheld: evs.filter((e) => e.type === "withheld").length,
    failed: evs.filter((e) => e.type === "failed").length,
    shown: evs.filter((e) => e.type === "shown").length,
  });
  before = after;
}

const right = (k) => async () => { for (let s = 0; s < k; s++) { const c = await current(); await key("ArrowRight", c + 1); } };
const rightFast = (k) => async () => { const c = await current(); for (let s = 0; s < k; s++) await key("ArrowRight", c + s + 1); };
const leftSlow = (k, ms) => async () => { for (let s = 0; s < k; s++) { const c = await current(); await key("ArrowLeft", c - 1); await page.waitForTimeout(ms); } };
const rightSlow = (k, ms) => async () => { for (let s = 0; s < k; s++) { const c = await current(); await key("ArrowRight", c + 1); await page.waitForTimeout(ms); } };

await gesture("slow scroll, 150 ms a step, to the end", rightSlow(n - 1, 150));
await gesture("slow scroll back, 150 ms a step, 20 steps", leftSlow(20, 150));
await gesture("fast scroll, keys back to back, 24 steps", async () => { const c = await current(); for (let s = 0; s < 24; s++) await key("ArrowLeft", c - s - 1); });
await gesture("a turn: 6 steps back the other way", rightSlow(6, 150));
await gesture("a jump by the slider to the far end", () => slider(n - 3));
await gesture("a jump by the slider back to the start", () => slider(2));
await gesture("Home then 3 steps", async () => { await key("Home", 0); await right(3)(); });
await gesture("a rock over a group boundary", async () => { await slider(2 * g - 1); for (const k of ["ArrowRight", "ArrowLeft", "ArrowRight", "ArrowLeft"]) { const c = await current(); await key(k, k === "ArrowRight" ? c + 1 : c - 1); await page.waitForTimeout(150); } });
// Lossless pressed at the window's last frame ahead, then left and come back to: its label each time.
const qualityOf = (i) => page.evaluate((j) => globalThis.__events.filter((e) => e.type === "shown" && e.i === j).at(-1)?.quality ?? null, i);
if (process.argv.includes("--lossless")) {
  await gesture("lossless pressed at the window's edge", async () => { await slider(2 * g - 1); await page.waitForTimeout(500); await page.keyboard.press("l"); await page.waitForTimeout(3000); });
  rows.at(-1).quality = await qualityOf(2 * g - 1);
  await gesture("that slice left beyond the window", () => slider(n - 3));
  await gesture("and come back to", () => slider(2 * g - 1));
  rows.at(-1).quality = await qualityOf(2 * g - 1);
}

// A background tab's freeze, as Chromium's lifecycle has it: the page's tasks stop for 3 s, then run on.
await gesture("a frozen tab returning", async () => {
  const cdp = await page.context().newCDPSession(page);
  await cdp.send("Page.setWebLifecycleState", { state: "frozen" });
  await new Promise((r) => setTimeout(r, 3000));
  await cdp.send("Page.setWebLifecycleState", { state: "active" });
});

// A play to the end and over the loop: the cine's own steps, each frame's first paint after its tick.
const fps = await page.evaluate(() => 25);
await slider(n - 12);
before = await settled();
const fromPlay = before.events;
steps.length = 0;
await page.keyboard.press(" ");
await page.waitForTimeout(((n + 24) * 1000) / fps);
await page.keyboard.press(" ");
const played = await page.evaluate((k) => globalThis.__events.slice(k), fromPlay);
const shownOrder = played.filter((e) => e.type === "shown").map((e) => e.i);
const after = await settled();
rows.push({
  label, client, n, g, held, gesture: "play from n − 12 over the loop, then 24 frames", at: new Date().toISOString(),
  shown: shownOrder.length, skipped_near_loop: [...Array(12).keys()].filter((i) => !shownOrder.includes(i)).length,
  first_shown_after_loop: shownOrder[shownOrder.indexOf(n - 1) + 1] ?? null,
  link_frames: after.telemetry.arrivals.frames - before.telemetry.arrivals.frames,
  from_cache: after.telemetry.fromCache - before.telemetry.fromCache,
  waiting: played.filter((e) => e.type === "waiting").length, failed: played.filter((e) => e.type === "failed").length,
});

for (const r of rows) console.log(JSON.stringify({ ...r, errors: errors.length }));
await browser.close();
