// The copy out of the browser's AV1 decoder, through the product's page: a fresh browser a load, the fill, the decodes' mean, a
// cine with Chromium's memory dumps every 3 s, 5 s after it and after a forced collection; in round 0 a further load a cell posts the held frames' digests.
// docs/client/evidence/copying-a-frame-out-of-the-decoder.md
//
//   NODE_PATH=$(npm root -g) node lab/viewer/frame-copy.mjs DIR ROUNDS CINE_S SERIES[,SERIES...] NAME[@OPTS_JSON] ... >> rows.jsonl
//     run from the tree it serves; DIR as scripts/demo-series.sh wrote it; OPTS the page's lab `opts`; CINE_S 0 times the fill alone
//   CDP=http://127.0.0.1:9222 drives a phone's Chrome instead (python3 lab/phone/devtools.py --adb adb --package PKG forward; adb reverse
//     tcp:8765 tcp:8765; adb reverse tcp:8790 tcp:8790; DIAL=the laptop's Wi-Fi address): no PSS there, the dumps alone
import { createServer } from "node:http";
import { readdirSync, readFileSync } from "node:fs";
import { execFileSync, spawn } from "node:child_process";
import { createRequire } from "node:module";

const [DIR, ROUNDS = "3", CINE_S = "90", SETS = "dbts_b1-q8-g1", ...named] = process.argv.slice(2);
const ARMS = named.map((a) => {
  const [name, opts] = a.split("@");
  return { name, opts: opts ? JSON.parse(opts) : {} };
});
const SAMPLE_MS = 3000;
const POST = 8790;
const TREE = execFileSync("git", ["rev-parse", "--short=9", "HEAD"]).toString().trim();
const { chromium } = createRequire(import.meta.url)("playwright");

/** PSS in MiB of every Chromium process of a kind (`renderer`, `gpu-process`); null for a phone's. */
function pss(kind) {
  if (process.env.CDP) return null;
  let mib = 0;
  for (const pid of readdirSync("/proc").filter((d) => /^\d+$/.test(d))) {
    try {
      if (!readFileSync(`/proc/${pid}/cmdline`, "utf8").includes(`--type=${kind}`)) continue;
      mib += Number(readFileSync(`/proc/${pid}/smaps_rollup`, "utf8").match(/^Pss:\s+(\d+)/m)[1]) / 1024;
    } catch {}
  }
  return Math.round(mib);
}

let served = null;
let pair = null;
async function serve(series) {
  if (served === series) return;
  pair?.kill("SIGTERM");
  await new Promise((r) => setTimeout(r, 1500));
  pair = spawn("scripts/demo-pair.sh", [DIR, series], { stdio: ["ignore", "pipe", "inherit"] });
  await new Promise((resolve, reject) => {
    pair.stdout.on("data", (d) => /ready/.test(String(d)) && resolve());
    pair.on("exit", (c) => reject(new Error(`server exited ${c}`)));
    setTimeout(resolve, 20000);
  });
  served = series;
}

/** The page's posts under `?post`, the next `result` awaited by `posted()`. */
let heard = null;
createServer((req, res) => {
  let body = "";
  req.on("data", (d) => (body += d));
  req.on("end", () => {
    res.writeHead(200, { "access-control-allow-origin": "*" }).end();
    if (req.url.endsWith("result")) heard?.(JSON.parse(body));
  });
}).listen(POST);
const posted = () => new Promise((r) => (heard = r));

/** The allocators kept from a dump: the top level, and partition_alloc's and v8's second. */
const KEPT = /^(?:[^/]+|partition_alloc\/partitions\/[^/]+|v8\/[^/]+|v8\/workers\/[^/]+)$/;
const MAIN = { CrRendererMain: "renderer", Renderer: "renderer", CrGpuMain: "gpu", "GPU Process": "gpu" };

/** Each process kind's allocator sizes in MiB at the `nth` dump: a process's dumps in time order, their ids being no guide. */
function allocators(events, nth) {
  const names = {};
  for (const e of events) if (e.ph === "M" && MAIN[e.args?.name]) names[e.pid] = MAIN[e.args.name];
  const out = {};
  const byPid = {};
  for (const e of events) if (e.ph === "v") (byPid[e.pid] ??= []).push(e);
  for (const [pid, list] of Object.entries(byPid)) {
    const kind = names[pid];
    if (!kind) continue;
    const into = (out[kind] ??= {});
    // A process writes each dump as two events, its totals and its allocators.
    const nthOf = (has) => list.filter(has).sort((a, b) => a.ts - b.ts)[nth]?.args.dumps;
    const totals = nthOf((e) => e.args.dumps.process_totals)?.process_totals ?? {};
    if (totals.private_footprint_bytes) into.footprint = (into.footprint ?? 0) + parseInt(totals.private_footprint_bytes, 16) / 1048576;
    for (const [k, v] of Object.entries(nthOf((e) => e.args.dumps.allocators)?.allocators ?? {})) {
      const size = v.attrs?.size?.value;
      if (!size || !KEPT.test(k)) continue;
      const key = k.replace(/^v8\/workers\/.*/, "v8/workers");
      into[key] = (into[key] ?? 0) + parseInt(size, 16) / 1048576;
    }
  }
  for (const m of Object.values(out)) for (const k in m) m[k] = Math.round(m[k]);
  return out;
}

