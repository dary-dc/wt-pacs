/**
 * Ported for row TOPFIRST (docs/av1/top-first.md §4) from f4c396c8's lab/av1/delivery/total-time/run.mjs: an AV1
 * variant may name its transport (`transport`), its decoder worker's `mode`, and `serverEntries`, the bundle's entries
 * when the fill asks more of the downloader than the server holds (`tf-frame`). The rest is as there.
 *
 * TOTAL: a whole series filled through the downloader, wire plus decode, every variant of a series on
 * the same link and CPU: HTJ2K, AV1 intra through dav1d-WASM and WebCodecs, the splits, one group,
 * a lossy preview, the AV1-alone codings (TOTAL2), a layer-major scalable series (BASES), the low-stream changes (TOTAL3),
 * the order the frames are asked in (ORDER), loss and jitter and asks after a partial fill (LOSSLINK). Fixed rates and
 * phone-like profiles behind the relay, headless Chromium (and Firefox, TOTAL4) at 1× and 4×. Every visit is its own server, relay and browser;
 * (set × link × impairment × throttle) cells in a Williams order each round, the variants inside each cell the same way.
 * lab/av1/delivery/total-time/README.md
 *
 *   NODE_PATH=$(npm root -g) node lab/av1/delivery/total-time/run.mjs [--rounds 10] [--first-round 0]
 *     [--links r5000,r20000,r50000,lte-good,wifi-home] [--impairs clean,l1,j5] [--throttles 1,4] [--engines chromium,firefox] [--sets a,b] [--variants a,b]
 *     [--fill N --asks-after K] [--frames lab/.av1-work/total] [--orders seq,prio] [--mutate sample|truth|digest] [--out rows.jsonl]
 *     [--cc-trace DIR] [--one-way-ms 20] [--summary [--ref htj2k]] [--bin DIR --serve TREE] [--per-frame] [--stall-ms N]
 *   --links none: no rate limit, the relay only delaying; --mutate middle-exact|keep-base|keep-middle: the layered worker's own
 */
