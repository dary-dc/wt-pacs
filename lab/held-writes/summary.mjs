// HELD-WRITES' summary: per link and delivery, each arm's medians, `done` and the A/A against `held`, and the rule.
// The protocol: docs/client/evidence/held-writes.md §1.
//
//   node lab/held-writes/summary.mjs ROWS.jsonl [CLOSE_ROWS.jsonl]
import { readFileSync } from "node:fs";

const rows = (f) => readFileSync(f, "utf8").trim().split("\n").filter(Boolean).map((l) => JSON.parse(l));
const median = (v) => {
  const s = [...v].sort((a, b) => a - b);
  return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2;
};
const counted = (r) => !r.error && !r.void && r.holds;
const blocks = (rs) => [...new Set(rs.map((r) => `${r.link} ${r.delivery}`))];

const [fRows, closeRows] = process.argv.slice(2);
const F = rows(fRows).filter((r) => r.cell === "F");
console.log("block              measure  held(n)        done(n)        AA(n)          done/held  AA/held  bound  verdict");
for (const b of blocks(F)) {
  const inBlock = F.filter((r) => `${r.link} ${r.delivery}` === b);
  const by = (label) => inBlock.filter((r) => r.label === label && counted(r));
  for (const m of ["firstMs", "fillMs"]) {
    const [h, d, a] = ["held", "done", "AA"].map((l) => by(l).map((r) => r[m]));
    const ratio = median(d) / median(h), aa = median(a) / median(h);
    const bound = Math.max(0.1, Math.abs(aa - 1));
    const verdict = ratio > 1 + bound ? "SLOWER" : ratio < 1 - bound ? "faster" : "no difference";
    const cell = (v) => `${Math.round(median(v))} (${v.length})`.padEnd(15);
    console.log(`${b.padEnd(18)} ${m.padEnd(8)} ${cell(h)}${cell(d)}${cell(a)}${ratio.toFixed(3).padEnd(11)}${aa.toFixed(3).padEnd(9)}${bound.toFixed(3).padEnd(7)}${verdict}`);
  }
  const peak = (l) => (median(by(l).map((r) => r.waitingPeak)) / 1e6).toFixed(1);
  const kept = (l) => [...new Set(by(l).map((r) => r.kept))].join("/");
  console.log(`${b.padEnd(18)} waitingPeak MB: held ${peak("held")}, done ${peak("done")}, AA ${peak("AA")}; frames on disk after 3 s: held ${kept("held")}, done ${kept("done")}`);
  const out = inBlock.filter((r) => !counted(r));
  if (out.length) console.log(`${b.padEnd(18)} not counted: ${out.map((r) => `r${r.round} ${r.label} ${r.error ?? (r.void ? "VOID" : "arm not held")}`).join("; ")}`);
}

if (closeRows) {
  const C = rows(closeRows).filter((r) => r.cell !== "F");
  console.log("\nblock              cell  arm   closed at (have/total) -> frames kept on reopen, per round");
  for (const b of blocks(C)) for (const cell of ["C25", "C50", "C75"]) for (const arm of ["held", "done"]) {
    const rs = C.filter((r) => `${r.link} ${r.delivery}` === b && r.cell === cell && r.label === arm).sort((x, y) => x.round - y.round);
    if (rs.length) console.log(`${b.padEnd(18)} ${cell}   ${arm.padEnd(5)} ${rs.map((r) => r.error ? `r${r.round} ${r.error}` : `${r.closedAt}/${r.total} -> ${r.kept}`).join(", ")}`);
  }
}
