/**
 * The page's resolution preview end to end in headless Chromium: an exact series of the contract's grey frame, its level
 * series made by scripts/level-series.mjs, both served beside an AV1 view's metadata that names them. On a canvas the
 * frame shrinks onto by 2 or more, `?delivery=level` paints level pictures first and ends with every frame whole and
 * exact; on a larger canvas it falls back to the exact series and says so. client/README.md §Deliveries
 *
 *   NODE_PATH=$(npm root -g) node client/viewer/level-check.mjs
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const T = mkdtempSync(path.join(tmpdir(), "level-check-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const N = 24;
const METRICS_POLL_MS = 1000;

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

/** `sbnd` served on a fresh certificate: its transport file's path. */
async function serve(sbnd, name) {
  const [key, cert] = [`${T}/${name}-key.pem`, `${T}/${name}-cert.pem`];
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
  const port = await freeUdpPort();
  const server = spawn(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server"),
    ["--port", String(port), "--bind", "127.0.0.1", "--series", sbnd, "--cert-pem", cert, "--key-pem", key], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, /transport=/);
  writeFileSync(`${T}/${name}-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
  return `${T}/${name}-transport.json`;
}

const digest = readFileSync(path.join(ROOT, "client/contract/frames/grey-16.xxh3"), "utf8").trim();
const exact = { frameCount: N, codec: "htj2k", width: 160, height: 160, bitsStored: 16, signed: false, photometric: "MONOCHROME2", sourceFingerprint: "0123456789abcdef",
  window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: Array(N).fill(digest) } };
mkdirSync(`${T}/frames`);
for (let i = 0; i < N; i++) copyFileSync(path.join(ROOT, "client/contract/frames/grey-16.j2c"), `${T}/frames/${String(i).padStart(3, "0")}.htj2k`);
writeFileSync(`${T}/grey.json`, JSON.stringify(exact));
const pack = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/pack-series");
execFileSync(pack, ["--metadata", `${T}/grey.json`, "--frames", `${T}/frames`, "--output", `${T}/grey.sbnd`], { stdio: "ignore" });
execFileSync("node", [path.join(ROOT, "scripts/level-series.mjs"), `${T}/frames`, `${T}/grey.json`, `${T}/grey-level`, "--pack", pack], { stdio: "ignore" });
// The view is never dialled under these deliveries: its metadata alone names the pair.
const view = { ...exact, codec: "av1", lossy: { q: 8, g: 1, depth: 16 }, exactSeries: "grey" };
delete view.digests;
writeFileSync(`${T}/view.json`, JSON.stringify(view));
const [exactTransport, levelTransport] = [await serve(`${T}/grey.sbnd`, "grey"), await serve(`${T}/grey-level.sbnd`, "level")];
const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--series", "view", "--metadata", `${T}/view.json`, "--transport", exactTransport,
  "--exact-metadata", `${T}/grey.json`, "--exact-transport", exactTransport, "--level-metadata", `${T}/grey-level.metadata.json`, "--level-transport", levelTransport],
  { stdio: ["ignore", "pipe", "inherit"] });
children.push(http);
const [, port] = await started(http, /port=(\d+)/);

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const failures = [];
/** The page in `context`: its status line once the fill has ended and `parts` files are kept, and every mark it showed on the way. */
async function load(context, parts, query = "") {
  const tab = await context.newPage();
  tab.on("pageerror", (e) => /^refused:/.test(e.message) || failures.push(`page error: ${e.message}`));
  await tab.addInitScript(() => {
    globalThis.__marks = new Set();
    new MutationObserver(() => {
      const mark = document.getElementById("mark");
      if (mark) __marks.add(mark.textContent);
    }).observe(document, { childList: true, characterData: true, subtree: true });
  });
  await tab.goto(`http://127.0.0.1:${port}/?series=view&delivery=level&metrics=1${query}`);
  await tab.waitForFunction(() => /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
  // Every part on disk before the tab closes: the cache writes once the fill is quiet.
  await tab.waitForFunction(async (want) => {
    const count = async (dir) => { let k = 0; for await (const [name, h] of dir.entries()) k += h.kind === "file" ? /^\d+$/.test(name) : await count(h); return k; };
    return (await count(await navigator.storage.getDirectory())) >= want;
  }, parts, { timeout: 10_000, polling: 100 }).catch(() => {});
  await tab.waitForTimeout(METRICS_POLL_MS + 100);
  const r = { status: await tab.textContent("#status"), marks: await tab.evaluate(() => [...__marks]), metrics: await tab.getAttribute("#metrics", "title") };
  await tab.close();
  return r;
}
const say = (ok, why) => ok || failures.push(why);

/** 70 px wide: the 160-pixel frame shrinks by 2.29, so level 1 is no smaller than the canvas; loaded twice, the second from the cache. */
const small = await browser.newContext({ viewport: { width: 70, height: 400 }, deviceScaleFactor: 1 });
for (const visit of ["first", "second"]) {
  const r = await load(small, 2 * N);
  const say1 = (ok, why) => say(ok, `${visit} load: ${why}`);
  say1(/delivery level ·/.test(r.status), `the small canvas did not deliver the level series: ${r.status}`);
  say1(new RegExp(`received ${N}, exact ${N}, not exact 0, no digest ${N}`).test(r.status), `not ${N} exact wholes after ${N} level pictures: ${r.status}`);
  say1(new RegExp(`htj2k-level ${N}, htj2k ${N}`).test(r.status), `routes: ${r.status}`);
  say1(r.marks.some((m) => m === "resolution preview · level 1"), `no level picture was marked: ${JSON.stringify(r.marks)}`);
  if (visit === "second") say1(new RegExp(`read from the cache ${2 * N}\\b`).test(r.metrics), `not every part read from the cache: ${r.metrics}`);
}
const v0 = await load(small, 0, "&window=v0");
say(/error: refused: window v0 under delivery level/.test(v0.status), `window v0 under a level series was not refused by name: ${v0.status}`);
await small.close();
/** 1024 × 768: the frame does not shrink by 2, so the page shows the exact series and says why. */
const large = await load(await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 }), N);
say(/delivery exact \(resolution preview not used: the frame shrinks by under 2\^1/.test(large.status), `the large canvas did not fall back by name: ${large.status}`);
say(new RegExp(`received ${N}, exact ${N}`).test(large.status), `the exact series did not fill: ${large.status}`);
await browser.close();
console.log(failures.length ? `level check: ${failures.join("; ")}` : `level check: level pictures first, then ${N} exact wholes, and again from the cache; window v0 refused under it; a canvas that does not need them, the exact series by name`);
process.exit(failures.length ? 1 : 0);
