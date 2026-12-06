// MODES-ONE-RUN's rows judged by docs/design/modes.md §6.5: per cell and form, each arm's difference of medians to P in ms
// with a bootstrap 95 % interval; the tolerance max(30 ms, 5 % of P, |AA − P|); a call needs both the median beyond the
// tolerance and the interval clear of 0, else *unresolved*. Counts: the difference of medians beyond one frame.
// A cell with no P (§6.5.1's re-check, H against F) is judged against F.
//
//   node lab/modes/summary.mjs lab/modes/rows-1206.jsonl
import { readFileSync } from "node:fs";

const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map((l) => JSON.parse(l));
const median = (v) => {
  const s = [...v].sort((a, b) => a - b);
  return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2;
};
let seed = 1;
const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const pick = (v) => v.map(() => v[Math.floor(rand() * v.length)]);
const interval = (a, p) => {
  const r = Array.from({ length: 2000 }, () => median(pick(a)) - median(pick(p))).sort((x, y) => x - y);
  return [r[50], r[1949]];
};
const packets = (r) => Number(r.udp?.find((u) => u.startsWith("udp :5433"))?.match(/server->client sent (\d+)/)?.[1] ?? NaN);
// [measure, read, kind]: a time (lower better), a count lower better, a count higher better, or a cost reported only.
const MEASURES = [
  ["firstPicture", (r) => r.firstPicture, "time"],
  ["rMs", (r) => r.rMs, "time"], ["rPassed", (r) => r.rPassed, "fewer"],
  ["tMs", (r) => r.tMs, "time"], ["tPassed", (r) => r.tPassed, "fewer"],
  ["bMs", (r) => r.bMs, "time"], ["bPassed", (r) => r.bPassed, "fewer"],
  ["c1OnTime", (r) => r.c1?.onTime, "more"], ["c1Skipped", (r) => r.c1?.skipped, "fewer"],
  ["c2OnTime", (r) => r.c2?.onTime, "more"], ["c2Skipped", (r) => r.c2?.skipped, "fewer"],
  ["xMs", (r) => r.xMs, "time"],
  ["packets", packets, "cost"],
];
const keyOf = (r) => `${r.id} ${r.form} ${r.cell}`;

function call(kind, v, p, aa) {
  const d = median(v) - median(p);
  const [lo, hi] = interval(v, p);
  if (kind === "cost") return { d, lo, hi, call: "" };
  if (kind === "time") {
    const tol = Math.max(30, 0.05 * median(p), aa.length ? Math.abs(median(aa) - median(p)) : 0);
    const beyond = Math.abs(d) > tol, clear = lo > 0 || hi < 0;
    return { d, lo, hi, tol, call: !beyond ? "tie" : !clear ? "unresolved" : d < 0 ? "BETTER" : "WORSE" };
  }
  const better = kind === "more" ? d > 1 : d < -1, worse = kind === "more" ? d < -1 : d > 1;
  return { d, lo, hi, tol: 1, call: better ? "BETTER" : worse ? "WORSE" : "tie" };
}

// §6.5's reading call: better when the wait is better and slices passed not worse; worse when either is worse.
const joint = (wait, pass) => wait === "WORSE" || pass === "WORSE" ? "WORSE" : wait === "BETTER" ? "BETTER" : wait === "unresolved" ? "unresolved" : "tie";

for (const key of [...new Set(rows.map(keyOf))]) {
  const cell = rows.filter((r) => keyOf(r) === key);
  const kept = cell.filter((r) => !r.void && !r.error);
  const by = (label) => kept.filter((r) => r.label === label);
  console.log(`\n${key}: ${cell.length} visits, ${kept.length} kept (${cell.filter((r) => r.void).length} void, ${cell.filter((r) => r.error).length} errors)`);
  const stalls = [...new Set(cell.map((r) => r.label))].filter(() => cell.some((r) => r.stall))
    .map((l) => `${l} ${cell.filter((r) => r.label === l && !r.void && (r.error || r.stall?.length)).length}/${cell.filter((r) => r.label === l && !r.void).length}`);
  if (stalls.length) console.log(`  stalls (a held slice never shown, a cine gap over 1 s, or a failed visit): ${stalls.join(" | ")}`);
  const base = by("P").length ? "P" : "F";
  const calls = {};
  for (const [name, get, kind] of MEASURES) {
    const p = by(base).map(get).filter(Number.isFinite);
    if (!p.length) continue;
    const aa = by("AA").map(get).filter(Number.isFinite);
    const parts = [`  ${name.padEnd(12)} ${base} ${median(p).toFixed(0)} (n ${p.length})`];
    for (const label of ["AA", "F", "V", "H"].filter((l) => l !== base)) {
      const v = by(label).map(get).filter(Number.isFinite);
      if (!v.length) continue;
      const c = call(kind, v, p, label === "AA" ? [] : aa);
      (calls[label] ??= {})[name] = c.call;
      const ratio = median(p) ? ` x${(median(v) / median(p)).toFixed(2)}` : "";
      parts.push(`${label} ${median(v).toFixed(0)} ${c.d >= 0 ? "+" : ""}${c.d.toFixed(0)} [${c.lo.toFixed(0)}, ${c.hi.toFixed(0)}]${ratio} ${c.call}`.trimEnd());
    }
    const tol = by("AA").length && kind === "time" ? ` | tolerance ±${Math.max(30, 0.05 * median(p), Math.abs(median(aa) - median(p))).toFixed(0)} ms` : "";
    console.log(parts.join(" | ") + tol);
  }
  for (const [label, c] of Object.entries(calls)) {
    if (label === "AA") continue;
    const reading = [["R", "rMs", "rPassed"], ["T", "tMs", "tPassed"], ["B", "bMs", "bPassed"]].filter(([, w]) => c[w]).map(([n, w, s]) => `${n} ${joint(c[w], c[s])}`);
    const cine = ["c1", "c2"].filter((h) => c[`${h}OnTime`]).map((h) => `${h} ${joint(c[`${h}OnTime`], c[`${h}Skipped`])}`);
    if (reading.length || cine.length) console.log(`  call ${label}: ${[...reading, ...cine].join(", ")}`);
  }
}
