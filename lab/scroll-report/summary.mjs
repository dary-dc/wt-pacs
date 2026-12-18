// waits.mjs's rows to the pre-registered verdict: docs/adr/telemetry-in-production.md §8, *The steps, timed*.
//   node summary.mjs rows/waits-1218.jsonl
import { readFileSync } from "node:fs";

const rows = readFileSync(process.argv[2], "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l));
const median = (xs) => {
  const s = [...xs].sort((a, b) => a - b);
  const m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
};
// A seeded generator, so the interval is the same at each run.
let seed = 1218;
const random = () => ((seed = (seed * 1103515245 + 12345) % 2 ** 31) / 2 ** 31);
const bootstrap = (xs) => {
  const ms = Array.from({ length: 10_000 }, () => median(xs.map(() => xs[Math.floor(random() * xs.length)]))).sort((a, b) => a - b);
  return [ms[250], ms[9749]];
};
const by = {};
for (const { round, arm, waits } of rows) {
  const painted = waits.filter((w) => w !== null);
  (by[round] ??= {})[arm] = { wait: median(painted), left: waits.length - painted.length };
}
const rounds = Object.values(by).filter((r) => ["P", "S", "P+t", "S+t"].every((a) => r[a]));
console.log(`${rounds.length} whole rounds of ${Object.keys(by).length}`);
for (const [base, arm] of [["P", "S"], ["P+t", "S+t"]]) {
  for (const metric of ["wait", "left"]) {
    const d = rounds.map((r) => r[arm][metric] - r[base][metric]);
    const [lo, hi] = bootstrap(d);
    const tie = (lo <= 0 && hi >= 0) || (lo >= -0.5 && hi <= 0.5);
    console.log(`${arm} − ${base} ${metric}: medians ${median(rounds.map((r) => r[base][metric]))} → ${median(rounds.map((r) => r[arm][metric]))};`
      + ` median difference ${median(d).toFixed(2)} [${lo.toFixed(2)}, ${hi.toFixed(2)}] (95 % bootstrap) — ${tie ? "tie" : "NOT a tie"}`);
  }
}