import { spawn, execFileSync } from "node:child_process";
import { appendFileSync, createReadStream, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { order } from "../../../order.mjs";
import { throttleTree } from "../../../scripts/cpu_throttle.mjs";
import { threadedGlue } from "../../../decode-threads/loader.js";

const { chromium } = createRequire(import.meta.url)("playwright");
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ROUNDS = Number(arg("--rounds", 10));
const FIRST = Number(arg("--first-round", 0));
const LINKS = arg("--links", "r5000,r20000,r50000,lte-good,wifi-home").split(",");
const IMPAIRS = arg("--impairs", "clean").split(",");
const THROTTLES = arg("--throttles", "1,4").split(",").map(Number);
const ENGINES = arg("--engines", "chromium").split(",");
/** Frames 0 … FILL−1 filled, then FILL … FILL+AFTER−1 asked one at a time; FILL absent is the whole series. */
const FILL = arg("--fill", null);
const AFTER = Number(arg("--asks-after", 0));
const FRAMES = arg("--frames", "lab/.av1-work/total");
const MUTATE = arg("--mutate", "");
const OUT = arg("--out", null);
const REF = arg("--ref", "htj2k");
const ORDERS = arg("--orders", "seq").split(",");
/** Every frame's exact and preview times in each row, for a scroll read off the fill (lab/av1/delivery/scalable/tool). */
const PER_FRAME = process.argv.includes("--per-frame");
/** The layered worker's WebCodecs stall bound, when not its own (lab/av1/delivery/scalable/tool). */
const STALL_MS = arg("--stall-ms", null);
const WORKER_MUTATIONS = ["middle-exact", "keep-base", "keep-middle", "preview-or1", "preview-shift1", "join-next", "drop-low", "preview-late", "preview-unmarked"];
const ROOT = new URL("../../../..", import.meta.url).pathname;
const T = mkdtempSync(path.join(tmpdir(), "av1-total-"));
const port = () => 20000 + ((Math.random() * 25000) | 0);
/** The relay times the link and anything that preempts it reads as jitter: it has a core to itself. */
const RIG_CORE = arg("--rig-core", "3");
const BROWSER_CORES = arg("--browser-cores", "0-2");
const TRACES = process.env.TRACES ?? path.join(ROOT, "lab/.traces");
/** The server's controller, one row per batch of acknowledgements (series-server's `cc_trace.rs`), a file per visit. */
const CC_TRACE = arg("--cc-trace", null);
/** A fixed-rate link's one-way delay in ms: half its round trip. */
const ONE_WAY = Number(arg("--one-way-ms", 20));
/** An arm built elsewhere (perf_nightly.mjs): its series-server and pack-series, and the tree whose client the page loads. */
const BIN = arg("--bin", null);
const SERVE = arg("--serve", ROOT);

/** Mahimahi's trace, fetched for local use only (GPL-3.0); its hash as PROF recorded it. */
const LTE = { file: "TMobile-LTE-short.down", sha256: "4f33dce8dd811b5702272af64aaf64d3913719919abd776edf1e0f7c0965da43" };
/** Gilbert–Elliott in percent, bursts of 3.5 packets on average, as profile_cells.sh. */
const ge = (mean) => { const r = 100 / 3.5, m = mean / 100; return ["--loss-model", "ge", "--ge-p", (m * r / (1 - m)).toFixed(5), "--ge-r", r.toFixed(4)]; };
/**
 * One way ms and the relay's link: PROF's profiles without their neighbour or outage. An impairment
 * `l<percent>` is loss each way, iid on a fixed rate and in the profile's bursts on a profile;
 * `j<ms>` is ± that jitter each way, in sequence as one radio leg delivers (docs/rig-limits.md §3).
 */
function link(name, impairment = "clean") {
  const loss = impairment[0] === "l" ? Number(impairment.slice(1)) : 0;
  const jitter = impairment[0] === "j" ? ["--jitter-ms", impairment.slice(1), "--jitter-mode", "ordered"] : [];
  if (impairment !== "clean" && !loss && !jitter.length) throw new Error(`unknown impairment ${impairment}`);
  if (name === "none") return [ONE_WAY, ["--rate-kbit", "0"]];
  // Row NETRULES' cells: 23 ms one way and a 650 ms FIFO, so a fill that fills it sees a ~0.7 s RTT.
  if (name.startsWith("n")) return [23, ["--rate-kbit", name.slice(1), "--queue-ms", "650", ...(loss ? ["--loss", String(loss)] : []), ...jitter]];
  if (name.startsWith("r")) return [ONE_WAY, ["--rate-kbit", name.slice(1), "--queue-pkts", "200", ...(loss ? ["--loss", String(loss)] : []), ...jitter]];
  if (name === "lte-good") return [25, ["--trace", path.join(TRACES, LTE.file), ...ge(loss || 0.01), "--queue-ms", "500", ...jitter]];
  if (name === "wifi-home") return [15, ["--trace", `${T}/wifi-home.trace`, ...ge(loss || 0.5), "--queue-ms", "300", ...jitter]];
  throw new Error(`unknown link ${name}`);
}

const sha256 = (file) => new Promise((resolve) => {
  const h = createHash("sha256");
  createReadStream(file).on("data", (d) => h.update(d)).on("end", () => resolve(h.digest("hex")));
});
if (LINKS.includes("lte-good")) {
  mkdirSync(TRACES, { recursive: true });
  const file = path.join(TRACES, LTE.file);
  if (!existsSync(file)) execFileSync("curl", ["-sSfL", "-o", file, `https://raw.githubusercontent.com/ravinet/mahimahi/master/traces/${LTE.file}`]);
  if ((await sha256(file)) !== LTE.sha256) throw new Error(`${file}: not the trace PROF measured`);
}
writeFileSync(`${T}/wifi-home.trace`, execFileSync("python3", [path.join(ROOT, "lab/scripts/gen_step_trace.py"),
  "15000:12000", "40000:12000", "10000:12000", "30000:12000", "15000:12000"]));

const DAV1D = { codec: "av1", glue: "/lab/.av1-build/out/simd.js", wasm: "/lab/.av1-build/out/simd.wasm", dir: "/lab/.av1-build/out" };
const DELIVERED = { glue: "/client/decode/wasm/built/openjph/openjph.js", wasm: "/client/decode/wasm/built/openjph/openjph.wasm", dir: "/client/decode/wasm/built/openjph" };
const OPENJPH = { glue: "/client/decode/wasm/vendor/openjph/openjphjs.js", wasm: "/client/decode/wasm/vendor/openjph/openjphjs.wasm", dir: "/client/decode/wasm/vendor/openjph" };
/** One of lab/decode-bench/wasm/build.sh's variants by name (lab/av1/decode/htj2k-threads). */
const built = (n) => ({ glue: threadedGlue({ glue: `/lab/.openjph-build/wasm/${n}.js`, name: "OpenJPHModule" }), wasm: `/lab/.openjph-build/wasm/${n}.wasm`, dir: "/lab/.openjph-build/wasm" });
/** What the store holds for a variant, and what connect is told: the product's own decoder choice. */
function variantOf(set, name) {
  const a = set.variants[name];
  const ext = a.ext ?? (name === "wc" ? "av1" : name);
  if (name === "htj2k" || a.codec === "htj2k" || a.downloader) {
    // A layered HTJ2K series (lab/av1/decode/resolution-level): F prefixes, then F rests.
    const layered = a.layers && { layers: a.layers, frames: set.frames, level: a.level };
    return { ext: a.ext ?? (a.layers ? name : "htj2k"), codec: "htj2k", entries: set.frames * (a.layers ?? 1), previewTruth: a.previewTruth, congestion: a.congestion, initialWindow: a.initialWindow, viewer: a.viewer,
      opts: { decoder: { ...(a.openjph === "delivered" ? DELIVERED : a.openjph ? built(a.openjph) : OPENJPH), ...layered }, ...(a.worker && { decoderWorker: a.worker }),
        // Decode pacing: the downloader's lab flag.
        ...(a.startOnNeed && { startOnNeed: true }),
        // Ask deadlines: the downloader's survival deadlines, and a transport that reports its silences.
        ...(a.survival !== undefined && { survival: a.survival }), ...(a.transport && { transport: a.transport }),
        // A `downloader` variant runs that revision of the downloader.
        ...(a.downloader && { worker: a.downloader, decoderWorker: a.decoder }),
        // Frame check: the series' digests, so each decoder worker checks every frame.
        ...(a.digests && { digests: MUTATE === "digest" ? a.digests.map((d) => d.replace(/^./, (c) => (c === "0" ? "1" : "0"))) : a.digests }) } };
  }
  const decoder = { ...DAV1D, ...(a.split && { split: a.split }), ...(a.depth && { depth: a.depth }), ...(a.offset && { offset: a.offset }),
    ...(a.rct && { rct: true }), ...(a.mixed && { mixed: true }), ...(a.layers && { layers: a.layers, frames: set.frames }),
    ...(a.exactAt && { exactAt: a.exactAt }), ...(a.middleAt && { middleAt: a.middleAt }), ...(a.ranges && { ranges: a.ranges }),
    ...(a.mode && { mode: a.mode }),
    ...(STALL_MS && { stallMs: Number(STALL_MS) }), ...(WORKER_MUTATIONS.includes(MUTATE) && { mutate: MUTATE }) };
  // A two-layer series whose exact layer starts at entry `exactAt` > F, so its groups align; the entries between are never shown.
  // A series naming its layers' entries (`ranges`) is filled over exactly those.
  const entries = a.ranges ? Math.max(...a.ranges.map(([at, n]) => at + n)) : a.exactAt ? a.exactAt + set.frames : set.frames * (a.layers ?? 1);
  // A layer-major series decodes in lab/av1/delivery/bases-first' worker: the product's has no base entry.
  const worker = a.layers ? { decoderWorker: a.worker ?? "/lab/av1/delivery/bases-first/decoder.js" } : a.worker && { decoderWorker: a.worker };
  return { ext, entries, serverEntries: a.serverEntries, fill: a.ranges ? a.ranges.reduce((n, [, k]) => n + k, 0) : a.exactAt && 2 * set.frames, viewer: a.viewer, lossy: a.lossy, opts: { decoder, ...worker, ...(a.transport && { transport: a.transport }), ...(a.group && { groupLength: a.group, frameCount: entries }), ...(a.digests && { digests: a.digests }) },
    truth: a.truth, previewTruth: a.previewTruth, middleTruth: a.middleTruth, middleAt: a.middleAt, congestion: a.congestion };
}

const sets = readdirSync(path.join(ROOT, FRAMES)).filter((d) => existsSync(path.join(ROOT, FRAMES, d, "variants.json")))
  .map((d) => JSON.parse(readFileSync(path.join(ROOT, FRAMES, d, "variants.json"), "utf8")))
  .filter((s) => arg("--sets", s.name).split(",").includes(s.name));
const VARIANTS = arg("--variants", null)?.split(",");
for (const s of sets) s.variantNames = Object.keys(s.variants).filter((a) => !VARIANTS || VARIANTS.includes(a));
for (const s of sets) for (const name of s.variantNames) {
  const { viewer, codec } = s.variants[name];
  if (viewer && !["htj2k", "av1"].includes(codec)) throw new Error(`${s.name} ${name}: a viewer variant needs "codec": "htj2k" or "av1", not ${JSON.stringify(codec) ?? "none"}`);
}

if (!BIN) execFileSync("cargo", ["build", "-q", "--release", "-p", "series-server", "-p", "pack-series", ...(CC_TRACE ? ["--features", "series-server/telemetry"] : [])], { cwd: ROOT, stdio: "inherit" });
const RELEASE = BIN ?? path.join(ROOT, "target/release");
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1",
  "-keyout", `${T}/key.pem`, "-out", `${T}/cert.pem`, "-days", "2", "-nodes", "-subj", "/CN=localhost",
  "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const der = execFileSync("openssl", ["x509", "-in", `${T}/cert.pem`, "-outform", "DER"]);
const HASH = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: der }).toString().split(" ")[0];

