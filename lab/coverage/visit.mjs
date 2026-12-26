/**
 * A reader's visit to the product's page, on every series of STUDIES, the server started as the deploy starts it with
 * EVERY_SERIES (`--root`, `--websocket`, client ts). What each step does: docs/what-the-product-runs.md §Pre-registered.
 *
 *   node lab/coverage/visit.mjs STUDIES    STUDIES as scripts/demo-series.sh writes it; prints one line a step
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { mkdtempSync, readdirSync, rmSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const STUDIES = path.resolve(process.argv[2]);
const T = mkdtempSync(path.join(tmpdir(), "visit-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const sh = (cmd, args, input) => execFileSync(cmd, args, { input }).toString().trim();
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const say = (...a) => console.log(...a);

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});
const udp = await new Promise((resolve) => { const s = createSocket("udp4"); s.bind(0, "127.0.0.1", () => { const { port } = s.address(); s.close(() => resolve(port)); }); });

const key = `${T}/key.pem`;
const cert = `${T}/cert.pem`;
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert, "-days", "10", "-nodes",
  "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = sh("openssl", ["dgst", "-sha256", "-r"], execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"])).split(" ")[0];
const spki = execFileSync("openssl", ["dgst", "-sha256", "-binary"], { input: execFileSync("openssl", ["pkey", "-pubin", "-outform", "DER"], { input: sh("openssl", ["x509", "-in", cert, "-pubkey", "-noout"]) }) }).toString("base64");
execFileSync("sh", [path.join(ROOT, "scripts/series-root.sh"), STUDIES, `${T}/out`, `https://127.0.0.1:${udp}/`, hash, "ts", `wss://127.0.0.1:${udp}`]);

const serverBin = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server");
async function startServer() {
  const s = spawn(serverBin, ["--port", String(udp), "--bind", "127.0.0.1", "--root", `${T}/out/root`, "--cert-pem", cert, "--key-pem", key, "--websocket"],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(s);
  await started(s, /transport=/);
  return s;
}
let server = await startServer();
const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--series-dir", `${T}/out`], { stdio: ["ignore", "pipe", "inherit"] });
children.push(http);
const [, httpPort] = await started(http, /port=(\d+)/);
const BASE = `http://127.0.0.1:${httpPort}/`;

const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ args: [`--ignore-certificate-errors-spki-list=${spki}`] });
const statusOf = (tab) => tab.evaluate(() => document.getElementById("status")?.textContent ?? "");
const errors = [];
// Headless Chromium keeps every tab visible, so another tab in front is the event and the state it reports.
const seen = (state) => {
  for (const [k, v] of [["visibilityState", state], ["hidden", state === "hidden"]]) Object.defineProperty(document, k, { configurable: true, get: () => v });
  document.dispatchEvent(new Event("visibilitychange"));
};

async function open(url, init, before) {
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 } });
  if (before) await before(context);
  if (init) await context.addInitScript(init);
  const tab = await context.newPage();
  tab.on("pageerror", (e) => errors.push(`${url}: ${e.message}`));
  await tab.goto(url);
  await sleep(3000);
  return { context, tab };
}

async function read(tab) {
  const box = await tab.locator("canvas").first().boundingBox();
  await tab.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  for (let i = 0; i < 10; i++) { await tab.mouse.wheel(0, 120); await sleep(80); }
  for (let i = 0; i < 5; i++) { await tab.keyboard.press("ArrowUp"); await sleep(80); }
  await tab.locator("#slice").fill(await tab.locator("#slice").getAttribute("max") ?? "0");
  await sleep(500);
  await tab.locator("#slice").fill("10");
  await sleep(500);
  await tab.keyboard.press(" ");
  await sleep(2000);
  await tab.keyboard.press(" ");
  await tab.mouse.down(); await tab.mouse.move(box.x + box.width / 2 + 60, box.y + box.height / 2 + 40, { steps: 5 }); await tab.mouse.up();
  await tab.keyboard.down("Shift"); await tab.mouse.down(); await tab.mouse.move(box.x + 100, box.y + 100, { steps: 5 }); await tab.mouse.up(); await tab.keyboard.up("Shift");
  await tab.keyboard.down("Control"); await tab.mouse.wheel(0, -240); await tab.keyboard.up("Control");
  for (const k of ["r", "h", "v", "i", "0", "+", "-"]) { await tab.keyboard.press(k); await sleep(100); }
}

const ids = readdirSync(STUDIES).filter((f) => f.endsWith(".sbnd")).map((f) => f.slice(0, -5));
for (const id of ids) {
  const { context, tab } = await open(`${BASE}?series=${id}`);
  await read(tab);
  if (await tab.locator("#lossless").isVisible()) {
    await tab.keyboard.press("l"); await sleep(2000); await tab.keyboard.press("l"); await sleep(500);
    say(id, "lossless and back");
  }
  await tab.evaluate(seen, "hidden");
  await sleep(3000);
  await tab.evaluate(seen, "visible");
  await sleep(1000);
  say(id, "another tab in front and back (visibilitychange)");
  say(id, "read:", await statusOf(tab));
  await context.close();
}

const lossy = ids.find((id) => /-q\d+-g\d+/.test(id)) ?? ids[0];
{
  const { context, tab } = await open(`${BASE}?series=${lossy}`);
  server.kill("SIGKILL");
  await new Promise((r) => server.once("exit", r));
  await tab.keyboard.press("End");
  await sleep(3000);
  say(lossy, "server gone:", await statusOf(tab));
  server = await startServer();
  await sleep(5000);
  await tab.keyboard.press("Home");
  await sleep(2000);
  say(lossy, "server back:", await statusOf(tab));
  await context.close();
}
for (const id of ids) {
  const { context, tab } = await open(`${BASE}?series=${id}`, () => delete globalThis.WebTransport);
  await read(tab);
  say(id, "over the WebSocket:", await statusOf(tab));
  await context.close();
}
for (const id of ids) {
  const { context, tab } = await open(`${BASE}?series=${id}&preset=on-demand`);
  for (let i = 0; i < 12; i++) { await tab.keyboard.press("ArrowDown"); await sleep(150); }
  await tab.keyboard.press("End"); await sleep(500);
  say(id, "on demand:", await statusOf(tab));
  await context.close();
}
{
  const { context, tab } = await open(`${BASE}?series=${lossy}`, null, (c) => c.route("**/av1-webcodecs.js", (r) => r.abort()));
  await read(tab);
  say(lossy, "without WebCodecs:", await statusOf(tab));
  await context.close();
}
{
  const { context, tab } = await open(`${BASE}?series=no-such-series`);
  say("unknown series:", await statusOf(tab));
  await context.close();
}
await browser.close();
say("page errors:", errors.length ? errors.join(" | ") : "none");
process.exit(0);
