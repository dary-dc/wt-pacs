// REVISIT-COST's rows summarized: per G, cell and arm, the wait and its parts (median, p10, p90), the read's share, the
// comparisons against the A/A tolerance. docs/client/evidence/revisit-cost.md §1, *Rounds, and the rule*.
//
//   node lab/revisit-cost/summary.mjs rows.jsonl
import { readFileSync } from "node:fs";

/** ms: an S step slower than this waited for its frame; the memory arm's paint is about 25 ms on this host. */
const WAITED_MS = 50;
const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map((l) => JSON.parse(l));
const q = (xs, p) => {
  const s = xs.filter((x) => x != null).sort((a, b) => a - b);
  return s.length ? s[Math.min(s.length - 1, Math.floor(p * s.length))] : null;
};
const med = (xs) => q(xs, 0.5);
const r0 = (x) => (x == null ? "-" : Math.round(x));
const counted = rows.filter((r) => !r.error && !r.void && r.holds);
const out = [`rows ${rows.length}, counted ${counted.length}; errors ${rows.filter((r) => r.error).length}, void ${rows.filter((r) => r.void).length}, arm not held ${rows.filter((r) => !r.error && r.holds === false).length}`];
const PARTS = ["total", "want", "read", "wire", "queue", "decode", "handOver", "paint"];
const at = (g, cell, label) => counted.filter((r) => r.g === g && r.cell === cell && r.label === label);

for (const g of [...new Set(rows.map((r) => r.g))]) {
  for (const cell of ["K", "M"]) {
    out.push(`\nG ${g} cell ${cell}: median [p10 p90] ms`);
    for (const label of ["memory", "cache", "AA", "wire"]) {
      const rs = at(g, cell, label);
      if (!rs.length) continue;
      const parts = PARTS.filter((p) => rs.some((r) => r[p] != null)).map((p) => `${p} ${r0(med(rs.map((r) => r[p])))}${p === "total" ? ` [${r0(q(rs.map((r) => r.total), 0.1))} ${r0(q(rs.map((r) => r.total), 0.9))}]` : ""}`);
      const share = label === "cache" || label === "AA" ? ` read share ${(100 * med(rs.map((r) => r.read / r.total))).toFixed(1)} %` : "";
      out.push(`  ${label.padEnd(6)} n ${rs.length}: ${parts.join(", ")}${share}`);
    }
    const m = (label) => med(at(g, cell, label).map((r) => r.total));
    const aa = m("AA") && m("cache") ? Math.abs(m("AA") / m("cache") - 1) : null;
    const tol = Math.max(0.1, aa ?? 0);
    if (aa != null) out.push(`  A/A |ratio - 1| ${aa.toFixed(3)}`);
    for (const [a, b] of [["wire", "cache"], ["cache", "memory"]]) {
      if (!m(a) || !m(b)) continue;
      const ratio = m(a) / m(b);
      out.push(`  ${a}/${b} ${ratio.toFixed(2)} (tolerance ±${tol.toFixed(2)}): ${Math.abs(ratio - 1) > tol ? "differs" : "no difference"}`);
    }
  }
  const mid = med(at(g, "M", "cache").map((r) => r.total)), key = med(at(g, "K", "cache").map((r) => r.total));
  if (mid && key) out.push(`\nG ${g} cache: mid-group (M) / keyframe (K) ${(mid / key).toFixed(2)}`);
  out.push(`\nG ${g} cell S (49 steps back, ${WAITED_MS} ms a wait):`);
  for (const label of ["cache", "AA", "wire"]) {
    const rs = at(g, "S", label);
    if (!rs.length) continue;
    const steps = rs.flatMap((r) => r.steps.map((s) => s.total));
    const waits = rs.map((r) => r.steps.filter((s) => s.total > WAITED_MS).length);
    out.push(`  ${label.padEnd(6)} n ${rs.length}: steps waited per pass median ${med(waits)} [${q(waits, 0.1)} ${q(waits, 0.9)}], step p50 ${r0(med(steps))} p90 ${r0(q(steps, 0.9))} max ${r0(Math.max(...steps))} ms`);
  }
}
console.log(out.join("\n"));
