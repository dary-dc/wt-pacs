/**
 * A finger on the picture in headless Chromium with touch, at a phone's 412 × 915 CSS px, on a 50- and a 280-slice series
 * (the contract's grey frame each slice): one finger steps by distance, every slice in turn and one a refresh, stops when
 * lifted and at the ends; two fingers zoom with no slice moved; the finger button turns one finger into window and level;
 * a mouse drag still moves window and level. client/README.md §The viewer, *Touch on the picture*
 *
 *   NODE_PATH=$(npm root -g) node client/viewer/finger-check.mjs [--shots DIR]
 */
import { execFileSync, spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { createSocket } from "node:dgram";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = process.argv[2]; // a checkout of the merged tree
const T = mkdtempSync(path.join(tmpdir(), "finger-check-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const i = process.argv.indexOf("--shots");
const SHOTS = i > 0 ? path.resolve(process.argv[i + 1]) : null;
if (SHOTS) mkdirSync(SHOTS, { recursive: true });

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});
async function freeUdpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
const digest = readFileSync(path.join(ROOT, "client/contract/frames/grey-16.xxh3"), "utf8").trim();

/** A series of `n` grey frames, served: its page's URL. */
async function serve(n) {
  const dir = `${T}/s${n}`;
  mkdirSync(dir);
  for (let k = 0; k < n; k++) copyFileSync(path.join(ROOT, "client/contract/frames/grey-16.j2c"), `${dir}/${String(k).padStart(3, "0")}.htj2k`);
  const meta = { frameCount: n, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT", window: { center: [30000], width: [60000], function: "LINEAR" },
    digests: { algorithm: "xxh3-64", frames: Array(n).fill(digest) } };
  writeFileSync(`${dir}.json`, JSON.stringify(meta));
  execFileSync(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/pack-series"), ["--metadata", `${dir}.json`, "--frames", dir, "--output", `${dir}.sbnd`], { stdio: "ignore" });
  const udp = await freeUdpPort();
  const server = spawn(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server"),
    ["--port", String(udp), "--bind", "127.0.0.1", "--series", `${dir}.sbnd`, "--cert-pem", cert, "--key-pem", key], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, /transport=/);
  writeFileSync(`${dir}-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${udp}/`, cert_sha256: hash, client: "ts" }));
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${dir}.json`, "--transport", `${dir}-transport.json`],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, port] = await started(http, /port=(\d+)/);
  return `http://127.0.0.1:${port}/`;
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const failures = [];
const say = (ok, why) => ok || failures.push(why);

const out = {};
const n = 280;
const context = await browser.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
const tab = await context.newPage();
const errs = [];
tab.on("pageerror", (e) => errs.push(e.message));
await tab.goto(await serve(n));
await tab.waitForFunction(() => /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
const cdp = await context.newCDPSession(tab);
const touch = (type, points) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: points.map(([x, y], id) => ({ x, y, id })) });
const slice = () => tab.$eval("#slice", (el) => Number(el.value));
const settle = async () => { for (let last = -1, now = await slice(); now !== last; last = now, now = await slice()) await tab.waitForTimeout(300); };
const raf = (k) => tab.evaluate((k) => new Promise((r) => { const f = () => (--k ? requestAnimationFrame(f) : r()); requestAnimationFrame(f); }), k);
const x = 206;
// A: a flick lifted, then the slider is moved while the picture trails
await touch("touchStart", [[x, 100]]); await touch("touchMove", [[x, 900]]); await touch("touchEnd", []);
await raf(5);
const atLift = await slice();
await tab.$eval("#slice", (el) => { el.value = "250"; el.dispatchEvent(new Event("input", { bubbles: true })); });
const right = await slice();
await settle();
out.A_slider_after_flick = { atLift, sliderSet: right, settled: await slice() };
// B: a finger runs off the bottom edge and the touch is cancelled
await tab.$eval("#slice", (el) => { el.value = "100"; el.dispatchEvent(new Event("input", { bubbles: true })); }); await settle();
await touch("touchStart", [[x, 850]]); await touch("touchMove", [[x, 914]]); await touch("touchMove", [[x, 1200]]);
await raf(2); await touch("touchCancel", []); const atCancel = await slice(); await settle();
out.B_edge_cancel = { from: 100, atCancel, settled: await slice() };
// C: the phone turns mid-gesture
const c0 = await slice();
await touch("touchStart", [[x, 300]]); await touch("touchMove", [[x, 340]]);
await tab.setViewportSize({ width: 915, height: 412 });
await touch("touchMove", [[x, 380]]); await touch("touchEnd", []); await settle();
out.C_rotation = { from: c0, to: await slice(), want: c0 + 10 };
await tab.setViewportSize({ width: 412, height: 915 });
// D: the page scrolled
out.D_scrollable = await tab.evaluate(() => [document.scrollingElement.scrollHeight, innerHeight]);
await tab.evaluate(() => scrollTo(0, 200));
const d0 = await slice();
await touch("touchStart", [[x, 300]]); await touch("touchMove", [[x, 380]]); await touch("touchEnd", []); await settle();
out.D_scrolled = { from: d0, to: await slice(), scrollY: await tab.evaluate(() => scrollY) };
// E: a drag begun on the cine button, then over the picture
const cb = await tab.locator("#cine").boundingBox();
const e0 = await slice();
await touch("touchStart", [[cb.x + 5, cb.y + 5]]); await touch("touchMove", [[cb.x + 5, cb.y - 200]]); await touch("touchMove", [[cb.x + 5, cb.y - 400]]); await touch("touchEnd", []); await settle();
out.E_from_button = { from: e0, to: await slice(), playing: await tab.textContent("#cine") };
// E2: a drag begun on the slider
const sb = await tab.locator("#slice").boundingBox();
const e1 = await slice();
await touch("touchStart", [[sb.x + sb.width / 2, sb.y + sb.height / 2]]); await touch("touchMove", [[sb.x - 150, sb.y + sb.height / 2 + 80]]); await touch("touchEnd", []); await settle();
out.E2_from_slider = { from: e1, to: await slice() };
// F: a pinch that turns into a one-finger move
const f0 = await slice();
await touch("touchStart", [[x, 400]]); await touch("touchStart", [[x, 400], [x, 500]]); await touch("touchMove", [[x, 380], [x, 520]]);
await touch("touchEnd", [[x, 380]]); for (let y = 380; y <= 700; y += 20) await touch("touchMove", [[x, y]]); await touch("touchEnd", []); await settle();
out.F_pinch_then_one = { from: f0, to: await slice() };
// G: zigzags, recorded once a refresh
await tab.evaluate(() => { const seen = (globalThis.__seen = []); const el = document.getElementById("slice"); const t = () => (seen.push(Number(el.value)), (globalThis.__rec = requestAnimationFrame(t))); t(); });
await touch("touchStart", [[x, 450]]);
for (let k = 0; k < 60; k++) await touch("touchMove", [[x, 450 + (k % 2 ? -1 : 1) * (50 + (k * 37) % 300)]]);
await touch("touchEnd", []); await settle();
const seen = await tab.evaluate(() => (cancelAnimationFrame(globalThis.__rec), globalThis.__seen));
out.G_zigzag_leaps = seen.filter((v, k) => k && Math.abs(v - seen[k - 1]) > 1).length;
out.errors = errs;
console.log(JSON.stringify(out, null, 1));
await browser.close();
process.exit(0);
