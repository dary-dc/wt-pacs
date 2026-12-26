/**
 * The page's breaks in headless Chromium on one Linux host, beside docs/client/evidence/breaks-by-cause.md §2: the server stopped while
 * the reader steps, offline then online, hidden then back, the server restarted. `--server-pid FILE` holds the server's pid and
 * `--restart CMD` starts it again; `--only-restart` runs the last alone, on a fresh session.
 *
 *   NODE_PATH=$(npm root -g) node lab/visit-report/breaks.mjs --url http://127.0.0.1:8765/ --spki "$SPKI" --server-pid run/server.pid --restart 'bash serve.sh'
 */
import { execSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { parseArgs } from "node:util";

const { values: a } = parseArgs({ options: { url: { type: "string" }, spki: { type: "string" }, "server-pid": { type: "string" }, restart: { type: "string" }, "only-restart": { type: "boolean" } } });
const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ args: [`--ignore-certificate-errors-spki-list=${a.spki}`] });
const context = await browser.newContext();
const tab = await context.newPage();
tab.on("pageerror", (e) => console.log(`page error: ${e.message}`));
const t0 = Date.now();
const log = (what) => console.log(`${((Date.now() - t0) / 1000).toFixed(2)}s ${what}`);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const signal = (name) => execSync(`kill -${name} ${readFileSync(a["server-pid"], "utf8").trim()}`);
async function stepping(ms) {
  for (const end = Date.now() + ms; Date.now() < end; await sleep(500)) await tab.keyboard.press("ArrowRight");
}

await tab.goto(new URL("?preset=on-demand", a.url).href);
await tab.waitForFunction(() => /first picture/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
await sleep(2000);
log("first picture, the session open");
if (!a["only-restart"]) {
  signal("STOP");
  log("server stopped");
  await stepping(6000);
  signal("CONT");
  log("server continued");
  await stepping(4000);
  await context.setOffline(true);
  log("offline");
  await sleep(1500);
  await context.setOffline(false);
  log("online");
  await stepping(4000);
  await tab.evaluate(() => {
    let state = "hidden";
    Object.defineProperty(document, "visibilityState", { get: () => state, configurable: true });
    document.dispatchEvent(new Event("visibilitychange"));
    setTimeout(() => ((state = "visible"), document.dispatchEvent(new Event("visibilitychange"))), 1200);
  });
  await sleep(2000);
  log("hidden 1.2 s, back");
}
await stepping(1000);
signal("TERM");
log("server terminated");
await sleep(300);
execSync(a.restart);
log("server started");
await stepping(a["only-restart"] ? 8000 : 5000);
// The report as the page's button saves it, caught before the download, as lab/redial-after-drop/drive.py's REPORT.
const caught = await tab.evaluate(() => new Promise((done) => {
  URL.createObjectURL = (blob) => (blob.text().then((text) => done({ at: Date.now(), text })), "about:blank");
  HTMLAnchorElement.prototype.click = () => {};
  document.getElementById("report").click();
}));
const report = JSON.parse(caught.text);
const opened = caught.at - report.openMs;
for (const [ms, cause, detail, owed, wait] of report.breaks) console.log(`break at ${((opened + ms - t0) / 1000).toFixed(2)}s: ${cause} ${detail} owed=${owed} wait=${wait}`);
console.log(`schema ${report.schema}, breaksLeftOut ${report.breaksLeftOut}, client ${report.series.client}, errors ${JSON.stringify(report.errors)}`);
await browser.close();
