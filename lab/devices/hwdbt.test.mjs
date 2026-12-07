/**
 * The DBT hardware view's probe: its order and arithmetic hold on known inputs, and the page, run in headless Chromium
 * through the kit's host (collector.py), times what a mutant put where it put it and reads the depth it was given.
 * Software decode only: headless Chromium has no hardware decoder, so the hardware arm shows only that a refusal is
 * recorded and the runs go on.
 *
 *   python3 lab/devices/make_dbt_units.py BUILD SETDIR --slices 12 && node lab/devices/hwdbt.test.mjs [--rounds 2] [--out DIR]
 */
import { spawn } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { ARMS, KINDS, against, order, paired, summarize } from "./hwdbt.mjs";

const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ROOT = new URL("../..", import.meta.url).pathname;
const TOKEN = "hwdbt-test-token-0123456789";
const ROUNDS = Number(arg("--rounds", 2));
const failures = [];
const claim = (ok, what) => { console.log(`${ok ? "PASS" : "FAIL"} ${what}`); if (!ok) failures.push(what); };

/** The order: every (size, kind) cell every round, A B B A, the arm going first alternating by round. */
{
  const runs = order(4, 2);
  const cells = (r) => new Set(runs.filter((x) => x.round === r).map((x) => `${x.size}${x.kind}`));
  claim(runs.length === 4 * 2 * KINDS.length * 4 && [0, 1, 2, 3].every((r) => cells(r).size === 2 * KINDS.length),
    "order: 4 rounds visit both sizes under every kind, four runs each");
  claim([0, 1].every((r) => runs.filter((x) => x.round === r).slice(0, 4).map((x) => x.arm).join() ===
    (r % 2 ? [ARMS[1], ARMS[0], ARMS[0], ARMS[1]] : [ARMS[0], ARMS[1], ARMS[1], ARMS[0]]).join()), "order: A B B A, A alternating by round");
}

/** The summary leaves each run's first decode apart, and the pairing finds a known difference within a round. */
{
  const rows = [];
  for (const [arm, add] of [[ARMS[0], 5], [ARMS[1], 0]]) for (const run of [0, 1]) {
    for (let k = 0; k < 6; k++) rows.push({ round: 0, run: `${arm}${run}`, arm, size: 0, kind: "latency", first: k === 0, output: k ? 10 + add : 99, draw: 2 });
    rows.push({ round: 0, run: `${arm}f${run}`, arm, size: 0, kind: "fill3", fps: 20 + 2 * add });
  }
  const s = summarize(rows);
  claim(s[ARMS[1]][0].output.median === 10 && s[ARMS[1]][0].first.median === 99 && s[ARMS[1]][0].output.n === 10,
    "summarize: output over slices 1 to 5 of each run, the first apart");
  const p = paired(rows);
  claim(p.find((x) => x.quantity === "output")?.median === 5 && p.find((x) => x.quantity === "fill3")?.median === 10,
    "paired: hardware minus software within a round is the 5 ms and 10 frames a second put between them");
  const a = against(Float32Array.of(1, 2, 3.4, 7), Float32Array.of(1, 3, 3, 4));
  claim(a.zero === 2 && a.one === 1 && a.more === 1 && a.largest === 3 && Math.abs(a.meanSigned - 0.6) < 1e-6,
    "against: |Δ| 0, 1, 0.4, 3 counts as 2 same, 1 one off, 1 more, largest 3");
}

if (!existsSync(join(ROOT, "lab/devices/hw-dbt-units.json"))) {
  console.log("FAIL no lab/devices/hw-dbt-units.json: run lab/devices/make_dbt_units.py BUILD SETDIR first");
  process.exit(1);
}

const work = mkdtempSync(join(tmpdir(), "hwdbt-"));
const host = spawn("python3", [join(ROOT, "lab/devices/collector.py"), "--studies", work, "--wt", work, "--out", join(work, "rows"),
  "--host", "127.0.0.1", "--port", "0"], { env: { ...process.env, DEVICES_TOKEN: TOKEN }, stdio: ["ignore", "pipe", "inherit"] });
process.on("exit", () => host.kill());
const port = await new Promise((resolve) => host.stdout.on("data", (c) => { const m = /port=(\d+)/.exec(c); if (m) resolve(m[1]); }));
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT ?? "playwright");
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });

