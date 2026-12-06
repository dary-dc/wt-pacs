// lab/asks-first/summary.mjs for run.mjs's arms R and W, with the server's counts. run.mjs's rows by cell: medians per arm, each arm's ratio to the parent with a bootstrap 95 % interval, and the
// noise rule's tolerance, the larger of 30 ms, 5 % and |AA ÷ P − 1| (docs/client/evidence/measurement-noise-floor.md).
//
//   node summary.mjs rows.jsonl
import { readFileSync } from "node:fs";

const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map((l) => JSON.parse(l));
const median = (v) => {
  const s = [...v].sort((a, b) => a - b);
  return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2;
};
let seed = 1;
const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const pick = (v) => v.map(() => v[Math.floor(rand() * v.length)]);
function interval(a, b) {
  const r = Array.from({ length: 2000 }, () => median(pick(a)) / median(pick(b))).sort((x, y) => x - y);
  return [r[50], r[1949]];
}
const packets = (row) => Number(row.udp?.[0]?.match(/server->client sent (\d+)/)?.[1] ?? NaN);
const MEASURES = {
  jumpMs: (r) => r.jumpMs, fillMs: (r) => r.fillMs, firstShown: (r) => r.firstShown, packets,
  quinnSent: (r) => r.quinnSent, writtenTwice: (r) => r.writtenTwice, bytesTwice: (r) => r.bytesTwice,
};
const keyOf = (r) => `${r.id ?? "dbts_b1-q8-g8"} ${r.form} ${r.cell}`;

const keys = [...new Set(rows.map(keyOf))];
for (const key of keys) {
  const cell = rows.filter((r) => keyOf(r) === key);
  const kept = cell.filter((r) => !r.void && !r.error);
  const by = (label) => kept.filter((r) => r.label === label);
  console.log(`\n${key}: ${cell.length} visits, ${kept.length} kept (${cell.filter((r) => r.void).length} void, ${cell.filter((r) => r.error).length} errors)`);
  for (const [name, get] of Object.entries(MEASURES)) {
    const p = by("P").map(get).filter(Number.isFinite);
    if (!p.length) continue;
    if (median(p) === 0) {
      console.log(`  ${name.padEnd(10)} ${["P", "AA", "R", "W"].map((l) => { const v = by(l).map(get).filter(Number.isFinite); return v.length ? `${l} median ${median(v)} max ${Math.max(...v)}` : null; }).filter(Boolean).join(" | ")}`);
      continue;
    }
    const aa = by("AA").map(get).filter(Number.isFinite);
    const floor = aa.length ? Math.abs(median(aa) / median(p) - 1) : 0;
    const tol = Math.max(30 / median(p), 0.05, floor);
    const parts = [`  ${name.padEnd(10)} P ${median(p).toFixed(0)} (n ${p.length})`];
    for (const label of ["AA", "R", "W"]) {
      const v = by(label).map(get).filter(Number.isFinite);
      if (!v.length) continue;
      const [lo, hi] = interval(v, p);
      const ratio = median(v) / median(p);
      const call = !["jumpMs", "fillMs", "firstShown"].includes(name) ? "" : ratio > 1 + tol ? " WORSE" : ratio < 1 - tol ? " BETTER" : " tie";
      parts.push(`${label} ${median(v).toFixed(0)} x${ratio.toFixed(3)} [${lo.toFixed(2)}-${hi.toFixed(2)}]${call}`);
    }
    console.log(`${parts.join(" | ")} | tolerance ±${(tol * 100).toFixed(1)} %`);
  }
}
