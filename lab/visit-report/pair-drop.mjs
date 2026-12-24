/**
 * An optimal-quality pair's breaks in headless Chromium, beside docs/client/evidence/breaks-by-cause.md §7: lossless pressed, both
 * servers stopped while the reader steps and presses lossless again, then continued; prints the report's breaks.
 *
 *   NODE_PATH=$(npm root -g) node lab/visit-report/pair-drop.mjs --url http://127.0.0.1:8765/ --spki "$SPKI" --pids "view.pid exact.pid"
 */
import { execSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { parseArgs } from "node:util";

const { values: a } = parseArgs({ options: { url: { type: "string" }, spki: { type: "string" }, pids: { type: "string" } } });
const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ args: [`--ignore-certificate-errors-spki-list=${a.spki}`] });
const tab = await (await browser.newContext()).newPage();
tab.on("pageerror", (e) => console.log(`page error: ${e.message}`));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const signal = (name) => a.pids.split(" ").forEach((f) => execSync(`kill -${name} ${readFileSync(f, "utf8").trim()}`));
const quality = () => tab.evaluate(() => document.getElementById("quality").textContent);

await tab.goto(new URL("?preset=on-demand", a.url).href);
await tab.waitForFunction(() => /^frame 1 of/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
await tab.waitForFunction(() => !document.getElementById("lossless").hidden, null, { timeout: 30_000 });
await tab.click("#lossless");
await sleep(2000);
console.log(`before the stop: ${await quality()}`);
signal("STOP");
for (const end = Date.now() + 8000; Date.now() < end; await sleep(500)) await tab.keyboard.press("ArrowRight");
await tab.click("#lossless");
await sleep(8000);
signal("CONT");
await sleep(8000);
console.log(`after: ${await quality()}`);
const text = await tab.evaluate(() => new Promise((done) => {
  URL.createObjectURL = (blob) => (blob.text().then(done), "about:blank");
  HTMLAnchorElement.prototype.click = () => {};
  document.getElementById("report").click();
}));
const { breaks, breaksLeftOut } = JSON.parse(text);
console.log(`breaks: ${JSON.stringify(breaks)}, left out ${breaksLeftOut}`);
await browser.close();
