// The slots against the release and against transferred frames: memory over a load with a cine, the fill, the first picture, and the
// lab's scroll at 25 a second. A fresh browser a load, each tree served in turn, arms interleaved. docs/client/evidence/frame-slots.md §4
//
//   NODE_PATH=$(npm root -g) node lab/viewer/frame-slots.mjs DIR ROUNDS NAME=TREE[:PIXELS] ... >> rows.jsonl
//     DIR as scripts/demo-series.sh wrote it; TREE a checkout whose scripts/demo-pair.sh serves it; PIXELS the lab's `pixels`
import { readdirSync, readFileSync } from "node:fs";
import { createServer } from "node:http";
import { execFileSync, spawn } from "node:child_process";
import { createRequire } from "node:module";

const [DIR, ROUNDS = "6", ...named] = process.argv.slice(2);
const ARMS = named.map((a) => {
  const [name, rest] = a.split("=");
  const [tree, pixels] = rest.split(":");
  return { name, tree, pixels: pixels ?? null };
});
/** The cells: two cines, the series past its window and one held whole, and the scroll on the series held whole. */
const CELLS = [
  { cell: "cine-past", series: "dbts_b1-q8-g1", cine: 30 },
  { cell: "cine-whole", series: "dbts_a1-q8-g1-cut", cine: 30 },
  { cell: "scroll", series: "dbts_a1-q8-g1-cut", scroll: true },
];
const SAMPLE_MS = 2000;
const CAP_MIB = 10 * 1024;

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
async function serve(tree, series) {
  if (served === `${tree} ${series}`) return;
  pair?.kill("SIGTERM");
  await new Promise((r) => setTimeout(r, 1000));
  pair = spawn("scripts/demo-pair.sh", [DIR, series], { cwd: tree, stdio: ["ignore", "pipe", "inherit"] });
  await new Promise((resolve, reject) => {
    pair.stdout.on("data", (d) => /8765/.test(String(d)) && resolve());
    pair.on("exit", (c) => reject(new Error(`demo-pair exited ${c}`)));
    setTimeout(resolve, 20000);
  });
  served = `${tree} ${series}`;
}

/** The scroll's result, posted by the page's lab hooks (lab/viewer/levers.js). */
let posted = null;
const collector = createServer((req, res) => {
  let body = "";
  req.on("data", (d) => (body += d));
  req.on("end", () => {
    res.writeHead(200, { "access-control-allow-origin": "*" }).end();
    if (req.url.endsWith("result")) posted?.(JSON.parse(body));
  });
}).listen(0, "127.0.0.1");

const { chromium } = createRequire(import.meta.url)("playwright");

async function load(arm, c, round, k) {
  await serve(arm.tree, c.series);
  const browser = await chromium.launch({ args: ["--js-flags=--expose-gc"] });
  const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
  const opts = arm.pixels ? `&opts=${encodeURIComponent(JSON.stringify({ pixels: arm.pixels }))}` : "";
  const scroll = c.scroll ? `&trace=sawtooth&post=${encodeURIComponent(`http://127.0.0.1:${collector.address().port}/`)}` : "";
  const result = c.scroll && new Promise((r) => (posted = r));
  const t0 = Date.now();
  await page.goto(`http://127.0.0.1:8765/?load=${k}${opts}${scroll}`);
  await page.waitForFunction(() => /fill \d+ ms|error:/.test(document.getElementById("status")?.textContent ?? ""), null, { timeout: 180000 });
  const status = () => page.evaluate(() => document.getElementById("status").textContent);
  const decoded = (s) => [...s.matchAll(/(?:exact|not exact|no digest) (\d+)/g)].reduce((sum, m) => sum + Number(m[1]), 0);
  const samples = [];
  const sample = async (phase) => {
    const s = await status();
    const r = renderers();
    const row = { phase, s: (Date.now() - t0) / 1000, busy: busy(), mib: r.reduce((a, p) => a + p.mib, 0), decoded: decoded(s), exact: Number(s.match(/exact (\d+)/)?.[1]) };
    samples.push(row);
    return row;
  };
  await sample("filled");
  const line = await status();
  const ms = (what) => Number(line.match(new RegExp(`${what} (\\d+) ms`))?.[1] ?? NaN);
  const row = { round, load: k, arm: arm.name, tree: execFileSync("git", ["rev-parse", "--short=9", "HEAD"], { cwd: arm.tree }).toString().trim(), pixels: arm.pixels, ...c, fillMs: ms("fill"), firstMs: ms("first picture"),
    error: line.match(/error: (.*)/)?.[1] ?? null, samples };
  if (c.scroll && !row.error) {
    const r = await Promise.race([result, new Promise((t) => setTimeout(() => t(null), 60000))]);
    row.trace = r?.trace ? { forwardMs: r.trace.forwardMs, backwardMs: r.trace.backwardMs, live: r.trace.live, missingMs: r.trace.missingMs } : null;
  }
  let capped = false;
  if (c.cine && !row.error) {
    await page.evaluate(() => document.getElementById("cine").click());
    const until = Date.now() + 1000 * c.cine;
    while (Date.now() < until && !capped) {
      await page.waitForTimeout(SAMPLE_MS);
      capped = (await sample("cine")).mib > CAP_MIB;
    }
    await page.evaluate(() => document.getElementById("cine").click());
    await page.waitForTimeout(5000);
    await sample("after");
    await page.evaluate(() => gc());
    for (const w of page.workers()) await w.evaluate(() => gc()).catch(() => {});
    await page.waitForTimeout(2000);
    await sample("gc");
  }
  row.capped = capped;
  await browser.close();
  return row;
}

let k = 0;
for (let round = 0; round < Number(ROUNDS); round++) {
  for (const c of CELLS) {
    // Interleaved: each cell every arm once a round, the order rotated by the round and reversed in odd rounds.
    const order = ARMS.map((_, i) => ARMS[(i + round) % ARMS.length]);
    if (round % 2) order.reverse();
    for (const arm of order) console.log(JSON.stringify(await load(arm, c, round, k++)));
  }
}
pair?.kill("SIGTERM");
collector.close();
