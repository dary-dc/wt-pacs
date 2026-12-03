// Why the slots did not beat transferred frames on the release: frame-slots.mjs's load (a fresh browser, the fill, a cine, a forced
// collection), plus Chromium's memory dumps by allocator at each sample. docs/client/evidence/frame-slots.md §7
//
//   NODE_PATH=$(npm root -g) node lab/viewer/frame-slots-why.mjs DIR ROUNDS CINE_S NAME=TREE[@OPTS_JSON][#SERIES] ... >> rows.jsonl
//     DIR as scripts/demo-series.sh wrote it; TREE a checkout whose scripts/demo-pair.sh serves it; OPTS the page's lab `opts`;
//     SERIES an optimal-quality id (default dbts_b1-q8-g1), or `exact:ID` to serve ID's exact HTJ2K series alone
//   CDP=http://127.0.0.1:9222 drives a phone's Chrome instead (adb forward tcp:9222 localabstract:chrome_devtools_remote; adb reverse
//     tcp:8765 tcp:8765; DIAL=the laptop's address): no PSS and no forced collection there, the dumps alone. frame-slots.md §7.4
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { execFileSync, spawn } from "node:child_process";
import { createRequire } from "node:module";

const [DIR, ROUNDS = "3", CINE_S = "30", ...named] = process.argv.slice(2);
const ARMS = named.map((a) => {
  const [name, rest] = a.split("=");
  const [treeOpts, series = "dbts_b1-q8-g1"] = rest.split("#");
  const [tree, opts] = treeOpts.split("@");
  return { name, tree, opts: opts ? JSON.parse(opts) : null, series };
});
const SAMPLE_MS = 3000;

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
async function serve(tree, series) {
  if (served === `${tree} ${series}`) return;
  pair?.kill("SIGTERM");
  await new Promise((r) => setTimeout(r, 1500));
  const exact = series.startsWith("exact:") && series.slice(6);
  // From a file: under `bash -c` the script's own command line would match its pkill.
  if (exact) writeFileSync(`${tmpdir()}/why-exact.sh`, serveExact);
  pair = exact
    ? spawn("bash", [`${tmpdir()}/why-exact.sh`, DIR, exact], { cwd: tree, stdio: ["ignore", "pipe", "inherit"] })
    : spawn("scripts/demo-pair.sh", [DIR, series], { cwd: tree, stdio: ["ignore", "pipe", "inherit"] });
  await new Promise((resolve, reject) => {
    pair.stdout.on("data", (d) => /ready/.test(String(d)) && resolve());
    pair.on("exit", (c) => reject(new Error(`server exited ${c}`)));
    setTimeout(resolve, 20000);
  });
  served = `${tree} ${series}`;
}

/** An exact series alone, as demo-pair.sh serves an optimal-quality one without its pair. */
const serveExact = `
set -euo pipefail
DIR=$1 ID=$2 RUN=target/why-exact SERVER="\${CARGO_TARGET_DIR:-target}/release/series-server"
pkill -f 'release/series-server --port 443[34] ' || true; pkill -f 'server/dev-server.py --port 8765 ' || true
./server/scripts/gen_dev_cert.sh --if-needed; mkdir -p $RUN
python3 -c 'import json; c=json.load(open("client/dev-transport.json"))["cert_sha256"]; json.dump({"wt_url":"https://127.0.0.1:4433/","cert_sha256":c},open("'$RUN'/t.json","w"))'
trap 'kill $(jobs -p) 2>/dev/null' EXIT INT TERM
"$SERVER" --port 4433 --series "$DIR/$ID.sbnd" --cert-pem server/dev-cert/cert.pem --key-pem server/dev-cert/key.pem >$RUN/s.log 2>&1 &
python3 server/dev-server.py --port 8765 --metadata "$DIR/$ID.metadata.json" --transport $RUN/t.json >$RUN/h.log 2>&1 &
until grep -q transport= $RUN/s.log && grep -q port=8765 $RUN/h.log; do sleep 0.1; done
echo ready; wait -n`;

const { chromium } = createRequire(import.meta.url)("playwright");

/** The allocators kept from a dump: the top level, and partition_alloc's and v8's second. */
const KEPT = /^(?:[^/]+|partition_alloc\/partitions\/[^/]+|v8\/[^/]+|v8\/workers\/[^/]+)$/;

const MAIN = { CrRendererMain: "renderer", Renderer: "renderer", CrGpuMain: "gpu", "GPU Process": "gpu" };

