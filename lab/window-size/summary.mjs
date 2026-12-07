// The window-size rows by G and W: the step back's wait and the scroll back's stalls, medians [p10 p90].
//   node lab/window-size/summary.mjs lab/window-size/rows/cloud-2026-12-07.jsonl
import { readFileSync } from "node:fs";

const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map((l) => JSON.parse(l));
const q = (v, p) => {
  const s = [...v].sort((a, b) => a - b);
  const i = (s.length - 1) * p, lo = Math.floor(i);
  return s.length ? s[lo] + (s[Math.min(lo + 1, s.length - 1)] - s[lo]) * (i - lo) : NaN;
};
const fmt = (v) => `${Math.round(q(v, 0.5))} [${Math.round(q(v, 0.1))} ${Math.round(q(v, 0.9))}]`;

const bad = rows.filter((r) => r.error);
console.log(`${rows.length} rows, ${bad.length} with an error${bad.length ? `: ${[...new Set(bad.map((r) => r.error))].join("; ")}` : ""}`);
console.log("G  arm  W  MB   n  back ms              held  decode ms        stalls     stalled ms           stall p50 p90");
for (const g of [...new Set(rows.map((r) => r.g))]) {
  const of = (label) => rows.filter((r) => r.g === g && r.label === label && !r.error);
  for (const label of [...new Set(rows.filter((r) => r.g === g).map((r) => r.label))]) {
    const rs = of(label);
    if (!rs.length) continue;
    const waits = rs.flatMap((r) => r.scroll.waits);
    console.log([g, label.padEnd(3), rs[0].w, rs[0].mb, rs.length, fmt(rs.map((r) => r.back.total)).padEnd(20),
      `${rs.filter((r) => r.back.held).length}/${rs.length}`, fmt(rs.map((r) => r.back.decode)).padEnd(16),
      fmt(rs.map((r) => r.scroll.stalls)).padEnd(10), fmt(rs.map((r) => r.scroll.stalledMs)).padEnd(20),
      waits.length ? `${Math.round(q(waits, 0.5))} ${Math.round(q(waits, 0.9))}` : "—"].join("  "));
    const mb = (f) => { const v = rs.map(f).filter((x) => x != null); return v.length ? fmt(v.map((x) => x / 1024)) : "—"; };
    if (rs.some((r) => r.scrollEnd)) {
      console.log(`      renderer MB: scroll end PSS ${mb((r) => r.scrollEnd?.pssKb)} RSS ${mb((r) => r.scrollEnd?.rssKb)}; 5 s after about:blank PSS ${mb((r) => r.blank?.pssKb)} RSS ${mb((r) => r.blank?.rssKb)}; gone ${rs.filter((r) => r.blank && r.blank.pssKb === null).length}/${rs.length}`);
    }
  }
  const aa = of("AA"), w15 = of("15");
  const ratio = (f) => q(aa.map(f), 0.5) / q(w15.map(f), 0.5);
  console.log(`G ${g} A/A ratio of medians: back ${ratio((r) => r.back.total).toFixed(3)}, stalled ms ${ratio((r) => r.scroll.stalledMs).toFixed(3)}`);
}
