/**
 * Several series of one host in headless Chromium: two series under one `series-server --root`, laid out by
 * scripts/series-root.sh and served by `dev-server.py --series-dir`. Each `?series=<id>` fills complete and exact with
 * its own frame count, links back to `/`, and a reopen reads every frame from the cache; a page open on demand follows
 * its own series across a restart; an id with a dot, a slash or no series is refused by name. `/` lists both, and a study
 * (an exact series, its level series and two AV1 views of it) as one row whose exact-series and resolution-preview links
 * fill exact; its views are metadata over HTJ2K bytes, never dialled, so only their links are checked. A view the viewer
 * refuses to pair (its exact series has no digests) leaves both their rows, and that exact series opens from its own.
 * A host of one series opens it at `/`, with no way back. The list holds the *Data usage* setting, which a series opened
 * from it runs under. client/README.md §The viewer, *Several series*
 *
 *   NODE_PATH=$(npm root -g) node client/viewer/series-check.mjs
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = "/home/user/wt-pacs";
const T = mkdtempSync(path.join(tmpdir(), "series-check-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const TELEMETRY_POLL_MS = 1000;
const SERIES = { "grey-5": 5, grey3: 3 };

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
const pack = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/pack-series");
mkdirSync(`${T}/studies`);
for (const [id, n] of Object.entries(SERIES)) {
  const meta = { frameCount: n, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT", window: { center: [30000], width: [60000], function: "LINEAR" },
    digests: { algorithm: "xxh3-64", frames: Array(n).fill(digest) } };
  mkdirSync(`${T}/${id}`);
  for (let i = 0; i < n; i++) copyFileSync(path.join(ROOT, "client/contract/frames/grey-16.j2c"), `${T}/${id}/${String(i).padStart(3, "0")}.htj2k`);
  writeFileSync(`${T}/studies/${id}.metadata.json`, JSON.stringify(meta));
  execFileSync(pack, ["--metadata", `${T}/studies/${id}.metadata.json`, "--frames", `${T}/${id}`, "--output", `${T}/studies/${id}.sbnd`], { stdio: "ignore" });
}
/** The study `fam`: its exact series, its level series by scripts/level-series.mjs, and two views whose metadata alone names them. */
const FAM = 4;
const exact = { frameCount: FAM, codec: "htj2k", width: 160, height: 160, bitsStored: 16, signed: false, photometric: "MONOCHROME2", modality: "OT",
  sourceFingerprint: "0123456789abcdef", window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: Array(FAM).fill(digest) } };
mkdirSync(`${T}/fam`);
for (let i = 0; i < FAM; i++) copyFileSync(path.join(ROOT, "client/contract/frames/grey-16.j2c"), `${T}/fam/${String(i).padStart(3, "0")}.htj2k`);
writeFileSync(`${T}/studies/fam.metadata.json`, JSON.stringify(exact));
execFileSync(pack, ["--metadata", `${T}/studies/fam.metadata.json`, "--frames", `${T}/fam`, "--output", `${T}/studies/fam.sbnd`], { stdio: "ignore" });
execFileSync("node", [path.join(ROOT, "scripts/level-series.mjs"), `${T}/fam`, `${T}/studies/fam.metadata.json`, `${T}/studies/fam-level`, "--pack", pack], { stdio: "ignore" });
for (const g of [1, 8]) {
  const { digests, ...view } = { ...exact, codec: "av1", lossy: { q: 8, g, depth: 16 }, exactSeries: "fam" };
  writeFileSync(`${T}/studies/fam-q8-g${g}.metadata.json`, JSON.stringify(view));
  copyFileSync(`${T}/studies/fam.sbnd`, `${T}/studies/fam-q8-g${g}.sbnd`);
}
/** The pair `ref` and `ref-q8-g8` that checkPair refuses: `ref` has no digests. */
const { digests: _, ...ref } = exact;
mkdirSync(`${T}/ref`);
for (let i = 0; i < FAM; i++) copyFileSync(path.join(ROOT, "client/contract/frames/grey-16.j2c"), `${T}/ref/${String(i).padStart(3, "0")}.htj2k`);
writeFileSync(`${T}/studies/ref.metadata.json`, JSON.stringify(ref));
execFileSync(pack, ["--metadata", `${T}/studies/ref.metadata.json`, "--frames", `${T}/ref`, "--output", `${T}/studies/ref.sbnd`], { stdio: "ignore" });
writeFileSync(`${T}/studies/ref-q8-g8.metadata.json`, JSON.stringify({ ...ref, codec: "av1", lossy: { q: 8, g: 8, depth: 16 }, exactSeries: "ref" }));
copyFileSync(`${T}/studies/ref.sbnd`, `${T}/studies/ref-q8-g8.sbnd`);
const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
/** The one `--root` server on a fresh port, each series' transport file naming it. */
async function serve() {
  const udp = await freeUdpPort();
  execFileSync("sh", [path.join(ROOT, "scripts/series-root.sh"), `${T}/studies`, `${T}/out`, `https://127.0.0.1:${udp}/`, hash]);
  const server = spawn(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server"),
    ["--port", String(udp), "--bind", "127.0.0.1", "--root", `${T}/out/root`, "--cert-pem", cert, "--key-pem", key], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, /transport=/);
  return server;
}
let server = await serve();
/** A dev host: of several series with `--series-dir`, else of grey3 alone, through its own transport file. */
async function host(root, ...args) {
  const http = spawn("python3", [path.join(root, "server/dev-server.py"), "--port", "0", ...args], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, port] = await started(http, /port=(\d+)/);
  return `http://127.0.0.1:${port}/`;
}
const trees = { release: "/tmp/claude-0/rel", branch: ROOT };
const at = {};
for (const [k, root] of Object.entries(trees)) at[k] = await host(root, "--series-dir", `${T}/out`);
const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
const rows = [];
for (let round = 0; round < 3; round++) for (const k of round % 2 ? ["branch", "release"] : ["release", "branch"]) {
  const ctx = await browser.newContext({ viewport: { width: 360, height: 740 }, hasTouch: true, isMobile: true });
  const tab = await ctx.newPage();
  const got = [];
  tab.on("requestfinished", async (r) => { const s = await r.sizes().catch(() => null); got.push([new URL(r.url()).pathname + new URL(r.url()).search, s?.responseBodySize ?? -1]); });
  await tab.goto(`${at[k]}?series=grey-5`);
  await tab.waitForFunction(() => /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
  await tab.waitForTimeout(500);
  rows.push({ tree: k, round, status: (await tab.textContent("#status")).slice(0, 80), files: got.length, bytes: got.reduce((a, [, b]) => a + b, 0), paths: got.map(([p, b]) => `${p} ${b}`).sort() });
  await ctx.close();
}
await browser.close();
console.log(JSON.stringify(rows));
process.exit(0);
