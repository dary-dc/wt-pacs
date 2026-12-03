// SEVERAL-SERIES-SETS-REVIEW: every series scripts/demo-series.sh made in DIR, laid out by scripts/series-root.sh under one
// `series-server --root`, served by `dev-server.py --series-dir`, listed at `/` and opened at `/?series=<id>&fill=0` in headless
// Chromium: its first frame received, the frame count its metadata names, no error. Run from the repository's root.
//   NODE_PATH=$(npm root -g) node open-every-id.mjs DIR
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = process.cwd();
const DIR = path.resolve(process.argv[2]);
const T = mkdtempSync(path.join(tmpdir(), "open-every-id-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});
const s = createSocket("udp4");
await new Promise((r) => s.bind(0, "127.0.0.1", r));
const udp = s.address().port;
await new Promise((r) => s.close(r));
const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
execFileSync("sh", [path.join(ROOT, "scripts/series-root.sh"), DIR, `${T}/out`, `https://127.0.0.1:${udp}/`, hash], { stdio: "inherit" });
const ids = JSON.parse(readFileSync(`${T}/out/index.json`, "utf8"));
const server = spawn(path.join(ROOT, "target/release/series-server"),
  ["--port", String(udp), "--bind", "127.0.0.1", "--root", `${T}/out/root`, "--cert-pem", cert, "--key-pem", key], { stdio: ["ignore", "pipe", "inherit"] });
children.push(server);
await started(server, /transport=/);
const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--series-dir", `${T}/out`], { stdio: ["ignore", "pipe", "inherit"] });
children.push(http);
const [, port] = await started(http, /port=(\d+)/);
const base = `http://127.0.0.1:${port}/`;

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const context = await browser.newContext();
const failures = [];
const list = await context.newPage();
await list.goto(base);
await list.waitForSelector("#series a", { timeout: 10_000 }).catch(() => {});
const links = await list.$$eval("#series a", (as) => as.map((a) => a.getAttribute("href")));
const missing = ids.filter((id) => !links.includes(`/?series=${id}`));
if (missing.length) failures.push(`/ does not link ${missing.join(", ")}`);
console.log(`index.json: ${ids.length} ids; / links ${links.length}`);
for (const id of ids) {
  const n = JSON.parse(readFileSync(`${T}/out/${id}/metadata.json`, "utf8")).frameCount;
  const tab = await context.newPage();
  const errors = [];
  tab.on("pageerror", (e) => errors.push(e.message));
  const t = Date.now();
  await tab.goto(`${base}?series=${id}&fill=0`);
  const ok = await tab.waitForFunction(() => /received [1-9]|error|refused/.test(document.getElementById("status").textContent), null, { timeout: 60_000 })
    .then(() => true, () => false);
  const status = await tab.textContent("#status");
  const good = ok && new RegExp(`frame \\d+ of ${n}\\b`).test(status) && /received [1-9]/.test(status) && !/error|refused/.test(status) && !errors.length;
  if (!good) failures.push(`${id}: ${status} ${errors.join("; ")}`);
  console.log(`${good ? "ok  " : "FAIL"} ${id.padEnd(22)} ${String(Date.now() - t).padStart(6)} ms  ${status}`);
  await tab.close();
}
await browser.close();
console.log(failures.length ? `FAILED: ${failures.join(" | ")}` : `every id of ${DIR} listed at / and opened by ?series= from one --root server`);
process.exit(failures.length ? 1 : 0);
