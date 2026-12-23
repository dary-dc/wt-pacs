/**
 * Telemetry offered only where the host keeps reports, in headless Chromium against a host of several series at `--url`.
 * `--kept 1`: the list offers its box; ticked, a series opened from it and the tab hidden, the visit's line is kept; a person's
 * *Send* in the viewer the same; `?telemetry=1` hidden before the host answers sends at the hide. `--kept 0`: no box on the
 * list, no question or box in the viewer, and `?telemetry=1` typed by hand shows its panel, claims no send, and leaves no line.
 * `--lines` is a shell command printing the host's kept lines.
 * Every visit poses as a person's browser (`navigator.webdriver` false), kept as a user's. `--kept 1 --who`, on a receiver whose rate
 * limits are fresh: an automated visit is not kept, and a scripted scroll on a device marked by `?team=1` gives its known steps, kept
 * and marked the team's; a step left for cine before its picture keeps no wait.
 * docs/adr/telemetry-in-production.md §8
 *
 *   NODE_PATH=$(npm root -g) node client/viewer/telemetry-check.mjs --url http://127.0.0.1:8765/ --series grey --kept 1 \
 *     --lines 'docker compose -f deploy/compose.yml exec -T web cat /reports/visits.log'
 */
import { execSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { parseArgs } from "node:util";

const { values: a } = parseArgs({ options: { url: { type: "string" }, series: { type: "string" }, kept: { type: "string" }, lines: { type: "string" }, who: { type: "boolean" } } });
if (!a.url || !a.series || !["0", "1"].includes(a.kept) || !a.lines || (a.who && a.kept !== "1")) throw new Error("usage: --url U --series ID --kept 0|1 --lines CMD [--who, with --kept 1]");
const kept = a.kept === "1";
const lines = () => {
  try {
    return execSync(a.lines, { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).split("\n").filter(Boolean);
  } catch {
    return [];
  }
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const failures = [];
const say = (ok, why) => (ok ? console.log(`ok: ${why}`) : (failures.push(why), console.log(`FAIL: ${why}`)));

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
/** A context of its own, so no choice is kept from an earlier visit; a person's browser unless `automated`; `before` readies the context. */
async function fresh(path, { automated = false, before = async () => {} } = {}) {
  const context = await browser.newContext({ acceptDownloads: true });
  await before(context);
  if (!automated) await context.addInitScript(() => Object.defineProperty(Navigator.prototype, "webdriver", { get: () => false }));
  const tab = await context.newPage();
  tab.on("pageerror", (e) => say(false, `page error: ${e.message}`));
  await tab.goto(new URL(path, a.url).href);
  return tab;
}
const pictured = (tab) => tab.waitForFunction(() => /first picture/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
/** The report the page saves. */
async function reportOf(tab) {
  const [file] = await Promise.all([tab.waitForEvent("download"), tab.click("#report")]);
  return JSON.parse(readFileSync(await file.path(), "utf8"));
}
const visitOf = async (tab) => (await reportOf(tab)).visit;
/** The kept report of `visit`, parsed, or undefined. */
const keptReport = (visit) => lines().map((l) => JSON.parse(JSON.parse(l).report)).filter((r) => r.visit === visit).at(-1);
/** Hides the page by leaving it, then waits up to 5 s for a kept line naming `visit`. */
async function leave(tab, visit) {
  await tab.goto("about:blank");
  for (let i = 0; i < 50 && !lines().some((l) => l.includes(visit)); i++) await sleep(100);
  await tab.context().close();
  return lines().some((l) => l.includes(visit));
}
const link = (tab) => tab.getByRole("link", { name: a.series, exact: true });

if (a.who) {
  let tab = await fresh(`/?series=${a.series}&telemetry=1`, { automated: true });
  await pictured(tab);
  const robot = await reportOf(tab);
  say(robot.from === "automated", "a browser WebDriver drives reports itself automated");
  say(!(await leave(tab, robot.visit)), `and its visit ${robot.visit} is not kept`);

  // Known steps: three on, a stop, two back (a turn), a stop; ArrowRight wraps past the last frame.
  tab = await fresh(`/?series=${a.series}&telemetry=1&team=1`);
  await pictured(tab);
  for (const key of ["ArrowRight", "ArrowRight", "ArrowRight", "pause", "ArrowLeft", "ArrowLeft", "pause"]) {
    if (key === "pause") await sleep(1000);
    else (await tab.keyboard.press(key), await sleep(250));
  }
  // A step and cine pressed in one task, before the step's picture; cine plays past a wrap, then stops.
  await tab.evaluate(() => ["ArrowRight", " "].forEach((key) => dispatchEvent(new KeyboardEvent("keydown", { key }))));
  await sleep(2500);
  await tab.keyboard.press(" ");
  const scrolled = await reportOf(tab);
  const n = scrolled.series.frames;
  const frames = [1, 2, 3, 2, 1, 2].map((i) => i % n);
  say(JSON.stringify(scrolled.steps.map(([, frame]) => frame)) === JSON.stringify(frames), `the scroll's frames ${JSON.stringify(scrolled.steps)}, ${JSON.stringify(frames)} asked`);
  const ats = scrolled.steps.map(([at]) => at);
  say(ats.every((at, k) => k === 0 || at - ats[k - 1] >= 240) && ats[3] - ats[2] >= 1240, "each step's time from the opening, the stop between them");
  say(scrolled.steps.slice(0, -1).every(([, , wait]) => Number.isInteger(wait) && wait >= 0 && wait < 250), "each step's picture painted, its wait in ms");
  say(scrolled.steps.at(-1)[2] === null, `the step left for cine keeps no wait, cine's paint of its frame not its picture: ${JSON.stringify(scrolled.steps.at(-1))}`);
  say(scrolled.from === "team" && scrolled.stepsLeftOut === 0, "from the team, no step left out");
  say(await leave(tab, scrolled.visit) && keptReport(scrolled.visit)?.from === "team", `and kept, marked the team's: visit ${scrolled.visit}`);
} else {
  let tab = await fresh("/");
  await link(tab).waitFor();
  await sleep(1000);
  const box = tab.locator('#extras input[name="telemetry"]');
  say((await box.isVisible()) === kept, kept ? "the list offers telemetry" : "the list offers no telemetry");
  if (kept) {
    await box.check();
    await Promise.all([tab.waitForURL(/[?&]series=/), link(tab).click()]);
    await pictured(tab);
    await sleep(1500);
    say((await tab.locator("#sending").isVisible()) && (await tab.locator("#sending input").isChecked()), "opened from the list ticked: the viewer's box shows it sends");
    const visit = await visitOf(tab);
    say(await leave(tab, visit), `the list's telemetry, the tab hidden: visit ${visit} kept`);
    say(keptReport(visit)?.from === "user", "and kept as a user's");

    tab = await fresh(`/?series=${a.series}`);
    await pictured(tab);
    await tab.locator("#ask").waitFor({ timeout: 10_000 });
    await tab.click("#ask-send");
    const sent = await visitOf(tab);
    say(await leave(tab, sent), `the viewer's Send, the tab hidden: visit ${sent} kept`);

    // The host's answer held past a hide the page is told of; its sends answered here, so the receiver's rate limits are not spent.
    const posted = [];
    let answer;
    const answered = new Promise((r) => (answer = r));
    tab = await fresh(`/?series=${a.series}&telemetry=1`, {
      before: (c) => c.route("**/visit-report", (r) => (r.request().method() === "GET"
        ? answered.then(() => r.fulfill({ status: 204 }).catch(() => {}))
        : (posted.push(JSON.parse(r.request().postData())), r.fulfill({ status: 204 })))),
    });
    await pictured(tab);
    await sleep(1500);
    const before = posted.length;
    await tab.evaluate(() => {
      Object.defineProperty(document, "visibilityState", { get: () => "hidden" });
      document.dispatchEvent(new Event("visibilitychange"));
    });
    for (let i = 0; i < 50 && posted.length === before; i++) await sleep(100);
    say(posted.length === before + 1 && posted.at(-1).by === "address", `?telemetry=1 hidden before the host answered whether it keeps reports: sent at the hide (${before} sends before it)`);
    answer();
    await tab.context().close();
  } else {
    await tab.context().close();
    tab = await fresh(`/?series=${a.series}`);
    await pictured(tab);
    await sleep(2000);
    say(!(await tab.locator("#ask").isVisible()) && !(await tab.locator("#sending").isVisible()), "the viewer neither asks nor shows a box");
    await tab.context().close();

    tab = await fresh(`/?series=${a.series}&telemetry=1`);
    await pictured(tab);
    await sleep(2000);
    say(await tab.locator("#telemetry").isVisible(), "?telemetry=1 by hand: the live panel shows");
    say(!(await tab.locator("#sending").isVisible()), "and no box claims it sends");
    const visit = await visitOf(tab);
    say(!(await leave(tab, visit)), `and no line is kept for visit ${visit}`);
  }
}
await browser.close();
console.log(failures.length ? `telemetry check: ${failures.length} failing` : "telemetry check: ok");
process.exit(failures.length ? 1 : 0);
