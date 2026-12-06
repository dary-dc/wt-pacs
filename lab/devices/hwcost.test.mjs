/**
 * The hardware cost probe: its order and its fit hold on known inputs, and the page, run in headless Chromium through
 * the kit's own host (collector.py), splits a cost into fixed and per-pixel where a mutant put it. Software decode only:
 * headless Chromium has no hardware decoder, so the hardware arm only shows that a refusal is recorded and the run goes on.
 *
 *   node lab/devices/make_cost_units.py BUILD && node lab/devices/hwcost.test.mjs [--rounds 2] [--out DIR]
 */
import { spawn } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { ARMS, DECODES_A_RUN, fit, paired, schedule } from "./hwcost.mjs";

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

/** One run of the page; its summary row. */
async function probe(mutate) {
  for (const f of readdirSync(join(work, "rows"))) rmSync(join(work, "rows", f));
  const context = await browser.newContext();
  await context.addCookies([{ name: "t", value: TOKEN, url: `http://127.0.0.1:${port}` }]);
  const page = await context.newPage();
  const log = [];
  page.on("console", (m) => log.push(m.text()));
  await page.goto(`http://127.0.0.1:${port}/lab/devices/hwcost.html?rounds=${arg("--rounds", 2)}${mutate ? `&mutate=${mutate}` : ""}`);
  await page.waitForSelector("body[data-done]", { timeout: Number(process.env.WAIT_S ?? 900) * 1000 });
  console.log((await page.textContent("#log")).trim().split("\n").map((l) => `  ${mutate ?? "as written"}: ${l}`).join("\n"));
  await context.close();
  const rows = readdirSync(join(work, "rows")).flatMap((f) => readFileSync(join(work, "rows", f), "utf8").trim().split("\n").map((l) => JSON.parse(l)));
  const summary = rows.find((r) => r.kind === "summary");
  if (!summary) throw new Error(`${mutate ?? "as written"}: no summary (${JSON.stringify(rows.find((r) => r.kind === "error"))}); ${log.join(" | ")}`);
  if (arg("--out")) writeFileSync(join(arg("--out"), `hwcost-${mutate ?? "base"}.jsonl`), rows.map((r) => JSON.stringify(r)).join("\n") + "\n");
  return { rows, summary };
}

const sw = ARMS[1];
const line = (s, part) => s.summary.summary[sw]?.[part]?.fit;
const base = await probe(null);
const rounds = base.rows.filter((r) => r.kind === "round");
const decodes = rounds.flatMap((r) => r.rows);
claim(rounds.length === Number(arg("--rounds", 2)), "the page posts every round's rows as the round ends");
claim(decodes.filter((r) => r.arm === sw && !r.error).length === rounds.length * 6 * 2 * (DECODES_A_RUN + 1),
  "software: every run gives its first decode and its six timed ones, each followed by one use");
claim(["output", "native"].every((p) => line(base, p)?.n === 6), "software: output and native copy are fitted over all six sizes");
claim(base.summary.exact.checked > 0 && base.summary.exact.failed === 0,
  `software: every native copy's luma is dav1d's (${base.summary.exact.checked} checked)`);
claim(decodes.filter((r) => r.arm === ARMS[0]).every((r) => r.error || r.output >= 0),
  "hardware: each run either decodes or records its error, and the run goes on");

const fixed = await probe("fixed");
const da = line(fixed, "output").a - line(base, "output").a, db = line(fixed, "output").b - line(base, "output").b;
claim(Math.abs(da - 20) < 6 && Math.abs(db) < 2, `mutant fixed (20 ms held in every output): a moves ${da.toFixed(1)} ms, b ${db.toFixed(2)} ms/MP`);
const pixels = await probe("pixels");
const pa = line(pixels, "output").a - line(base, "output").a, pb = line(pixels, "output").b - line(base, "output").b;
claim(Math.abs(pb - 4) < 1.5 && Math.abs(pa) < 6, `mutant pixels (4 ms a megapixel held in every output): b moves ${pb.toFixed(2)} ms/MP, a ${pa.toFixed(1)} ms`);
const plane = await probe("plane");
claim(plane.summary.exact.checked > 0 && plane.summary.exact.failed === plane.summary.exact.checked,
  "mutant plane (one luma byte flipped): every native copy reads not exact");

await browser.close();
rmSync(work, { recursive: true, force: true });
console.log(failures.length ? `${failures.length} failed` : "all passed");
process.exit(failures.length ? 1 : 0);