/** Each process kind's allocator sizes in MiB at the `nth` dump: a process's dumps in time order, their ids being no guide. */
function allocators(events, nth) {
  const names = {};
  // Each process by its main thread's name: the trace does not always carry process names.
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

async function load(arm, round, k) {
  await serve(arm.tree, arm.series);
  const browser = process.env.CDP ? await chromium.connectOverCDP(process.env.CDP) : await chromium.launch({ args: [`--js-flags=--expose-gc ${process.env.WHY_JSFLAGS ?? ""}`] });
  const cdp = await browser.newBrowserCDPSession();
  const events = [];
  cdp.on("Tracing.dataCollected", (e) => events.push(...e.value));
  await cdp.send("Tracing.start", { traceConfig: { includedCategories: ["disabled-by-default-memory-infra"], excludedCategories: ["*"], memoryDumpConfig: { triggers: [] } } });
  const page = process.env.CDP ? await browser.contexts()[0].newPage() : await browser.newPage({ viewport: { width: 1024, height: 768 } });
  const opts = arm.opts ? `&opts=${encodeURIComponent(JSON.stringify(arm.opts))}` : "";
  // A tree patched with frame-slots-why-log.patch logs each decode's slot wait and time; kept in the row.
  const logged = [];
  const hear = (m) => /^why(-wc|-av1)? /.test(m.text()) && logged.push({ what: m.text().split(" ")[0], ...JSON.parse(m.text().split(" ").slice(1).join(" ")) });
  page.on("console", hear);
  page.on("worker", (w) => w.on("console", hear));
  const t0 = Date.now();
  await page.goto(`http://127.0.0.1:8765/?load=${k}${opts}`);
  await page.waitForFunction(() => /fill \d+ ms|error:/.test(document.getElementById("status")?.textContent ?? ""), null, { timeout: 180000 });
  const status = () => page.evaluate(() => document.getElementById("status").textContent);
  const decoded = (s) => [...s.matchAll(/(?:exact|not exact|no digest) (\d+)/g)].reduce((sum, m) => sum + Number(m[1]), 0);
  const samples = [];
  const sample = async (phase) => {
    const s = await status();
    const { success } = await cdp.send("Tracing.requestMemoryDump", { levelOfDetail: "light" });
    samples.push({ phase, s: (Date.now() - t0) / 1000, renderer: pss("renderer"), gpu: pss("gpu-process"), decoded: decoded(s), dumped: success });
  };
  await sample("filled");
  const line = await status();
  const row = { round, load: k, arm: arm.name, tree: execFileSync("git", ["rev-parse", "--short=9", "HEAD"], { cwd: arm.tree }).toString().trim(), opts: arm.opts, series: arm.series,
    fillMs: Number(line.match(/fill (\d+) ms/)?.[1] ?? NaN), routes: line.match(/av1-\w+|htj2k\w*/g) ?? [], error: line.match(/error: (.*)/)?.[1] ?? null, samples };
  if (!row.error && Number(CINE_S) > 0) {
    await page.evaluate(() => document.getElementById("cine").click());
    const until = Date.now() + 1000 * Number(CINE_S);
    while (Date.now() < until) {
      await page.waitForTimeout(SAMPLE_MS);
      await sample("cine");
    }
    await page.evaluate(() => document.getElementById("cine").click());
    await page.waitForTimeout(5000);
    await sample("after");
    const collect = () => typeof gc === "function" && gc();
    await page.evaluate(collect);
    for (const w of page.workers()) await w.evaluate(collect).catch(() => {});
    await page.waitForTimeout(2000);
    await sample("gc");
  }
  const done = new Promise((r) => cdp.once("Tracing.tracingComplete", r));
  await cdp.send("Tracing.end");
  await done;
  samples.forEach((s, i) => (s.allocators = allocators(events, i)));
  if (logged.length) row.decodes = logged;
  await (process.env.CDP ? page.close() : browser.close());
  return row;
}

let k = 0;
for (let round = 0; round < Number(ROUNDS); round++) {
  // Interleaved: each arm once a round, the order rotated by the round and reversed in odd rounds.
  const order = ARMS.map((_, i) => ARMS[(i + round) % ARMS.length]);
  if (round % 2) order.reverse();
  for (const arm of order) console.log(JSON.stringify(await load(arm, round, k++)));
}
pair?.kill("SIGTERM");
