// A decoded frame's first read in a new browser process, from disk or from the page cache, against its reads after,
// through the product's store.
// docs/client/evidence/cache-options.md §7
//   node lab/opfs-cache/cold-read/run.mjs [--rounds 6] [--frames 50] [--bytes 17039360] [--hold-first MS] [--out DIR]
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync, appendFileSync } from "node:fs";
import { cpus, totalmem, tmpdir } from "node:os";
import { join } from "node:path";
import { chromiumAt, staticHost } from "../browser.mjs";

const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ROUNDS = Number(arg("--rounds", 6));
const FRAMES = Number(arg("--frames", 50));
/** dbts_b1's frame decoded: 2560 × 3328 samples, 2 bytes each. */
const BYTES = Number(arg("--bytes", 2560 * 3328 * 2));
/** A mutant: ms held inside every first read, which must show in the first read alone. */
const HOLD = Number(arg("--hold-first", 0));
const OUT = arg("--out", mkdtempSync(join(tmpdir(), "cold-read-")));
mkdirSync(OUT, { recursive: true });
const rows = join(OUT, "rows.jsonl");
const log = (o) => { appendFileSync(rows, JSON.stringify(o) + "\n"); };

const origin = await staticHost();
const at = async (profile) => {
  const b = await chromiumAt(profile);
  await b.page.goto(`${origin}/lab/opfs-cache/cold-read/page.html`);
  await b.page.waitForSelector("body[data-ready]", { state: "attached" });
  return b;
};

const host = { cpus: cpus().length, model: cpus()[0].model, memGiB: +(totalmem() / 2 ** 30).toFixed(1), kernel: readFileSync("/proc/version", "utf8").trim() };
for (let round = 0; round < ROUNDS; round++) {
  const profile = mkdtempSync(join(tmpdir(), "cold-read-profile-"));
  const key = `cold-${round}`;
  const w = await at(profile);
  const version = w.context.browser()?.version() ?? (await w.page.evaluate(() => navigator.userAgent));
  const t0 = Date.now();
  const wrote = await w.page.evaluate(([k, n, b]) => window.writeSeries(k, n, b), [key, FRAMES, BYTES]);
  const writeMs = Date.now() - t0;
  await w.context.close();
  // Arms by frame, rotated by round: D1 P1 D2 P2, D a fresh O_DIRECT copy (nothing cached), P the file as written.
  const arm = (i) => ["D1", "P1", "D2", "P2"][(i + round) % 4];
  const cold = Array.from({ length: FRAMES }, (_, i) => i).filter((i) => arm(i)[0] === "D");
  const direct = JSON.parse(execFileSync("python3", [new URL("direct.py", import.meta.url).pathname, profile, String(BYTES), String(FRAMES), cold.join(",")], { encoding: "utf8" }));
  const closedAt = Date.now();
  // The order of the two later reads alternates by frame and by round: the A/A of a read already made in this process.
  const order = Array.from({ length: FRAMES }, (_, i) => ((i + round) % 2 ? "ba" : "ab"));
  const r = await at(profile);
  const openedAt = Date.now();
  const read = await r.page.evaluate(([k, o, h]) => window.readSeries(k, o, h), [key, order, HOLD]);
  const together = {};
  for (const n of [1, 2, 4]) together[n] = await r.page.evaluate(([k, f, m]) => window.readTogether(k, f, m, 8), [key, FRAMES, n]);
  await r.context.close();
  rmSync(profile, { recursive: true, force: true });
  log({ round, version, holdFirstMs: HOLD, host, frames: FRAMES, bytes: BYTES, wrote, writeMs, gapMs: openedAt - closedAt, kept: read.kept, rows: read.rows.map((x) => ({ ...x, arm: arm(x.frame), ...direct.frames[x.frame] })), together });
  const med = (xs) => xs.sort((x, y) => x - y)[xs.length >> 1];
  const first = (a) => med(read.rows.filter((x) => arm(x.frame)[0] === a).map((x) => x.first.ms)).toFixed(1);
  console.log(`round ${round}: first D ${first("D")} ms, P ${first("P")}, a ${med(read.rows.map((x) => x.a.ms)).toFixed(1)}, b ${med(read.rows.map((x) => x.b.ms)).toFixed(1)}; kept ${read.kept}/${FRAMES}; write ${writeMs} ms`);
}
console.log(`rows: ${rows}`);
process.exit(0);
