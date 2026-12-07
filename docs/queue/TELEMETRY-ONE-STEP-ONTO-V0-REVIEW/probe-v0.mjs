// Telemetry from the user's choice or the address to the line the host keeps, through the deploy's nginx template and the
// viewer in headless Chromium; then the receiving end abused. Needs nginx on PATH and series-server built.
//   NODE_PATH=$(npm root -g) node lab/visit-report/check.mjs     docs/adr/telemetry-in-production.md §8
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { request } from "node:http";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const BIN = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release");
const PAGE = "http://127.0.0.1:8765/";
const T = mkdtempSync(path.join(tmpdir(), "visit-report-"));
const children = [];
process.on("exit", () => {
  // nginx's workers outlive a killed master and keep the port.
  for (const c of children) c.kill(c.nginx ? "SIGTERM" : "SIGKILL");
  rmSync(T, { recursive: true, force: true });
});
const failures = [];
const say = (ok, why) => (ok ? console.log(`ok: ${why}`) : (failures.push(why), console.log(`FAIL: ${why}`)));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const log = () => (existsSync(`${T}/reports/visits.log`) ? readFileSync(`${T}/reports/visits.log`, "utf8").split("\n").filter(Boolean) : []);

/** A series of `n` copies of the contract's grey frame, packed. */
function series(n) {
  mkdirSync(`${T}/frames`);
  const d = readFileSync(`${ROOT}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
  for (let i = 0; i < n; i++) execFileSync("cp", [`${ROOT}/client/contract/frames/grey-16.j2c`, `${T}/frames/${String(i).padStart(3, "0")}.htj2k`]);
  const meta = { frameCount: n, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT", window: { center: [30000], width: [60000], function: "LINEAR" },
    digests: { algorithm: "xxh3-64", frames: Array(n).fill(d) } };
  mkdirSync(`${T}/studies`);
  writeFileSync(`${T}/studies/grey.metadata.json`, JSON.stringify(meta));
  execFileSync(`${BIN}/pack-series`, ["--metadata", `${T}/studies/grey.metadata.json`, "--frames", `${T}/frames`, "--output", `${T}/grey.sbnd`]);
}

async function serve() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/key.pem`, "-out", `${T}/cert.pem`,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${T}/cert.pem`, "-outform", "DER"]) })
    .toString().split(" ")[0];
  const server = spawn(`${BIN}/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--series", `${T}/grey.sbnd`, "--cert-pem", `${T}/cert.pem`,
    "--key-pem", `${T}/key.pem`], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await new Promise((resolve) => server.stdout.on("data", (d) => /transport=/.test(d) && resolve()));
  execFileSync("bash", [`${ROOT}/deploy/web-files.sh`, `${T}/srv`]);
  // The image copies the built client bundles beside web-files.sh's list: deploy/Containerfile.
  mkdirSync(`${T}/srv/client/transport/ts`);
  execFileSync("cp", ["-r", `${ROOT}/client/transport/ts/dist`, `${T}/srv/client/transport/ts/dist`]);
  mkdirSync(`${T}/srv/wt`);
  writeFileSync(`${T}/srv/wt/dev-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
  return { wt: `https://127.0.0.1:${port}/`, hash };
}

/** The template rendered as deploy/nginx/entrypoint.sh renders it, its container paths moved under T, and nginx started on it. */
async function nginx(offer, wt) {
  for (const c of children.filter((c) => c.nginx && c.exitCode === null)) await new Promise((r) => (c.once("exit", r), c.kill("SIGTERM")));
  const vars = { SERIES: "grey", EXACT_SERIES: "", HTTP_LISTEN: "8765", TLS_LISTEN: "", WT_ORIGINS: `${wt} ${wt.replace("https:", "wss:")}`,
    VISIT_REPORT: offer ? readFileSync(`${ROOT}/deploy/nginx/visit-report.conf`, "utf8") : "" };
  const conf = readFileSync(`${ROOT}/deploy/nginx/wt-pacs.conf.template`, "utf8").replace(/\$\{(\w+)\}/g, (m, k) => vars[k] ?? m)
    .replaceAll("/srv/wt-pacs", `${T}/srv`).replaceAll("/studies/", `${T}/studies/`).replaceAll("/reports/", `${T}/reports/`);
  mkdirSync(`${T}/reports`, { recursive: true });
  mkdirSync(`${T}/tmp`, { recursive: true });
  writeFileSync(`${T}/default.conf`, conf);
  // The image's http block logs every request with its address; the report's location must not.
  writeFileSync(`${T}/nginx.conf`, `user root; worker_processes 1; pid ${T}/nginx.pid; error_log ${T}/error.log;
events {}
http { access_log ${T}/access.log combined; client_body_temp_path ${T}/tmp; proxy_temp_path ${T}/tmp; include ${T}/default.conf; }\n`);
  const n = spawn("nginx", ["-p", T, "-e", `${T}/error.log`, "-c", `${T}/nginx.conf`, "-g", "daemon off;"], { stdio: "inherit" });
  n.nginx = true;
  children.push(n);
  for (let i = 0; i < 50; i++) {
    if (await fetch(PAGE).then(() => true, () => false)) return;
    await sleep(100);
  }
  throw new Error("nginx did not answer");
}

const visible = (tab, sel) => tab.locator(sel).isVisible();

async function open(context, query = "") {
  const tab = await context.newPage();
  tab.on("pageerror", (e) => say(false, `page error: ${e.message}`));
  await tab.goto(`${PAGE}${query}`);
  await tab.waitForFunction(() => /first picture/.test(document.getElementById("status").textContent), null, { timeout: 60000 });
  await sleep(1500);
  return tab;
}

/** Leaves the page, which hides it: the report, if sent, is sent now. */
async function leave(tab, expected) {
  await tab.goto("about:blank");
  for (let i = 0; i < 50 && log().length < expected; i++) await sleep(100);
  await sleep(500);
  await tab.close();
}

const N = Number(process.env.N || 24);
series(N);
const { wt, hash } = await serve();
await nginx(true, wt);
const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
const context = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1, acceptDownloads: true });

// TELEMETRY-ONE-STEP-REVIEW's probe, re-aimed by its fix's review: a kept choice against the send at the fill, and the address beside a kept no.
async function keptVisit(kept, query, label) {
  const ctx = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });
  await ctx.addInitScript((v) => { try { localStorage.setItem("wt-pacs.telemetry", v); } catch {} }, kept);
  const before = log().length;
  const t = await open(ctx, query);
  await sleep(Number(process.env.WAIT || 3000));
  const visibleLines = log().length - before;
  const r = await t.evaluate(() => document.getElementById("status").textContent);
  await leave(t, before + visibleLines + 1);
  const total = log().length - before;
  const last = total ? JSON.parse(JSON.parse(log().at(-1)).report) : null;
  console.log(`${label}: kept ${kept}, address "${query}": ${visibleLines} line(s) while visible (fill sends), ${total} in all; last by=${last?.by} sent=${last?.sent} fillMs=${last?.fillMs}; status "${r}"`);
  await ctx.close();
  await sleep(25000); // the receiver keeps 6 lines a minute
}
// TELEMETRY-ONE-STEP-FIX-REVIEW: a kept Send, N frames, after the fix: one line while visible, two in all, never a second fill send.
for (let round = 1; round <= Number(process.env.ROUNDS || 4); round++) await keptVisit("send", "", `F${N}.${round}`);
await browser.close();
process.exit(0);
