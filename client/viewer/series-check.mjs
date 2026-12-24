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
import { PRESETS } from "../view/presets.js";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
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
/** The one `--root` server on a fresh port, each series' transport file naming it; keeping visit reports in `reports` when named. */
async function serve(reports) {
  const udp = await freeUdpPort();
  const kept = reports ? ["", `https://127.0.0.1:${udp}/visit-report`] : [];
  execFileSync("sh", [path.join(ROOT, "scripts/series-root.sh"), `${T}/studies`, `${T}/out`, `https://127.0.0.1:${udp}/`, hash, "ts", ...kept]);
  const server = spawn(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server"),
    ["--port", String(udp), "--bind", "127.0.0.1", "--root", `${T}/out/root`, "--cert-pem", cert, "--key-pem", key,
      ...(reports ? ["--websocket", "--reports", reports] : [])], { stdio: ["ignore", "pipe", "inherit"] });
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
/** The page at `query`: its status line once filled or refused, its telemetry once every frame is kept, its way back. */
async function load(query, kept = 0, at = base, ctx = context) {
  const tab = await ctx.newPage();
  tab.on("pageerror", (e) => /^refused:/.test(e.message) || failures.push(`${query} page error: ${e.message}`));
  await tab.goto(`${at}?telemetry=1${query}`);
  await tab.waitForFunction(() => /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
  await tab.waitForFunction(async (want) => {
    const count = async (dir) => { let k = 0; for await (const [name, h] of dir.entries()) k += h.kind === "file" ? /^\d+$/.test(name) : await count(h); return k; };
    return (await count(await navigator.storage.getDirectory())) >= want;
  }, kept, { timeout: 10_000, polling: 100 }).catch(() => {});
  await tab.waitForTimeout(TELEMETRY_POLL_MS + 100);
  const r = { status: await tab.textContent("#status"), telemetry: await tab.getAttribute("#telemetry", "title"),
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
    say(r.back === "/?telemetry=1", `${visit} ?series=${id}: no way back to the list: ${r.back}`);
    if (visit === "second") say(new RegExp(`read from the cache ${n}\\b`).test(r.telemetry), `second ?series=${id}: not every frame read from the cache: ${r.telemetry}`);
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
  await tab.goto(`${base}?series=grey-5&preset=on-demand`);
  say(await reads("received 1, exact 1"), `?series=grey-5&preset=on-demand before the restart: ${await tab.textContent("#status")}`);
  server.kill("SIGKILL");
  server = await serve();
  await tab.keyboard.press("End");
  say(await reads("frame 5 of 5 · client ts · delivery view · received 2, exact 2"), `?series=grey-5 after the restart: ${await tab.textContent("#status")}`);
}
const list = await context.newPage();
await list.goto(base);
await list.waitForSelector("#series a", { timeout: 10_000 }).catch(() => {});
const rows = await list.$$eval("#series tr", (trs) => trs.map((r) => ({ text: r.textContent, links: [...r.querySelectorAll("a")].map((a) => [a.textContent, a.getAttribute("href")]) })));
const want = [
  { frames: FAM, links: [["AV1 view, single frames", "/?series=fam-q8-g1"], ["AV1 view, groups of 8", "/?series=fam-q8-g8"],
    ["exact series", "/?series=fam-q8-g1&delivery=exact"], ["resolution preview", "/?series=fam-q8-g1&delivery=level"]] },
  ...Object.entries(SERIES).map(([id, n]) => ({ frames: n, links: [[id, `/?series=${id}`]] })),
  { frames: FAM, links: [["ref-q8-g8", "/?series=ref-q8-g8"]] },
  { frames: FAM, links: [["ref", "/?series=ref"]] },
];
say(JSON.stringify(rows.map((r) => r.links)) === JSON.stringify(want.map((w) => w.links)), `/ links: ${JSON.stringify(rows)}`);
say(rows.every((r, k) => r.text.includes(`${want[k].frames} frames`)) && rows[0].text.startsWith("famOT"), `/ rows: ${JSON.stringify(rows)}`);
/** The study's exact series and, on a canvas its frame shrinks onto by 2 or more, its resolution preview, each filled exact from its link. */
const ex = await load(`&${want[0].links[2][1].slice(2)}`);
say(new RegExp(`delivery exact · received ${FAM}, exact ${FAM}, not exact 0`).test(ex.status), `the study's exact-series link: ${ex.status}`);
const small = await browser.newContext({ viewport: { width: 70, height: 400 }, deviceScaleFactor: 1 });
const lv = await load(`&${want[0].links[3][1].slice(2)}`, 0, base, small);
say(new RegExp(`delivery level · received ${FAM}, exact ${FAM}, not exact 0`).test(lv.status), `the study's resolution-preview link: ${lv.status}`);
const refused = await load("&series=ref");
say(new RegExp(`frame 1 of ${FAM} .*received ${FAM}, exact 0`).test(refused.status), `the refused pair's exact series from its own row: ${refused.status}`);
/**
 * The *Data usage* setting on a phone-sized list: the four presets with their lines, nearby chosen; a choice, then a series
 * opened from its link, runs under it by the page's report; back at the list it is still chosen; a link's `?preset=` wins; the viewer has no setting.
 */
{
  const tab = await (await browser.newContext({ viewport: { width: 360, height: 740 }, hasTouch: true, isMobile: true })).newPage();
  const usage = async () => { await tab.goto(base); await tab.waitForSelector("#usage input", { timeout: 10_000 });
    return tab.$$eval("#usage label", (ls) => ls.map((l) => [l.querySelector("input").value, l.textContent, l.querySelector("input").checked])); };
  const reported = async (link) => {
    await link();
    await tab.waitForFunction(() => /fill \d+ ms|on demand|error/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
    const [saved] = await Promise.all([tab.waitForEvent("download"), tab.$eval("#report", (b) => b.click())]);
    return { preset: JSON.parse(readFileSync(await saved.path(), "utf8")).series.preset, status: await tab.textContent("#status"), setting: Boolean(await tab.$("#usage, select")) };
  };
  const first = await usage();
  say(JSON.stringify(first) === JSON.stringify(Object.entries(PRESETS).map(([name, { says }]) => [name, says, name === "nearby"])), `the list's data usage: ${JSON.stringify(first)}`);
  await tab.tap('#usage input[value="on-demand"]');
  const opened = await reported(() => tab.tap('a[href="/?series=grey-5"]'));
  say(opened.preset === "on-demand" && / · on demand/.test(opened.status), `a series opened after on demand was chosen: ${JSON.stringify(opened)}`);
  say(!opened.setting, "the viewer still has a data usage setting");
  const again = await usage();
  say(again.filter(([, , on]) => on).map(([name]) => name).join() === "on-demand", `back at the list, on demand not chosen: ${JSON.stringify(again)}`);
  const linked = await reported(() => tab.goto(`${base}?series=grey-5&preset=wider`));
  say(linked.preset === "wider", `?preset=wider did not win over the kept choice: ${JSON.stringify(linked)}`);
}
await browser.close();
// Telemetry offered where the server keeps reports, its transport file naming them, and not where it keeps none.
const spki = execFileSync("openssl", ["dgst", "-sha256", "-binary"], { input: execFileSync("openssl", ["pkey", "-pubin", "-outform", "DER"], { input: execFileSync("openssl", ["x509", "-in", cert, "-pubkey", "-noout"]) }) }).toString("base64");
for (const kept of [1, 0]) {
  server.kill("SIGKILL");
  mkdirSync(`${T}/reports`, { recursive: true });
  server = await serve(kept ? `${T}/reports` : undefined);
  const at = await host("--series-dir", `${T}/out`, "--transport", `${T}/out/grey3/dev-transport.json`);
  try {
    execFileSync("node", [path.join(ROOT, "client/viewer/telemetry-check.mjs"), "--url", at, "--series", "grey3", "--kept", String(kept), "--lines", `cat ${T}/reports/*.log`],
      { stdio: "inherit", env: { ...process.env, CHROME_ARGS: `--ignore-certificate-errors-spki-list=${spki}` } });
  } catch {
    failures.push(`telemetry check, kept ${kept}`);
  }
}
console.log(failures.length ? `series check: ${failures.join("; ")}` : `series check: two series of one --root server, each filled exact by ?series= and read again from the cache; each linking back to the list; a host of one series opened at / with no way back; the data usage setting on the list, kept and run, ?preset= winning; a restart followed; a dotted, slashed or unknown id refused by name; / lists both and a study as one row, its exact and resolution-preview links filled exact; a refused pair two rows, its exact series opened from its own`);
process.exit(failures.length ? 1 : 0);
