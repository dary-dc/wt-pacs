// Renderer memory over one load of the viewer, with a cine after the fill: a fresh browser a load, arms interleaved.
// docs/client/evidence/navigation-memory.md §7
//
//   NODE_PATH=$(npm root -g) node lab/viewer/memory-churn.mjs DIR ROUNDS [ARM ...] >> rows.jsonl
//     DIR as scripts/demo-series.sh wrote it; an ARM is name=SERIES:CINE_SECONDS[:PIXELS], PIXELS the lab's `pixels`, default the §7 arms
import { readdirSync, readFileSync } from "node:fs";
import { spawn } from "node:child_process";
import { createRequire } from "node:module";

const [DIR, ROUNDS = "3", ...named] = process.argv.slice(2);
const ARMS = (named.length ? named : [
  "off=dbts_b1-q8-g1:0:shared", "cine10=dbts_b1-q8-g1:10:shared", "cine30=dbts_b1-q8-g1:30:shared", "cine90=dbts_b1-q8-g1:90:shared",
  "transfer90=dbts_b1-q8-g1:90:transfer", "g8-cine90=dbts_b1-q8-g8:90:shared", "whole-cine90=dbts_a1-q8-g1-cut:90:shared",
]).map((a) => {
  const [name, rest] = a.split("=");
  const [series, cine, pixels] = rest.split(":");
  return { name, series, cine: Number(cine), pixels: pixels ?? null };
});
/** The cine-off arm waits as long as the middle cine, so its rows span the same time. */
const IDLE_S = 30;
const SAMPLE_MS = 2000;
/** PSS, MiB, past which a load stops early: the container has 15 GiB. */
const CAP_MIB = 10 * 1024;

/** Each renderer's proportional set size in MiB. */
function renderers() {
  const out = [];
  for (const pid of readdirSync("/proc").filter((d) => /^\d+$/.test(d))) {
    try {
      if (!readFileSync(`/proc/${pid}/cmdline`, "utf8").includes("--type=renderer")) continue;
      const pss = Number(readFileSync(`/proc/${pid}/smaps_rollup`, "utf8").match(/^Pss:\s+(\d+)/m)[1]);
      out.push({ pid: Number(pid), mib: Math.round(pss / 1024) });
    } catch {}
  }
  return out;
}

/** The host's busy share since the last call, 0 to 1 over every core: /proc/stat's first line. */
let lastCpu = null;
function busy() {
  const t = readFileSync("/proc/stat", "utf8").split("\n")[0].trim().split(/\s+/).slice(1).map(Number);
  const [total, idle] = [t.reduce((a, b) => a + b, 0), t[3] + t[4]];
  const share = lastCpu && 1 - (idle - lastCpu.idle) / (total - lastCpu.total);
  lastCpu = { total, idle };
  return share && Math.round(share * 100) / 100;
}

let served = null;
let pair = null;
async function serve(series) {
  if (served === series) return;
  pair?.kill("SIGTERM");
  await new Promise((r) => setTimeout(r, 1000));
  pair = spawn("scripts/demo-pair.sh", [DIR, series], { stdio: ["ignore", "pipe", "inherit"] });
  await new Promise((resolve, reject) => {
    pair.stdout.on("data", (d) => /8765/.test(String(d)) && resolve());
    pair.on("exit", (c) => reject(new Error(`demo-pair exited ${c}`)));
    setTimeout(resolve, 20000);
  });
  served = series;
}

const { chromium } = createRequire(import.meta.url)("playwright");

async function load(arm, round, k) {
  await serve(arm.series);
  const browser = await chromium.launch({ args: ["--js-flags=--expose-gc"] });
  const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
  const opts = arm.pixels ? `&opts=${encodeURIComponent(JSON.stringify({ pixels: arm.pixels }))}` : "";
  const t0 = Date.now();
  await page.goto(`http://127.0.0.1:8765/?load=${k}${opts}`);
  await page.waitForFunction(() => /fill \d+ ms|error:/.test(document.getElementById("status")?.textContent ?? ""), null, { timeout: 180000 });
  const status = () => page.evaluate(() => document.getElementById("status").textContent);
  /** Frames decoded and delivered since the load began: the status line's exact, not exact and no-digest counts. */
  const decoded = (s) => [...s.matchAll(/(?:exact|not exact|no digest) (\d+)/g)].reduce((sum, m) => sum + Number(m[1]), 0);
  const samples = [];
  const sample = async (phase) => {
    const s = await status();
    const r = renderers();
    const row = { phase, s: (Date.now() - t0) / 1000, busy: busy(), mib: r.reduce((a, p) => a + p.mib, 0), decoded: decoded(s), frame: Number(s.match(/frame (\d+)/)?.[1]), renderers: r };
    samples.push(row);
    return row;
  };
  const first = await sample("filled");
  const line = await status();
  const ms = (what) => Number(line.match(new RegExp(`${what} (\\d+) ms`))?.[1] ?? NaN);
  const row = { round, load: k, arm: arm.name, series: arm.series, cine: arm.cine, pixels: arm.pixels, fill: first.decoded,
    fillMs: ms("fill"), firstMs: ms("first picture"), error: line.match(/error: (.*)/)?.[1] ?? null, samples };
  let capped = false;
  if (!row.error) {
    if (arm.cine) await page.evaluate(() => document.getElementById("cine").click());
    const until = Date.now() + 1000 * (arm.cine || IDLE_S);
    while (Date.now() < until && !capped) {
      await page.waitForTimeout(SAMPLE_MS);
      capped = (await sample(arm.cine ? "cine" : "idle")).mib > CAP_MIB;
    }
    if (arm.cine) await page.evaluate(() => document.getElementById("cine").click());
    await page.waitForTimeout(5000);
    await sample("after");
    // A collection forced in the page and in every worker: what is left is held, not merely uncollected.
    await page.evaluate(() => gc());
    for (const w of page.workers()) await w.evaluate(() => gc()).catch(() => {});
    await page.waitForTimeout(2000);
    await sample("gc");
    row.workers = page.workers().length;
  }
  row.capped = capped;
  await browser.close();
  return row;
}

let k = 0;
for (let round = 0; round < Number(ROUNDS); round++) {
  // Interleaved: each round every arm once, the order reversed in odd rounds and rotated by the round.
  const order = ARMS.map((_, i) => ARMS[(i + round) % ARMS.length]);
  if (round % 2) order.reverse();
  for (const arm of order) console.log(JSON.stringify(await load(arm, round, k++)));
}
pair?.kill("SIGTERM");
