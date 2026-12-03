// Review check for LIST-ONE-ROW: every link of the list at / opened in headless Chromium, a family of each kind.
//   ROOT=<checkout> CARGO_TARGET_DIR=... NODE_PATH=$(npm root -g) node list-review.mjs
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = process.env.ROOT;
const T = mkdtempSync(path.join(tmpdir(), "list-review-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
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
const digest = readFileSync(path.join(ROOT, "client/contract/frames/grey-16.xxh3"), "utf8").trim();
const pack = path.resolve(process.env.CARGO_TARGET_DIR, "release/pack-series");
mkdirSync(`${T}/studies`);
const N = 4;
const base = (withDigests = true) => ({ frameCount: N, codec: "htj2k", width: 160, height: 160, bitsStored: 16, signed: false, photometric: "MONOCHROME2", modality: "OT",
  sourceFingerprint: "0123456789abcdef", window: { center: [30000], width: [60000], function: "LINEAR" },
  ...(withDigests ? { digests: { algorithm: "xxh3-64", frames: Array(N).fill(digest) } } : {}) });
function exact(id, m) {
  mkdirSync(`${T}/${id}`);
  for (let i = 0; i < N; i++) copyFileSync(path.join(ROOT, "client/contract/frames/grey-16.j2c"), `${T}/${id}/${String(i).padStart(3, "0")}.htj2k`);
  writeFileSync(`${T}/studies/${id}.metadata.json`, JSON.stringify(m));
  execFileSync(pack, ["--metadata", `${T}/studies/${id}.metadata.json`, "--frames", `${T}/${id}`, "--output", `${T}/studies/${id}.sbnd`], { stdio: "ignore" });
}
function view(id, of, g, lossy = { q: 8, g, depth: 16 }) {
  const { digests, ...m } = { ...base(), codec: "av1", lossy, exactSeries: of };
  writeFileSync(`${T}/studies/${id}.metadata.json`, JSON.stringify(m));
  copyFileSync(`${T}/studies/lone.sbnd`, `${T}/studies/${id}.sbnd`);
}
exact("lone", base());
exact("dbt", base());           // DBT kind: exact, level, two views
execFileSync("node", [path.join(ROOT, "scripts/level-series.mjs"), `${T}/dbt`, `${T}/studies/dbt.metadata.json`, `${T}/studies/dbt-level`, "--pack", pack], { stdio: "ignore" });
view("dbt-q8-g1", "dbt", 1); view("dbt-q8-g8", "dbt", 8);
exact("us", base());            // ultrasound kind: exact and one view, no level
view("us-q8-g8", "us", 8);
view("orph-q8-g8", "gone", 8);  // a view whose exact series is not served
view("bad", "lone", 0, { q: 8, g: 0, depth: 16 }); // malformed
exact("ref", base(false));      // an exact series without digests: its pair is refused by checkPair
view("ref-q8-g8", "ref", 8);

const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
const udp = await freeUdpPort();
execFileSync("sh", [path.join(ROOT, "scripts/series-root.sh"), `${T}/studies`, `${T}/out`, `https://127.0.0.1:${udp}/`, hash]);
const server = spawn(path.resolve(process.env.CARGO_TARGET_DIR, "release/series-server"),
  ["--port", String(udp), "--bind", "127.0.0.1", "--root", `${T}/out/root`, "--cert-pem", cert, "--key-pem", key], { stdio: ["ignore", "pipe", "inherit"] });
children.push(server);
await started(server, /transport=/);
const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--series-dir", `${T}/out`], { stdio: ["ignore", "pipe", "inherit"], cwd: ROOT });
children.push(http);
const [, port] = await started(http, /port=(\d+)/);
const at = `http://127.0.0.1:${port}`;

const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
const small = await browser.newContext({ viewport: { width: 70, height: 400 }, deviceScaleFactor: 1 });
const list = await small.newPage();
await list.goto(`${at}/`);
await list.waitForSelector("#series a", { timeout: 10_000 }).catch(() => {});
const rows = await list.$$eval("#series tr", (trs) => trs.map((r) => ({ cells: [...r.cells].map((c) => c.textContent), links: [...r.querySelectorAll("a")].map((a) => [a.textContent, a.getAttribute("href")]) })));
for (const r of rows) {
  console.log(`ROW ${JSON.stringify(r.cells)}`);
  for (const [text, href] of r.links) {
    const tab = await small.newPage();
    await tab.goto(`${at}${href}`);
    await tab.waitForFunction(() => /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 20_000 }).catch(() => {});
    console.log(`  LINK ${JSON.stringify(text)} ${href} -> ${(await tab.textContent("#status")).slice(0, 200)}`);
    await tab.close();
  }
}
await browser.close();
process.exit(0);