/** One series per (set × stored form): the store holds a frame's bytes whatever made them. */
function pack(set, ext, entries, codec = ext === "htj2k" ? "htj2k" : "av1") {
  const dir = `${T}/${set.name}-${ext}`;
  if (existsSync(`${dir}.sbnd`)) return `${dir}.sbnd`;
  mkdirSync(dir);
  for (let i = 0; i < entries; i++) {
    const n = String(i).padStart(3, "0");
    symlinkSync(path.join(ROOT, FRAMES, set.name, `${n}.${ext}`), `${dir}/${n}.${codec}`);
  }
  writeFileSync(`${dir}.json`, JSON.stringify({ frameCount: entries, codec }));
  execFileSync(path.join(RELEASE, "pack-series"),
    ["--metadata", `${dir}.json`, "--frames", dir, "--output", `${dir}.sbnd`], { stdio: "ignore" });
  return `${dir}.sbnd`;
}

const CHROME = process.env.CHROME_PATH || chromium.executablePath();
writeFileSync(`${T}/chrome.sh`, `#!/bin/sh\nexec taskset -c ${BROWSER_CORES} "${CHROME}" "$@"\n`, { mode: 0o755 });

/** The page POSTs here: `hello` once loaded, before it connects; `result` once the fill is checked. */
let page = {};
const collector = createServer((req, res) => {
  let body = "";
  req.on("data", (c) => (body += c));
  req.on("end", () => {
    if (req.url === "/hello") page.hello?.();
    if (req.url === "/filled") page.filled?.();
    if (req.url === "/result") page.result?.(JSON.parse(body));
    res.writeHead(200, { "Access-Control-Allow-Origin": "*" }).end();
  });
});
await new Promise((r) => collector.listen(0, "127.0.0.1", r));
const FIREFOX_PREFS = [["browser.shell.checkDefaultBrowser", false], ["browser.aboutwelcome.enabled", false],
  ["datareporting.policy.dataSubmissionEnabled", false], ["browser.startup.homepage_override.mstone", "ignore"],
  ["app.update.disabledForTesting", true], ["toolkit.telemetry.reportingpolicy.firstRun", false]];

