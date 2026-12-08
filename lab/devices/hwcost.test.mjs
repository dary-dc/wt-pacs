/**
 * The hardware cost probe: its order and its fit hold on known inputs, and the page, run in headless Chromium through
 * the kit's own host (collector.py), splits a cost into fixed and per-pixel where a mutant put it. Software decode only:
 * headless Chromium has no hardware decoder, so the hardware arm only shows that a refusal is recorded and the run goes on.
 *
 *   python3 lab/devices/make_cost_units.py BUILD && node lab/devices/hwcost.test.mjs [--rounds 2] [--out DIR]
 */
import { spawn } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { ARMS, DECODES_A_RUN, fit, interval, paired, schedule } from "./hwcost.mjs";

const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ROOT = new URL("../..", import.meta.url).pathname;
const TOKEN = "hwcost-test-token-0123456789";
const failures = [];
const claim = (ok, what) => { console.log(`${ok ? "PASS" : "FAIL"} ${what}`); if (!ok) failures.push(what); };

/** The order: every size every round, A B B A, the arm going first alternating by round. */
{
  const runs = schedule(4, 6);
  const round = (r) => runs.filter((x) => x.round === r);
  claim(runs.length === 4 * 6 * 4 && [0, 1, 2, 3].every((r) => new Set(round(r).map((x) => x.size)).size === 6),
    "schedule: 4 rounds visit all 6 sizes, four runs each");
  claim([0, 1, 2, 3].every((r) => round(r).every((x, i, all) => i % 4 || [0, 1, 2, 3].map((j) => all[i + j].arm).join() ===
    (r % 2 ? [ARMS[1], ARMS[0], ARMS[0], ARMS[1]] : [ARMS[0], ARMS[1], ARMS[1], ARMS[0]]).join())), "schedule: A B B A, A alternating by round");
  claim(round(0)[0].size !== round(1)[0].size, "schedule: the sizes' order rotates by round");
}

/** The fit returns the line it was given, and a known difference between arms. */
{
  const line = [0.0655, 0.262, 1.05, 2.13, 4.79, 8.52].map((mp) => ({ pixels: mp * 1e6, ms: 3 + 2 * mp }));
  const f = fit(line);
  claim(Math.abs(f.a - 3) < 1e-9 && Math.abs(f.b - 2) < 1e-9 && Math.abs(f.r2 - 1) < 1e-9, "fit: ms = 3 + 2·MP comes back exactly");
  const rows = [];
  for (const [arm, add] of [[ARMS[0], 5], [ARMS[1], 0]]) for (const run of [0, 1]) for (let k = 0; k < DECODES_A_RUN; k++) {
    rows.push({ round: 0, run: `${arm}${run}`, arm, width: 256, height: 256, k, output: 10 + add + k });
  }
  const p = paired(rows).find((x) => x.part === "output");
  claim(p && p.median === 5, "paired: hardware minus software within a round is the 5 ms put between them");
}

/** The interval is the range of the rounds' own lines: rounds of a = 3, 4, 6 and b = 2, 1, 5 give [3, 6] and [1, 5]. */
{
  const points = [[3, 2], [4, 1], [6, 5]].flatMap(([a, b], round) => [[256, 256], [1024, 1024], [2560, 3328]]
    .map(([width, height]) => ({ round, width, height, bytes: 0, ms: a + (b * width * height) / 1e6 })));
  const i = interval(points);
  const near = ([x, y], [u, v]) => Math.abs(x - u) < 1e-9 && Math.abs(y - v) < 1e-9;
  claim(i && i.rounds === 3 && near(i.a, [3, 6]) && near(i.b, [1, 5]), "interval: the lowest and highest a and b over the rounds' lines");
}

const units = join(ROOT, "lab/devices/hw-cost-units.json");
if (!existsSync(units)) {
  console.log("FAIL no lab/devices/hw-cost-units.json: run lab/devices/make_cost_units.py BUILD first");
  process.exit(1);
}

const work = mkdtempSync(join(tmpdir(), "hwcost-"));
const host = spawn("python3", [join(ROOT, "lab/devices/collector.py"), "--studies", work, "--wt", work, "--out", join(work, "rows"),
  "--host", "127.0.0.1", "--port", "0"], { env: { ...process.env, DEVICES_TOKEN: TOKEN }, stdio: ["ignore", "pipe", "inherit"] });
process.on("exit", () => host.kill());
const port = await new Promise((resolve) => host.stdout.on("data", (c) => { const m = /port=(\d+)/.exec(c); if (m) resolve(m[1]); }));
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT ?? "playwright");
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });

/** One run of the page with these arms; its rows and summary. */
async function probe(arms, name) {
  for (const f of readdirSync(join(work, "rows"))) rmSync(join(work, "rows", f));
  const context = await browser.newContext();
  await context.addCookies([{ name: `t${port}`, value: TOKEN, url: `http://127.0.0.1:${port}` }]);
  const page = await context.newPage();
  const log = [];
  page.on("console", (m) => log.push(m.text()));
  await page.goto(`http://127.0.0.1:${port}/lab/devices/hwcost.html?rounds=${arg("--rounds", 2)}&arms=${arms.join(",")}`);
  await page.waitForSelector("body[data-done]", { timeout: Number(process.env.WAIT_S ?? 900) * 1000 });
  console.log((await page.textContent("#log")).trim().split("\n").map((l) => `  ${name}: ${l}`).join("\n"));
  await context.close();
  const rows = readdirSync(join(work, "rows")).flatMap((f) => readFileSync(join(work, "rows", f), "utf8").trim().split("\n").map((l) => JSON.parse(l)));
  const summary = rows.find((r) => r.kind === "summary");
  if (!summary) throw new Error(`${name}: no summary (${JSON.stringify(rows.find((r) => r.kind === "error"))}); ${log.join(" | ")}`);
  if (arg("--out")) writeFileSync(join(arg("--out"), `hwcost-${name}.jsonl`), rows.map((r) => JSON.stringify(r)).join("\n") + "\n");
  return { rows, summary };
}

const sw = ARMS[1];
const line = (s, arm, part) => s.summary.summary[arm]?.[part]?.fit;
const base = await probe(ARMS, "as-written");
const rounds = base.rows.filter((r) => r.kind === "round");
const decodes = rounds.flatMap((r) => r.rows);
claim(rounds.length === Number(arg("--rounds", 2)), "the page posts every round's rows as the round ends");
claim(decodes.filter((r) => r.arm === sw && !r.error).length === rounds.length * 6 * 2 * (DECODES_A_RUN + 1),
  "software: every run gives its first decode and its six timed ones, each followed by one use");
claim(["output", "native", "draw"].every((p) => line(base, sw, p)?.n === 6), "software: output, native copy and draw are fitted over all six sizes");
claim(base.summary.exact[sw].checked > 0 && base.summary.exact[sw].failed === 0,
  `software: every native copy's luma is dav1d's (${base.summary.exact[sw].checked} checked)`);
claim(decodes.filter((r) => r.arm === ARMS[0]).every((r) => r.error || r.output >= 0),
  "hardware: each run either decodes or records its error, and the run goes on");

/**
 * A mutant as an arm interleaved with the arm it mutates: the fits' difference between them, in the same run, must sit
 * nearer the cost where the mutant put it than where it did not (within half of it; the spread: hardware.md §22.4).
 */
const shift = (s, m, part = "output") => ({ a: line(s, m, part).a - line(s, sw, part).a, b: line(s, m, part).b - line(s, sw, part).b });
const fixed = shift(await probe([sw, `${sw}~fixed`], "fixed"), `${sw}~fixed`);
claim(Math.abs(fixed.a - 20) < 10 && Math.abs(fixed.b) < 2, `mutant fixed (20 ms held in every output): a moves ${fixed.a.toFixed(1)} ms, b ${fixed.b.toFixed(2)} ms/MP`);
const pixels = shift(await probe([sw, `${sw}~pixels`], "pixels"), `${sw}~pixels`);
claim(Math.abs(pixels.b - 4) < 2 && Math.abs(pixels.a) < 10, `mutant pixels (4 ms a megapixel held in every output): b moves ${pixels.b.toFixed(2)} ms/MP, a ${pixels.a.toFixed(1)} ms`);
const use = await probe([sw, `${sw}~use`], "use");
const [inUse, inOutput] = [shift(use, `${sw}~use`, "native"), shift(use, `${sw}~use`)];
claim(Math.abs(inUse.a - 10) < 5 && Math.abs(inOutput.a) < 5,
  `mutant use (10 ms held inside every native copy): native's a moves ${inUse.a.toFixed(1)} ms, output's ${inOutput.a.toFixed(1)} ms`);
const plane = (await probe([sw, `${sw}~plane`], "plane")).summary.exact;
claim(plane[sw].failed === 0 && plane[`${sw}~plane`].checked > 0 && plane[`${sw}~plane`].failed === plane[`${sw}~plane`].checked,
  "mutant plane (one luma byte flipped): every native copy of the mutated arm reads not exact, none of the other's");

await browser.close();
rmSync(work, { recursive: true, force: true });
console.log(failures.length ? `${failures.length} failed` : "all passed");
process.exit(failures.length ? 1 : 0);