// A phone reaches both pages through adb reverse; DIAL reaches scripts/demo-pair.sh, which the page dials the servers at.
const host = "127.0.0.1";
const optsOf = (arm) => `&opts=${encodeURIComponent(JSON.stringify(arm.opts))}`;
const newPage = async (browser) => (process.env.CDP ? browser.contexts()[0].newPage() : browser.newPage({ viewport: { width: 1024, height: 768 } }));
const launch = () => (process.env.CDP ? chromium.connectOverCDP(process.env.CDP) : chromium.launch({ args: ["--js-flags=--expose-gc"] }));

/** The fill, the decodes' mean from `?telemetry=1` once it has caught up, then the cine with a dump every SAMPLE_MS. */
async function load(arm, series, round, k) {
  await serve(series);
  const browser = await launch();
  const cdp = await browser.newBrowserCDPSession();
  const events = [];
  cdp.on("Tracing.dataCollected", (e) => events.push(...e.value));
  await cdp.send("Tracing.start", { traceConfig: { includedCategories: ["disabled-by-default-memory-infra"], excludedCategories: ["*"], memoryDumpConfig: { triggers: [] } } });
  const page = await newPage(browser);
  const t0 = Date.now();
  await page.goto(`http://${host}:8765/?load=${k}&telemetry=1${optsOf(arm)}`);
  await page.waitForFunction(() => /fill \d+ ms|error:/.test(document.getElementById("status")?.textContent ?? ""), null, { timeout: 180000 });
  const status = () => page.evaluate(() => document.getElementById("status").textContent);
  const samples = [];
  const sample = async (phase) => {
    const { success } = await cdp.send("Tracing.requestMemoryDump", { levelOfDetail: "light" });
    samples.push({ phase, s: (Date.now() - t0) / 1000, renderer: pss("renderer"), gpu: pss("gpu-process"), dumped: success });
  };
  await sample("filled");
  const line = await status();
  // The panel polls once a second: two polls after the fill, nothing decoding, its mean is the fill's.
  await page.waitForTimeout(2200);
  const telemetry = await page.evaluate(() => document.getElementById("telemetry").textContent);
  const row = { round, load: k, arm: arm.name, opts: arm.opts, series, tree: TREE, fillMs: Number(line.match(/fill (\d+) ms/)?.[1] ?? NaN),
    decodeMs: Number(telemetry.match(/decode: (?:view|level|exact) (\d+) ms/)?.[1] ?? NaN), routes: line.match(/av1-\w+|htj2k\w*/g) ?? [], error: line.match(/error: (.*)/)?.[1] ?? null, samples };
  if (!row.error && Number(CINE_S) > 0) {
    await page.evaluate(() => document.getElementById("cine").click());
    const until = Date.now() + 1000 * Number(CINE_S);
    while (Date.now() < until) {
      await page.waitForTimeout(SAMPLE_MS);
      await sample("cine");
    }
    await page.evaluate(() => document.getElementById("cine").click());
    row.cineStatus = await status();
    await page.waitForTimeout(5000);
    await sample("after");
    if (!process.env.CDP) {
      const collect = () => typeof gc === "function" && gc();
      await page.evaluate(collect);
      for (const w of page.workers()) await w.evaluate(collect).catch(() => {});
      await page.waitForTimeout(2000);
      await sample("gc");
    }
  }
  const done = new Promise((r) => cdp.once("Tracing.tracingComplete", r));
  await cdp.send("Tracing.end");
  await done;
  samples.forEach((s, i) => (s.allocators = allocators(events, i)));
  await (process.env.CDP ? page.close() : browser.close());
  return row;
}

/** The fill under the lab's `?post`: the held frames' SHA-256, taken where they are held. lab/viewer/levers.js */
async function digests(arm, series, k) {
  await serve(series);
  const browser = await launch();
  const page = await newPage(browser);
  const result = posted();
  await page.goto(`http://${host}:8765/?load=${k}&post=${encodeURIComponent(`http://${host}:${POST}/`)}${optsOf(arm)}`);
  const r = await Promise.race([result, new Promise((_, no) => setTimeout(() => no(new Error("no result in 120 s")), 120000))]);
  await (process.env.CDP ? page.close() : browser.close());
  return { kind: "digests", load: k, arm: arm.name, opts: arm.opts, series, tree: TREE, fillMs: r.fillMs, error: r.error ?? null, failures: r.failures, sha: r.sha };
}

let k = 0;
for (let round = 0; round < Number(ROUNDS); round++) {
  for (const series of SETS.split(",")) {
    // Interleaved: each arm once a round and set, the order rotated by the round and reversed in odd rounds.
    const order = ARMS.map((_, i) => ARMS[(i + round) % ARMS.length]);
    if (round % 2) order.reverse();
    for (const arm of order) console.log(JSON.stringify(await load(arm, series, round, k++)));
    if (round === 0) for (const arm of ARMS) console.log(JSON.stringify(await digests(arm, series, k++)));
  }
}
pair?.kill("SIGTERM");
process.exit(0);
