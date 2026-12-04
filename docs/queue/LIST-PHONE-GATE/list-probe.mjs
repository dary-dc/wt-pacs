/**
 * Several series of one host in headless Chromium: two series under one `series-server --root`, laid out by
 * scripts/series-root.sh and served by `dev-server.py --series-dir`. Each `?series=<id>` fills complete and exact with
 * its own frame count, links back to `/`, and a reopen reads every frame from the cache; a page open on demand follows
 * its own series across a restart; an id with a dot, a slash or no series is refused by name. `/` lists both, and a study
 * (an exact series, its level series and two AV1 views of it) as one row whose exact-series and resolution-preview links
 * fill exact; its views are metadata over HTJ2K bytes, never dialled, so only their links are checked. A view the viewer
 * refuses to pair (its exact series has no digests) leaves both their rows, and that exact series opens from its own.
 * A host of one series opens it at `/`, with no way back. client/README.md §The viewer, *Several series*
 *
 *   NODE_PATH=$(npm root -g) node client/viewer/series-check.mjs
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = process.env.REPO; // a clone of the branch: series-check.mjs lines 1-97 verbatim but this line
const T = mkdtempSync(path.join(tmpdir(), "series-check-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const METRICS_POLL_MS = 1000;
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
async function host(...args) {
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", ...args], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, port] = await started(http, /port=(\d+)/);
  return `http://127.0.0.1:${port}/`;
}
const base = await host("--series-dir", `${T}/out`);
const oneBase = await host("--metadata", `${T}/out/grey3/metadata.json`, "--transport", `${T}/out/grey3/dev-transport.json`);

const chromium = createRequire(path.join(ROOT, "x.js"))("playwright").chromium;
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const out = [];
const say = (ok, what) => out.push(`${ok ? "ok  " : "FAIL"} ${what}`);
const OUT = process.env.SHOTS;
for (const [w, h, touch] of [[412, 915, true], [360, 740, true], [1200, 800, false]]) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch });
  const tab = await ctx.newPage();
  const errs = []; tab.on("pageerror", (e) => errs.push(e.message));
  const tag = `${w}x${h}`;
  await tab.goto(base);
  await tab.waitForFunction(() => document.querySelectorAll("#series a").length > 0, null, { timeout: 30_000 });
  const hrefs = () => tab.$$eval("#series a", (as) => as.map((a) => a.getAttribute("href")));
  const plain = await hrefs();
  say(await tab.isVisible("#extras"), `${tag}: the three checkboxes shown`);
  say(plain.every((h) => !/strip|metrics|overlay/.test(h)), `${tag}: none on, ${plain.length} links carry no extra (${plain.slice(0, 2).join(", ")}…)`);
  if (OUT) await tab.screenshot({ path: `${OUT}/list-${tag}-none.png`, fullPage: true });
  await tab.check('input[name="strip"]'); await tab.check('input[name="overlay"]');
  const on = await hrefs();
  say(new URL(tab.url()).search === "?strip=1&overlay=1", `${tag}: the address after two boxes: ${new URL(tab.url()).search}`);
  say(on.every((h) => /[?&]strip=1&overlay=1$/.test(h) && !/metrics/.test(h)), `${tag}: every link carries strip and overlay alone (${on[0]})`);
  say(on.map((h) => h.replace(/[?&]strip=1&overlay=1$/, "")).join() === plain.join(), `${tag}: the links otherwise unchanged`);
  if (OUT) await tab.screenshot({ path: `${OUT}/list-${tag}-two.png`, fullPage: true });
  await tab.reload(); await tab.waitForFunction(() => document.querySelectorAll("#series a").length > 0);
  const kept = await tab.$$eval("#extras input", (bs) => bs.map((b) => `${b.name}=${b.checked}`).join(" "));
  say(kept === "strip=true metrics=false overlay=true", `${tag}: a reload keeps them: ${kept}`);
  await Promise.all([tab.waitForURL(/series=grey3/), tab.click(`#series a[href^="/?series=grey3"]`)]);
  await tab.waitForSelector("#status", { state: "attached" });
  await tab.waitForFunction(() => /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
  const back = await tab.getAttribute("#list", "href");
  say(back === "/?strip=1&overlay=1", `${tag}: the viewer's way back: ${back}`);
  say(await tab.isVisible("#strip"), `${tag}: the strip shown in the viewer`);
  say(await tab.isVisible("#overlay"), `${tag}: the overlay shown in the viewer (${touch ? "panel hidden" : "desktop"})`);
  say(!(await tab.isVisible("#metrics")), `${tag}: the live numbers not shown`);
  if (OUT) await tab.screenshot({ path: `${OUT}/viewer-${tag}-two.png` });
  if (touch) { await Promise.all([tab.waitForURL((u) => !/series=/.test(u.search)), tab.locator("#list").evaluate((a) => a.click())]); } else { await Promise.all([tab.waitForURL((u) => !/series=/.test(u.search)), tab.click("#list")]); }
  await tab.waitForFunction(() => document.querySelectorAll("#series a").length > 0);
  const after = await tab.$$eval("#extras input", (bs) => bs.map((b) => `${b.name}=${b.checked}`).join(" "));
  say(after === "strip=true metrics=false overlay=true" && new URL(tab.url()).search === "?strip=1&overlay=1", `${tag}: back on the list: ${new URL(tab.url()).search}, ${after}`);
  await tab.goto(`${base}?metrics=1&foo=bar&strip=0&delivery=view`);
  await tab.waitForFunction(() => document.querySelectorAll("#series a").length > 0);
  const odd = await hrefs();
  say(odd.every((h) => /[?&]metrics=1$/.test(h) && !/foo|strip/.test(h)), `${tag}: an address with other keys: links carry metrics alone (${odd[0]})`);
  await tab.uncheck('input[name="metrics"]');
  say((await hrefs()).join() === plain.join() && new URL(tab.url()).search === "", `${tag}: all off again: links as at first, address ${JSON.stringify(new URL(tab.url()).search)}`);
  say(errs.length === 0, `${tag}: no page error${errs.length ? ": " + errs.join("; ") : ""}`);
  await ctx.close();
}
await browser.close();
console.log(out.join("\n"));
process.exit(out.some((l) => l.startsWith("FAIL")) ? 1 : 0);
