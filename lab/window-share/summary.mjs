// The window share's timed cells against the release, by the rule in claude/work-ledger:docs/queue/WINDOW-SHARE.md:
//   node lab/window-share/summary.mjs lab/window-share/rows/share.jsonl
import { readFileSync } from "node:fs";

const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map((l) => JSON.parse(l));
const median = (xs) => {
  const s = [...xs].sort((a, b) => a - b);
  return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2;
};
const p90 = (xs) => [...xs].sort((a, b) => a - b)[Math.ceil(0.9 * xs.length) - 1];

/** The leg of each step: a new leg wherever the direction changes. */
function legsOf(path) {
  const way = (k) => Math.sign(path[k] - (k ? path[k - 1] : 0));
  const legs = [];
  path.forEach((_, k) => (k && way(k) === way(k - 1) ? legs.at(-1) : legs[legs.push([]) - 1]).push(k));
  return legs;
}
/** Bytes server to client on the view series' port: the larger of the relay's two counts there. */
const bytes = (r) => Math.max(...(r.udp ?? []).filter((u) => u.startsWith("udp :5433 127")).map((u) => Number(u.match(/bytes (\d+)/)[1])));

const counted = rows.filter((r) => !r.error && !r.void && r.steps);
const skipped = rows.length - counted.length;
const keys = [...new Set(counted.map((r) => `${r.id} ${r.cell}`))];
let worse = 0;
console.log(`${counted.length} visits counted, ${skipped} not (error or VOID)`);
console.log("series cell metric | P AA B (medians) | B/P AA/P tolerance verdict");
for (const key of keys) {
  const arm = (label) => counted.filter((r) => `${r.id} ${r.cell}` === key && r.label === label);
  const [P, AA, B] = ["P", "AA", "B"].map(arm);
  if (!P.length || !B.length) continue;
  const legs = legsOf(P[0].path);
  const metrics = [
    ...legs.map((ks, j) => [`leg ${j + 1} (${ks.length} steps) ms`, (r) => ks.reduce((t, k) => t + r.steps[k], 0), 0.1]),
    ["first picture ms", (r) => r.firstShown, 0.05],
  ];
  for (const [name, of, registered] of metrics) {
    const [p, aa, b] = [P, AA, B].map((xs) => (xs.length ? median(xs.map(of)) : NaN));
    const aaGap = Math.abs(aa / p - 1);
    const tolerance = Math.max(registered, Number.isNaN(aaGap) ? 0 : aaGap);
    const bad = b / p > 1 + tolerance && b - p > 30;
    worse += bad;
    console.log(`${key} ${name} | ${[p, aa, b].map(Math.round).join(" ")} | ${(b / p).toFixed(3)} ${(aa / p).toFixed(3)} ${tolerance.toFixed(3)} ${bad ? "WORSE" : b < p ? "better or tie" : "tie"}`);
  }
  const steps = (xs) => p90(xs.flatMap((r) => r.steps));
  const mb = (xs) => (median(xs.map(bytes)) / 1e6).toFixed(2);
  console.log(`${key} p90 step ms | ${[P, AA, B].map(steps).join(" ")} | bytes MB ${[P, AA, B].map(mb).join(" ")} | visits ${P.length} ${AA.length} ${B.length}`);
}
console.log(worse ? `${worse} worse past the rule` : "none worse past the rule");
