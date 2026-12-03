/**
 * Several series of one host in headless Chromium: two series under one `series-server --root`, laid out by
 * scripts/series-root.sh and served by `dev-server.py --series-dir`. Each `?series=<id>` fills complete and exact with
 * its own frame count, links back to `/`, and a reopen reads every frame from the cache; a page open on demand follows
 * its own series across a restart; an id with a dot, a slash or no series is refused by name; `/` lists and links both.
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

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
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

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const context = await browser.newContext();
const failures = [];
const say = (ok, why) => ok || failures.push(why);
/** The page at `query`: its status line once filled or refused, its metrics once every frame is kept, its way back. */
async function load(query, kept = 0, at = base) {
  const tab = await context.newPage();
  tab.on("pageerror", (e) => /^refused:/.test(e.message) || failures.push(`${query} page error: ${e.message}`));
  await tab.goto(`${at}?metrics=1${query}`);
  await tab.waitForFunction(() => /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
  await tab.waitForFunction(async (want) => {
    const count = async (dir) => { let k = 0; for await (const [name, h] of dir.entries()) k += h.kind === "file" ? /^\d+$/.test(name) : await count(h); return k; };
    return (await count(await navigator.storage.getDirectory())) >= want;
  }, kept, { timeout: 10_000, polling: 100 }).catch(() => {});
  await tab.waitForTimeout(METRICS_POLL_MS + 100);
  const r = { status: await tab.textContent("#status"), metrics: await tab.textContent("#metrics"),
    back: await tab.$eval("#list", (a) => (a.hidden ? null : a.getAttribute("href"))) };
  await tab.close();
  return r;
}

let kept = 0;
for (const visit of ["first", "second"]) {
  for (const [id, n] of Object.entries(SERIES)) {
    if (visit === "first") kept += n;
    const r = await load(`&series=${id}`, kept);
    say(new RegExp(`frame 1 of ${n} .*received ${n}, exact ${n}, not exact 0`).test(r.status), `${visit} ?series=${id}: not ${n} exact frames: ${r.status}`);
    say(r.back === "/", `${visit} ?series=${id}: no way back to the list: ${r.back}`);
    if (visit === "second") say(new RegExp(`read from the cache ${n}\\b`).test(r.metrics), `second ?series=${id}: not every frame read from the cache: ${r.metrics}`);
  }
}
const plain = await load("", 0, oneBase);
say(/frame 1 of 3 .*received 3, exact 3/.test(plain.status), `a host of one series did not open it at /: ${plain.status}`);
say(plain.back === null, `a host of one series shows a way back: ${plain.back}`);
for (const [id, why] of [["a.b", /error: refused: series "a.b"/], ["..%2Fx", /error: refused: series "..\/x"/], ["x/y", /error: refused: series "x\/y"/],
  ["nope", /error: refused: .*\/wt\/nope\/dev-transport.json answered 404/]]) {
  const r = await load(`&series=${id}`);
  say(why.test(r.status), `?series=${id} not refused by name: ${r.status}`);
}
/** On demand across a restart on another port, the page follows its own series' transport file, not the host's one. */
{
  const tab = await (await browser.newContext()).newPage();
  const reads = (text) => tab.waitForFunction((t) => document.getElementById("status").textContent.includes(t), text, { timeout: 20_000 }).then(() => true, () => false);
  await tab.goto(`${base}?series=grey-5&fill=0`);
  say(await reads("received 1, exact 1"), `?series=grey-5&fill=0 before the restart: ${await tab.textContent("#status")}`);
  server.kill("SIGKILL");
  server = await serve();
  await tab.keyboard.press("End");
  say(await reads("frame 5 of 5 · client ts · delivery view · received 2, exact 2"), `?series=grey-5 after the restart: ${await tab.textContent("#status")}`);
}
const list = await context.newPage();
await list.goto(base);
await list.waitForSelector("#series a", { timeout: 10_000 }).catch(() => {});
const links = await list.$$eval("#series tr", (rows) => rows.map((r) => [r.querySelector("a")?.getAttribute("href"), r.textContent]));
say(JSON.stringify(links.map(([h]) => h)) === JSON.stringify(Object.keys(SERIES).map((id) => `/?series=${id}`)), `/ links: ${JSON.stringify(links)}`);
say(links.every(([, t], k) => t.includes(`${Object.values(SERIES)[k]} frames`)), `/ rows: ${JSON.stringify(links)}`);
await browser.close();
console.log(failures.length ? `series check: ${failures.join("; ")}` : `series check: two series of one --root server, each filled exact by ?series= and read again from the cache; each linking back to /; a host of one series opened at / with no way back; a restart followed; a dotted, slashed or unknown id refused by name; / lists both`);
process.exit(failures.length ? 1 : 0);
