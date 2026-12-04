// The viewer's page check: a series served, the page opened with ?check=1, and anything short of a complete,
// exact, drawn page failed by name. client/README.md §The viewer
//
//   NODE_PATH=$(npm root -g) node client/viewer/check.mjs --series X.sbnd --decoder htj2k [--pair Y.sbnd --pair-decoder D]
//     [--engine chromium|firefox] [--cine] [--fill 0] [--window v0] [--client ts|wasm] [--opts JSON] [--tabs] [--metrics] [--strip] [--phones]
//   --tabs: the downloader's cache across tabs, Chromium only: a second tab beside the first, a reopen, a corrupted entry,
//     and a reopen on demand whose `?strip=1` shows the frames not asked as kept
//   ... --url https://host/[?series=ID][&client=ws] --decoder htj2k [--client C]   (Chromium alone: a host already running, such as the deploy image, whose transport
//     file or `?client=` names C; no request log, so no code check)
//   --visit-report keep|send: the host offers visit reports, the user's choice already made; none: neither (lab/visit-report/fill.sh)
//   ... --url http://host/ --fill 0 --restart CMD   (CMD restarts the host's server and prints its `transport=` line)
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ENGINE = arg("--engine", "chromium");
const CLIENT = arg("--client", "ts");
const METRICS = process.argv.includes("--metrics");
const STRIP = process.argv.includes("--strip");
const REPORTS = process.argv.includes("--reports");
const CLIENTS = {
  ts: ["/client/transport/ts/dist/session.js"],
  ws: [],
  wasm: ["/client/transport/wasm/session-adapter.js", "/client/transport/wasm/pkg/transport_wasm.js", "/client/transport/wasm/pkg/transport_wasm_bg.wasm"],
};
const T = mkdtempSync(path.join(tmpdir(), "viewer-check-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const failures = [];
const fail = (why) => failures.push(why);

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

/** A UDP port nothing holds, for the server's QUIC endpoint. */
async function freeUdpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

/** The bundle's own metadata, which the page reads at /series/metadata. */
function metadataOf(sbnd) {
  const b = readFileSync(sbnd);
  return JSON.parse(b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)).toString());
}

/** A series served: the server on a fresh cert, the static host told its metadata and transport, every request logged. */
async function host(sbnd, name) {
  const key = `${T}/${name}-key.pem`;
  const cert = `${T}/${name}-cert.pem`;
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) })
    .toString().split(" ")[0];
  const port = await freeUdpPort();
  const server = spawn(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server"), ["--port", String(port), "--bind", "127.0.0.1", "--series", sbnd,
    "--cert-pem", cert, "--key-pem", key], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, /transport=/);
  writeFileSync(`${T}/${name}.json`, JSON.stringify(metadataOf(sbnd)));
  writeFileSync(`${T}/${name}-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: CLIENT }));
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${T}/${name}.json`,
    "--transport", `${T}/${name}-transport.json`, "--log-requests", ...(REPORTS ? ["--visit-reports", `${T}/visits.log`] : [])], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, p] = await started(http, /port=(\d+)/);
  const requests = [];
  // A chunk can end inside a line: only whole lines are read.
  let partial = "";
  http.stdout.on("data", (d) => {
    const lines = (partial + d).split("\n");
    partial = lines.pop();
    requests.push(...lines.filter((l) => l.startsWith("GET ")));
  });
  return { url: `http://127.0.0.1:${p}/`, requests, key: `https://127.0.0.1:${port}/` };
}

/** `url` with the check's parameters added to its own, such as a host's `?series=<id>`. */
const pageOf = (url) => {
  const page = new URL(url);
  for (const [k, v] of Object.entries({ check: process.argv.includes("--cine") ? "cine" : "1",
    ...(arg("--fill") && { fill: arg("--fill") }), ...(arg("--window") && { window: arg("--window") }), ...(arg("--opts") && { opts: arg("--opts") }), ...(METRICS && { metrics: "1" }), ...(STRIP && { strip: "1" }) })) page.searchParams.set(k, v);
  return page.href;
};
const noResult = () => new Promise((resolve) => setTimeout(() => resolve({ error: "no result in 300 s" }), 300000).unref());



// ---- PHONE-SCREEN-BUILD-REVIEW: a tap on the picture where a control will appear: does it press the control?
const series = path.resolve(arg("--series"));
const { url } = await host(series, "series");
const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
for (const [w, h] of [[412, 915], [915, 412]]) for (const id of ["cine", "full", "finger", "report"]) {
  const context = await browser.newContext({ viewport: { width: w, height: h }, hasTouch: true, isMobile: true, acceptDownloads: true });
  await context.addInitScript(() => localStorage.setItem("wt-pacs.visit-report", "keep"));
  const tab = await context.newPage();
  await tab.goto(url);
  await tab.waitForFunction(() => /^frame \d+ of \d+/.test(document.getElementById("status").textContent), null, { timeout: 30000 });
  const cdp = await context.newCDPSession(tab);
  const touch = (type, pts) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: pts.map(([x, y], i) => ({ x, y, id: i })) });
  const tapAt = async (x, y) => { await touch("touchStart", [[x, y]]); await tab.waitForTimeout(40); await touch("touchEnd", []); await tab.waitForTimeout(400); };
  const state = () => tab.evaluate(() => ({ cine: document.getElementById("cine").textContent, fs: Boolean(document.fullscreenElement), finger: document.getElementById("finger").textContent, shown: getComputedStyle(document.getElementById("bar")).display !== "none" }));
  await tab.waitForTimeout(1500);
  for (let i = 0; i < 3 && !(await state()).shown; i++) await tapAt(w / 3, h / 3);
  const b = await tab.evaluate((i) => JSON.parse(JSON.stringify(document.getElementById(i).getBoundingClientRect())), id);
  for (let i = 0; i < 3 && (await state()).shown; i++) await tapAt(w / 3, h / 3);
  const before = await state();
  let downloaded = false;
  tab.on("download", () => (downloaded = true));
  await tapAt(Math.round(b.left + b.width / 2), Math.round(b.top + b.height / 2));
  const after = await state();
  const pressed = id === "report" ? downloaded : JSON.stringify({ ...before, shown: 0 }) !== JSON.stringify({ ...after, shown: 0 });
  console.log(`${w}x${h} a tap on the hidden panel's ${id}: panel ${before.shown ? "shown" : "hidden"} before, ${after.shown ? "shown" : "hidden"} after; ${id} pressed: ${pressed}`);
  await context.close();
}
await browser.close(); process.exit(0);