/** Chromium through Playwright, Firefox as the stock build; the slow CPU on the browser's whole tree from the page's hello. */
async function inBrowser(engine, url, throttle, errors, threads = {}) {
  url += `&post=${encodeURIComponent(`http://127.0.0.1:${collector.address().port}/`)}`;
  let stop = () => {};
  let pid = null;
  const result = new Promise((resolve, reject) => {
    page = { hello: () => { stop = throttleTree(pid, throttle); threads.before = workerThreads(pid); },
      filled: () => (threads.after = workerThreads(pid)), result: resolve };
    setTimeout(() => reject(new Error("no result in 600 s")), 600000);
  });
  result.catch(() => {}); // awaited below unless the page never loaded
  if (engine === "chromium") {
    const browser = await chromium.launchServer({ executablePath: `${T}/chrome.sh` });
    const client = await chromium.connect(browser.wsEndpoint());
    const tab = await client.newPage();
    tab.on("pageerror", (e) => errors.push(e.message));
    pid = browser.process().pid;
    try {
      await tab.goto(url);
      return await result;
    } finally {
      stop();
      page = {};
      await client.close();
      await browser.close();
    }
  }
  if (engine !== "firefox") throw new Error(`unknown engine ${engine}`);
  const dir = mkdtempSync(path.join(T, "ff-"));
  writeFileSync(path.join(dir, "user.js"), FIREFOX_PREFS.map(([k, v]) => `user_pref(${JSON.stringify(k)}, ${JSON.stringify(v)});`).join("\n"));
  const proc = spawn("taskset", ["-c", BROWSER_CORES, process.env.FIREFOX_PATH, "--headless", "--no-remote", "--profile", dir, url],
    { env: { ...process.env, MOZ_CRASHREPORTER_DISABLE: "1" }, stdio: ["ignore", "ignore", "pipe"], detached: true });
  pid = proc.pid;
  let stderr = "";
  proc.stderr.on("data", (c) => (stderr = (stderr + c).slice(-2000)));
  try {
    return await Promise.race([result, new Promise((_, reject) => proc.once("exit", (c) => reject(new Error(`firefox exited ${c}: ${stderr}`))))]);
  } finally {
    stop();
    page = {};
    const gone = new Promise((r) => proc.once("exit", r));
    // A process group of its own: a launcher script, Firefox and its content processes go together.
    process.kill(-proc.pid, "SIGKILL");
    await gone;
    await new Promise((r) => setTimeout(r, 300));
    rmSync(dir, { recursive: true, force: true }); // a profile is ~40 MB: a run's visits would fill the disk
  }
}

const TICK_MS = 1000 / Number(execFileSync("getconf", ["CLK_TCK"]));
/** Decode pacing: each dedicated worker thread under `root`, by tid — CPU ms (utime + stime) and voluntary switches. */
function workerThreads(root) {
  const parent = new Map();
  for (const p of readdirSync("/proc").filter((d) => /^\d+$/.test(d))) {
    try { parent.set(Number(p), Number(readFileSync(`/proc/${p}/stat`, "utf8").split(") ")[1].split(" ")[1])); } catch { /* gone */ }
  }
  const under = (p) => { for (let q = p; q > 1; q = parent.get(q)) if (q === root) return true; return false; };
  const out = new Map();
  for (const p of [...parent.keys()].filter(under)) {
    let tasks = [];
    try { tasks = readdirSync(`/proc/${p}/task`); } catch { /* gone */ }
    for (const t of tasks) {
      try {
        const task = `/proc/${p}/task/${t}`;
        if (!readFileSync(`${task}/comm`, "utf8").startsWith("DedicatedWorker")) continue;
        const f = readFileSync(`${task}/stat`, "utf8").split(") ")[1].split(" ");
        const wakes = Number(/^voluntary_ctxt_switches:\s+(\d+)/m.exec(readFileSync(`${task}/status`, "utf8"))[1]);
        out.set(Number(t), { cpuMs: (Number(f[11]) + Number(f[12])) * TICK_MS, wakes });
      } catch { /* gone */ }
    }
  }
  return out;
}

