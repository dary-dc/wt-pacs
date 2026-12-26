// First picture and fill of one arm's client, cold then reopen on one fresh profile, no probe and no profiler: the
// viewer's own status line. Run from the arm's work tree (its client is what dev-server.py serves).
//   NODE_PATH=$(npm root -g) node lab/painter-start/time.mjs --series ct.sbnd --arm parent --round 0 --out rows.jsonl
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { parseArgs } from "node:util";

const ROOT = process.cwd();
const { values: a } = parseArgs({ options: { series: { type: "string" }, arm: { type: "string" }, round: { type: "string" }, out: { type: "string" } } });
const T = mkdtempSync(path.join(tmpdir(), "painter-start-time-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const started = (child, stream, re) => new Promise((resolve, reject) => {
  let out = "";
  child[stream].on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});
async function freeUdpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}
function metadataOf(sbnd) {
  const b = readFileSync(sbnd);
  return JSON.parse(b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)).toString());
}
// As lab/waste-client/count.mjs serves the series (claude/waste-client 8a5abc31b).
async function host(sbnd) {
  const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
  const port = await freeUdpPort();
  const server = spawn(path.resolve(process.env.CARGO_TARGET_DIR || "target", "release/series-server"), ["--port", String(port), "--bind", "127.0.0.1",
    "--series", sbnd, "--cert-pem", cert, "--key-pem", key, "--max-sessions-per-address", "64"], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, "stdout", /transport=/);
  writeFileSync(`${T}/meta.json`, JSON.stringify(metadataOf(sbnd)));
  writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${T}/meta.json`, "--transport", `${T}/transport.json`],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, p] = await started(http, "stdout", /port=(\d+)/);
  return `http://127.0.0.1:${p}/`;
}

const url = await host(a.series);
const playwright = createRequire(import.meta.url)("playwright");
const profile = mkdtempSync(path.join(T, "profile-"));
const context = await playwright.chromium.launchPersistentContext(profile, { headless: true, args: ["--enable-features=SharedArrayBuffer"] });
for (const label of ["cold", "reopen"]) {
  const tab = await context.newPage();
  await tab.goto(url);
  const status = () => tab.evaluate(() => document.getElementById("status").textContent);
  await tab.waitForFunction(() => /fill \d+ ms/.test(document.getElementById("status").textContent), null, { timeout: 180_000 });
  const s = await status();
  const row = { arm: a.arm, round: Number(a.round), label, firstPictureMs: Number(/first picture (\d+) ms/.exec(s)?.[1]), fillMs: Number(/fill (\d+) ms/.exec(s)[1]) };
  appendFileSync(a.out, `${JSON.stringify(row)}\n`);
  console.log(JSON.stringify(row));
  await sleep(5000);
  await tab.close();
}
await context.close();
process.exit(0);