async function probe(arms, name) {
  for (const f of readdirSync(join(work, "rows"))) rmSync(join(work, "rows", f));
  const context = await browser.newContext();
  await context.addCookies([{ name: "t", value: TOKEN, url: `http://127.0.0.1:${port}` }]);
  const page = await context.newPage();
  await page.goto(`http://127.0.0.1:${port}/lab/devices/hwdbt.html?rounds=${ROUNDS}&arms=${arms.join(",")}`);
  await page.waitForSelector("body[data-done]", { timeout: Number(process.env.WAIT_S ?? 1800) * 1000 });
  console.log((await page.textContent("#log")).trim().split("\n").map((l) => `  ${name}: ${l}`).join("\n"));
  await context.close();
  const rows = readdirSync(join(work, "rows")).flatMap((f) => readFileSync(join(work, "rows", f), "utf8").trim().split("\n").map((l) => JSON.parse(l)));
  const summary = rows.find((r) => r.kind === "summary");
  if (!summary) throw new Error(`${name}: no summary (${JSON.stringify(rows.find((r) => r.kind === "error"))})`);
  if (arg("--out")) writeFileSync(join(arg("--out"), `hwdbt-${name}.jsonl`), rows.map((r) => JSON.stringify(r)).join("\n") + "\n");
  return { rows, summary };
}

const sw = ARMS[1];
const base = await probe(ARMS, "as-written");
const decodes = base.rows.filter((r) => r.kind === "round").flatMap((r) => r.rows);
const slices = base.summary.units[0].slices;
claim(base.rows.filter((r) => r.kind === "round").length === ROUNDS, "the page posts every round's rows as the round ends");
claim(decodes.filter((r) => r.arm === sw && r.kind === "latency" && !r.error).length === ROUNDS * 2 * 2 * slices,
  `software: every latency run decodes and draws all ${slices} slices of both sizes`);
claim(decodes.filter((r) => r.arm === sw && r.kind !== "latency").every((r) => r.fps > 0), "software: every fill run gives frames a second");
claim(base.summary.exact[sw].checked === ROUNDS * 2 * 2 * slices && base.summary.exact[sw].failed === 0,
  `software: every slice's luma is dav1d's (${base.summary.exact[sw].checked} checked)`);
const depth = base.summary.depth.filter((d) => d.arm === sw);
claim(depth.length === ROUNDS * 2 * 2 && depth.every((d) => d.levels > 1 && d.windows.wide.vsExact && d.windows.narrow.greys > 1),
  "software: each latency run reads its depth slice's levels and both windows' greys");
// The texture's levels are the view's luma through an 8-bit path (§21.1): within half its step (2.0 codes) and half a code.
const vsView = depth.map((d) => d.vsView);
claim(vsView.length && vsView.every((v) => Math.abs(v.meanSigned) < 0.15 && v.largest < 2.5),
  `software: the depth read is the view's luma, mean signed Δ ${vsView.map((v) => v.meanSigned.toFixed(2)).join(", ")}, largest ${Math.max(...vsView.map((v) => v.largest)).toFixed(2)}`);
claim(decodes.filter((r) => r.arm === ARMS[0]).every((r) => r.error || r.output >= 0 || r.fps > 0),
  "hardware: each run either decodes or records its error, and the runs go on");

/** A mutant as an arm interleaved with the arm it mutates; the paired difference must sit near what it put. */
const fixed = (await probe([`${sw}~fixed`, sw], "fixed"));
const out = fixed.summary.paired.filter((p) => p.quantity === "output");
claim(out.length === 2 && out.every((p) => Math.abs(p.median - 20) < 10),
  `mutant fixed (20 ms held in every output): latency moves ${out.map((p) => p.median.toFixed(1)).join(", ")} ms`);
// A rate is its slowest stage's: 20 ms held on the page thread caps a fill at 50 frames a second, and moves only a fill above it.
const fills = fixed.rows.filter((r) => r.kind === "round").flatMap((r) => r.rows).filter((r) => r.arm === `${sw}~fixed` && r.fps);
const capped = fixed.summary.paired.filter((p) => p.quantity.startsWith("fill") && fixed.summary.summary[sw][p.size][p.quantity].median > 55);
claim(fills.length && fills.every((r) => r.fps < 55) && capped.length && capped.every((p) => p.median < 0),
  `mutant fixed: every fill at most 50 frames a second (largest ${Math.max(...fills.map((r) => r.fps)).toFixed(1)}), and the ${capped.length} fills above it fall`);
const grey = (await probe([`${sw}~grey`, sw], "grey")).summary.depth;
const shift = (arm) => grey.filter((d) => d.arm === arm).map((d) => d.windows.wide.vsExact.meanSigned);
const [moved, still] = [shift(`${sw}~grey`), shift(sw)];
const mean = (xs) => xs.reduce((s, x) => s + x, 0) / xs.length;
claim(moved.length && still.length && Math.abs(mean(moved) - mean(still) - 1) < 0.5,
  `mutant grey (one grey added after the window): the wide window's mean Δ against the exact slice moves ${(mean(moved) - mean(still)).toFixed(2)}`);

await browser.close();
rmSync(work, { recursive: true, force: true });
console.log(failures.length ? `${failures.length} failed` : "all passed");
process.exit(failures.length ? 1 : 0);