/** Resolves once `url` answers; throws if `child` exits first or nothing answers within `ms`. */
async function listening(url, child, ms) {
  let exited = null;
  child.once("exit", (code, signal) => (exited = code ?? signal));
  const deadline = Date.now() + ms;
  while (exited === null) {
    try {
      await fetch(url, { method: "HEAD", signal: AbortSignal.timeout(Math.max(1, deadline - Date.now())) });
      return;
    } catch {
      if (Date.now() >= deadline) throw new Error(`${url}: not answering after ${ms} ms`);
    }
    await new Promise((r) => setTimeout(r, 50));
  }
  throw new Error(`${url}: its server exited (${exited}) before answering`);
}

const HTTP = port();
const http = spawn("python3", ["server/dev-server.py", "--port", String(HTTP)], { cwd: SERVE, stdio: "ignore" });
process.on("exit", () => http.kill());
await listening(`http://127.0.0.1:${HTTP}/`, http, 30000);

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; if (re.test(out)) resolve(); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

async function visit(engine, set, variant, linkName, impairment, throttle, round) {
  const [variantName, orderName = "seq"] = variant.split("@");
  const a = variantOf(set, variantName);
  const fill = Number(FILL ?? a.fill ?? a.entries);
  if (fill + AFTER > a.entries || (AFTER && (a.opts.groupLength || a.opts.decoder.layers))) throw new Error(`${set.name} ${variantName}: ${fill} + ${AFTER} asks`);
  const need = useful(set);
  const flip = (t) => (MUTATE === "truth" ? t.replace(/^./, (c) => (c === "0" ? "1" : "0")) : t);
  const truth = (a.truth ?? set.truth).map(flip);
  const previewTruth = a.previewTruth?.map(flip);
  const middleTruth = a.middleTruth?.map(flip);
  const srv = port();
  const relayPort = port();
  const ccTrace = CC_TRACE && path.resolve(CC_TRACE, `${round}-${linkName}-${impairment}-${throttle}x-${variant}.jsonl`);
  if (ccTrace) { mkdirSync(CC_TRACE, { recursive: true }); rmSync(ccTrace, { force: true }); }
  const server = spawn("taskset", ["-c", BROWSER_CORES, path.join(RELEASE, "series-server"), "--port", String(srv), "--bind", "127.0.0.1",
    "--series", pack(set, a.ext, a.serverEntries ?? a.entries, a.codec), "--cert-pem", `${T}/cert.pem`, "--key-pem", `${T}/key.pem`,
    ...(a.congestion ? ["--congestion", a.congestion] : []), ...(a.initialWindow ? ["--initial-window-bytes", String(a.initialWindow)] : [])],
    { stdio: ["ignore", "pipe", "ignore"], env: { ...process.env, ...(ccTrace && { WTPACS_CC_TRACE: ccTrace }) } });
  let serverOut = "";
  server.stdout.on("data", (d) => (serverOut += d));
  await started(server, /transport=.*\n/);
  if (ccTrace && !existsSync(ccTrace)) throw new Error(`no ${ccTrace}: the server was built without --features telemetry`);
  // The controller the server says it runs, not the one asked for: Cubic is the one it leaves unprinted.
  const ran = /congestion=([\w-]+)/.exec(serverOut)?.[1] ?? "cubic";
  if (ran !== (a.congestion ?? "cubic-restart")) throw new Error(`${variantName}: the server runs ${ran}, not ${a.congestion}`);
  const window = Number(/initial_window=(\d+)/.exec(serverOut)?.[1] ?? 0) || undefined;
  if (window !== a.initialWindow) throw new Error(`${variantName}: the server's initial window is ${window ?? "quinn's"}, not ${a.initialWindow}`);
  const [oneWay, linkArgs] = link(linkName, impairment);
  const relay = spawn("chrt", ["-f", "50", "taskset", "-c", RIG_CORE, "python3", "lab/scripts/link_impair.py", "--udp", `${relayPort}:${srv}`,
    "--seed", String(round), "--delay-ms", String(oneWay), ...linkArgs, "--self-timing"], { cwd: ROOT });
  let relayLog = "";
  relay.stdout.on("data", (d) => (relayLog += d));
  relay.stderr.on("data", (d) => (relayLog += d));
  await new Promise((r) => setTimeout(r, 500));
  if (!/READY/.test(relayLog)) await started(relay, /READY/);

  const errors = [];
  const q = new URLSearchParams({ opts: JSON.stringify(a.opts), fill, after: AFTER, wt: `https://127.0.0.1:${relayPort}/`, hash: HASH,
    ...(orderName === "prio" ? { asks: need.join(",") } : {}), ...(MUTATE === "sample" ? { mutate: "sample" } : {}),
    // The viewer: the product's page on the variant's metadata, and both pages timed from navigation.
    ...(a.viewer && { metadata: `/${FRAMES}/${set.name}/${a.viewer}` }), ...(arg("--origin") && { origin: arg("--origin") }) });
  let r = null;
  const threads = {};
  try {
    r = await inBrowser(engine, `http://127.0.0.1:${HTTP}/${a.viewer ? "client/viewer/index.html" : "lab/av1/delivery/top-first/index.html"}?${q}`, throttle, errors, threads);
    if (r.error) throw new Error(r.error);
  } catch (e) {
    errors.push(String(e.message).split("\n")[0]);
    r = null;
  }
  const exited = new Promise((res) => relay.once("exit", res));
  relay.kill("SIGTERM");
  await exited;
  server.kill();

  const late = relayLog.match(/self-timing packets \d+ late p50 [\d.]+ p99 ([\d.]+)/g)?.pop();
  const s2c = relayLog.match(/server->client sent (\d+) lost (\d+)/)?.slice(1).map(Number);
  const row = { round, engine, set: set.name, variant: variant, congestion: ran, initialWindow: window, transport: /transport=(.*)/.exec(serverOut)[1],
    ...(ccTrace && { ccTrace: path.relative(ROOT, ccTrace) }), link: linkName, impairment, throttle,
    oneWayMs: Number(/delay_ms=([\d.]+)/.exec(relayLog)?.[1]), rateKbit: Number(/rate_kbit=([\d.]+)/.exec(relayLog)?.[1]), owed: fill + AFTER, s2c, errors, relayP99: late ? Number(late.split(" p99 ")[1]) : null,
    void: !late || /VOID/.test(relayLog) };
  if (!r?.frames.length && r?.after.length) {
    const exact = r.after.filter((f) => r.sha[f.i] === truth[f.i]).length;
    return { ...row, frames: 0, failures: r.failures.length, failure: r.failures[0]?.reason, exact, afterMs: r.after.map((f) => Math.round(f.ms)) };
  }
  if (!r?.frames.length && !(a.lossy && r?.previews?.length)) return { ...row, frames: 0, exact: 0, failure: r?.failures[0]?.reason };
  if (a.lossy) return { ...row, ...lossyRow(r, set, previewTruth, middleTruth, a.middleAt), ...pool(r.previews, threads) };
  const t = (k, f) => f(...r.frames.map((x) => x[k])) - r.issuedAt;
  // A frame's first picture: its base when one came before its exact frame.
  const shown = new Map(r.frames.map((f) => [f.i, f.page]));
  for (const p of r.previews ?? []) if (!p.late) shown.set(p.i, Math.min(shown.get(p.i) ?? Infinity, p.page));
  // A layered variant owes one preview a frame, and exact frames only under frame indices.
  const previews = previewTruth ? {
    previews: r.previews.length,
    strays: r.frames.filter((f) => !(Number.isInteger(f.i) && f.i >= 0 && f.i < set.frames)).length,
    late: r.previews.filter((p) => p.late).length,
    previewExact: r.previews.filter((p) => p.layer !== "middle" && r.previewSha[p.i] === previewTruth?.[p.i]).length,
    ...(middleTruth && { middleExact: r.previews.filter((p) => p.layer === "middle" && r.previewSha[a.middleAt + p.i] === middleTruth[p.i]).length }),
    firstMs: Math.round(Math.min(...shown.values()) - r.issuedAt),
    firstExactMs: Math.round(t("page", Math.min)),
    shownMs: Math.round(Math.max(...shown.values()) - r.issuedAt),
  } : {};
  return {
    ...row,
    frames: r.frames.length,
    failures: r.failures.length,
    failure: r.failures[0]?.reason,
    exact: [...r.frames, ...r.after].filter((f) => r.sha[f.i] === truth[f.i]).length,
    checked: r.frames.filter((f) => f.exact === true).length,
    paths: r.checked,
    afterMs: r.after.map((f) => Math.round(f.ms)),
    resumes: r.resumes,
    survived: r.quiet?.filter((q) => q.survived).map((q) => Math.round(q.survived)),
    closedAfter: r.quiet?.filter((q) => q.closedAfter).map((q) => Math.round(q.closedAfter)),
    firstMs: Math.round(r.firstShown ? r.firstShown - r.issuedAt : t("page", Math.min)),
    receivedMs: Math.round(t("lastByte", Math.max)),
    decodedMs: Math.round(t("page", Math.max)),
    centreMs: Math.round(shown.get(need[0]) - r.issuedAt),
    ...pool(r.frames, threads),
    usefulMs: Math.round(Math.max(...need.map((i) => shown.get(i) ?? Infinity)) - r.issuedAt),
    ...previews,
    ...(PER_FRAME && { exactMs: framesMs(r.frames.map((f) => [f.i, f.page]), r.issuedAt, set.frames),
      previewMs: framesMs((r.previews ?? []).filter((p) => !p.late && p.layer !== "middle").map((p) => [p.i, p.page]), r.issuedAt, set.frames),
      ...layered(r, set) }),
  };
}

/** Per layer, each frame's time on the page and decode ms (decodeEnd − decodeStart) and the exact frames' paths. */
function layered(r, set) {
  const previews = (layer) => (r.previews ?? []).filter((p) => (p.layer ?? "base") === layer);
  const ms = (list, f) => { const out = Array(set.frames).fill(null); for (const x of list) if (x.i >= 0 && x.i < set.frames) out[x.i] = f(x); return out; };
  const out = {
    exactDecodeMs: ms(r.frames, (f) => (f.end > f.start ? +(f.end - f.start).toFixed(2) : null)),
    exactPath: ms(r.frames, (f) => f.path ?? null),
    lastByteMs: Math.round(Math.max(...[...r.frames, ...(r.previews ?? [])].map((f) => f.lastByte ?? f.page)) - r.issuedAt),
    wireBytes: [...r.frames, ...(r.previews ?? [])].reduce((n, f) => n + (f.wireBytes ?? 0), 0),
  };
  for (const layer of ["base", "middle"]) {
    const list = previews(layer);
    if (!list.length) continue;
    out[`${layer}Ms`] = ms(list.filter((p) => !p.late), (p) => Math.round(p.page - r.issuedAt));
    out[`${layer}DecodeMs`] = ms(list, (p) => (p.end > p.start ? +(p.end - p.start).toFixed(2) : null));
  }
  return out;
}

/** A lossy-only series: its previews are its pictures, checked against native dav1d; nothing is owed exact. */
function lossyRow(r, set, previewTruth, middleTruth, middleAt) {
  const base = r.previews.filter((p) => p.layer !== "middle");
  const middle = r.previews.filter((p) => p.layer === "middle");
  return {
    frames: 0, exact: 0, owed: 0, failures: r.failures.length, failure: r.failures[0]?.reason, previews: r.previews.length,
    strays: r.frames.length, late: 0,
    previewExact: base.filter((p) => r.previewSha[p.i] === previewTruth[p.i]).length,
    ...(middleTruth && { middleExact: middle.filter((p) => r.previewSha[middleAt + p.i] === middleTruth[p.i]).length }),
    firstMs: Math.round(Math.min(...r.previews.map((p) => p.page)) - r.issuedAt),
    shownMs: Math.round(Math.max(...base.map((p) => p.page)) - r.issuedAt),
    ...(PER_FRAME && layered(r, set)),
  };
}

/** Each frame's time on the page, ms from the fill's issue, by frame index; null where it never came. */
function framesMs(pairs, issuedAt, n) {
  const out = Array(n).fill(null);
  for (const [i, page] of pairs) if (i >= 0 && i < n) out[i] = Math.round(page - issuedAt);
  return out;
}

/**
 * Decode pacing: the decoders' work over the fill. Worker threads by tid, the downloader's first and left out,
 * each counted from the page's hello; and from the frames' stamps, decoders used and busy at once.
 */
function pool(frames, { before, after }) {
  const spans = frames.filter((f) => f.end > f.start).flatMap((f) => [[f.start, 1], [f.end, -1]]).sort((x, y) => x[0] - y[0] || x[1] - y[1]);
  let busy = 0, peak = 0, area = 0;
  for (let k = 0; k < spans.length; k++) {
    busy += spans[k][1];
    peak = Math.max(peak, busy);
    if (k + 1 < spans.length) area += busy * (spans[k + 1][0] - spans[k][0]);
  }
  const out = { decodersUsed: new Set(frames.map((f) => f.decoder)).size, peakBusy: peak, meanBusy: spans.length ? +(area / (spans.at(-1)[0] - spans[0][0])).toFixed(3) : 0 };
  if (!after) return out;
  const decoders = [...after].sort((x, y) => x[0] - y[0]).slice(1)
    .map(([tid, t]) => ({ cpuMs: t.cpuMs - (before?.get(tid)?.cpuMs ?? 0), wakes: t.wakes - (before?.get(tid)?.wakes ?? 0) }));
  return { ...out, threads: decoders.length, cpuMs: decoders.reduce((n, t) => n + t.cpuMs, 0), wakes: decoders.reduce((n, t) => n + t.wakes, 0),
    downloaderCpuMs: after.size ? after.get(Math.min(...after.keys())).cpuMs : null };
}

/** The frames a reader needs first, most needed first. lab/av1/delivery/total-time/README.md §Row ORDER */
function useful(set) {
  if (/^(ffdm|syn2d)_/.test(set.name)) return [2, 3];
  const c = set.frames >> 1;
  return [c, c - 1, c + 1, c - 2, c + 2];
}
/** `seq` fills every frame; `prio` asks the useful ones first, then fills. */
const variants = (set) => set.variantNames.flatMap((a) => ORDERS.map((o) => (o === "seq" ? a : `${a}@${o}`)));

const cells = ENGINES.flatMap((engine) => sets.flatMap((s) => LINKS.flatMap((l) => IMPAIRS.flatMap((impairment) =>
  THROTTLES.map((throttle) => ({ engine, set: s.name, link: l, impairment, throttle }))))));
const rows = [];
for (let round = FIRST; round < FIRST + ROUNDS && !process.argv.includes("--summary"); round++) {
  for (const [k, { engine, set: name, link: l, impairment, throttle }] of order(cells, round).entries()) {
    const set = sets.find((s) => s.name === name);
    let prev = null;
    for (const a of order(variants(set), round + k)) {
      const row = { ...(await visit(engine, set, a, l, impairment, throttle, round)), prev };
      prev = a;
      rows.push(row);
      if (OUT) appendFileSync(OUT, JSON.stringify(row) + "\n");
      console.error(`round ${round} ${engine} ${name} ${l} ${impairment} ${throttle}x ${a}: first ${row.firstMs} useful ${row.usefulMs} received ${row.receivedMs} decoded ${row.decodedMs} ms,` +
        ` exact ${row.exact}/${row.owed}${row.paths && Object.keys(row.paths).length ? ` checked ${row.checked} ${JSON.stringify(row.paths)}` : ""}${row.afterMs?.length ? `, asks after ${row.afterMs.join(" ")} ms` : ""}${row.previews !== undefined ? `, every frame shown ${row.shownMs} ms, previews ${row.previewExact}/${set.frames} as native, ${row.late} late, ${row.strays} stray` : ""}, relay p99 ${row.relayP99}${row.void ? " VOID" : ""}${row.errors.length ? " " + row.errors[0] : ""}${row.failure ? " " + row.failure : ""}`);
    }
  }
}

const med = (a) => { const s = [...a].sort((x, y) => x - y); return s.length % 2 ? s[s.length >> 1] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2; };
const span = (a) => `${med(a).toFixed(0)} [${Math.min(...a)}–${Math.max(...a)}]`;
if (OUT) rows.splice(0, rows.length, ...readFileSync(OUT, "utf8").trim().split("\n").map((l) => JSON.parse(l)));
for (const r of rows) {
  r.impairment ??= "clean";
  r.engine ??= "chromium";
}
const kept = rows.filter((r) => !r.void && r.frames);
const quantile = (a, q) => [...a].sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(q * a.length))];
console.log("ms from the fill's issue: first frame on the page, every frame on the page — median [min–max], n kept; " +
  `÷ ${REF} on every frame, median of rounds paired; frames exact over every visit`);
for (const { engine, set: name, link: l, impairment, throttle } of cells) {
  const set = sets.find((s) => s.name === name);
  const of = (a, from = kept) => from.filter((r) => r.engine === engine && r.set === name && r.link === l && r.impairment === impairment && r.throttle === throttle && r.variant === a);
  const ref = new Map(of(REF).map((r) => [r.round, r.decodedMs]));
  const parts = variants(set).map((a) => {
    const rs = of(a);
    const all = of(a, rows);
    const exact = `${all.reduce((n, r) => n + r.exact, 0)}/${all.reduce((n, r) => n + (r.owed ?? set.frames), 0)}`;
    if (!rs.length) return `${a} none kept, exact ${exact}`;
    let s = `${a} first ${span(rs.map((r) => r.firstMs))}`;
    if (ORDERS.length > 1) s += ` centre ${span(rs.map((r) => r.centreMs))} useful ${span(rs.map((r) => r.usefulMs))}`;
    if (rs[0].previews !== undefined) s += ` shown ${span(rs.map((r) => r.shownMs))} previews ${all.reduce((n, r) => n + (r.previewExact ?? 0), 0)}/${all.length * set.frames} as native`;
    s += ` all ${span(rs.map((r) => r.decodedMs))} n=${rs.length} exact ${exact}`;
    if (all.some((r) => r.checked)) s += ` checked ${all.reduce((n, r) => n + (r.checked ?? 0), 0)}`;
    const after = rs.flatMap((r) => r.afterMs ?? []);
    if (after.length) s += ` ask p50 ${quantile(after, 0.5)} p95 ${quantile(after, 0.95)} max ${Math.max(...after)} (${after.length})`;
    if (rs[0].resumes !== undefined) {
      const survived = rs.flatMap((r) => r.survived ?? []);
      s += ` failed ${all.reduce((n, r) => n + (r.failures ?? 0), 0)}, resumed ${rs.reduce((n, r) => n + r.resumes, 0)} in ${rs.filter((r) => r.resumes).length}` +
        `, silences survived ≥ 1 s ${survived.length} (≥ 3 s ${survived.filter((g) => g >= 3000).length}, max ${survived.length ? Math.max(...survived) : 0} ms)`;
    }
    const d = rs.filter((r) => a !== REF && ref.has(r.round)).map((r) => r.decodedMs / ref.get(r.round));
    if (d.length) s += ` ×${med(d).toFixed(2)} (slower ${d.filter((x) => x > 1).length}/${d.length})`;
    const seq = new Map(of(a.split("@")[0]).map((r) => [r.round, r]));
    const p = rs.filter((r) => a.includes("@") && seq.has(r.round));
    if (p.length) s += ` useful ×${med(p.map((r) => r.usefulMs / seq.get(r.round).usefulMs)).toFixed(2)}` +
      ` all ×${med(p.map((r) => r.decodedMs / seq.get(r.round).decodedMs)).toFixed(3)} of seq (n=${p.length})`;
    return s;
  });
  console.log(`${ENGINES.length > 1 ? `${engine} ` : ""}${name} ${l}${impairment === "clean" ? "" : ` ${impairment}`} ${throttle}x: ${parts.join(" · ")}`);
}
console.log(`VOID, dropped: ${rows.filter((r) => r.void).length} of ${rows.length}`);
rmSync(T, { recursive: true, force: true }); // the packed series, up to 2.3 GB a run
process.exit(0);
