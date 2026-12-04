// The stages of lab/exact-stages/run.mjs's rows, medians and ranges by press order (1, the load's first, cold).
//   node lab/exact-stages/summary.mjs ROWS.jsonl
import { readFileSync } from "node:fs";

/** Each stage ends at a stamp; its start is the stamp before. lab/exact-stages/README.md §Stages */
export const STAGES = [
  ["page to controller", (r) => r.asked - r.press],
  ["controller to downloader", (r) => r.stamps.ask - r.asked],
  ["wire (ask to last byte)", (r) => r.stamps.lastByte - r.stamps.ask],
  ["queued for the decoder", (r) => r.stamps.dispatched - r.stamps.lastByte],
  ["to the decoder", (r) => r.stamps.decodeStart - r.stamps.dispatched],
  ["decode and check", (r) => r.stamps.decodeEnd - r.stamps.decodeStart],
  ["decoder to controller", (r) => r.resolved - r.stamps.decodeEnd],
  ["to the paint", (r) => r.paint.start - r.resolved],
  ["paint", (r) => r.paint.end - r.paint.start],
  ["paint to label", (r) => r.label - r.paint.end],
  ["total (press to label)", (r) => r.label - r.press],
];

const median = (xs) => {
  const s = [...xs].sort((a, b) => a - b);
  return s.length % 2 ? s[s.length >> 1] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2;
};

export function summary(rows) {
  const orders = [...new Set(rows.map((r) => r.order))].sort();
  const cell = (xs) => `${median(xs).toFixed(1)} (${Math.min(...xs).toFixed(1)}–${Math.max(...xs).toFixed(1)})`;
  const lines = [`| stage, ms | ${orders.map((o) => `press ${o}, n=${rows.filter((r) => r.order === o).length}`).join(" | ")} |`,
    `| --- | ${orders.map(() => "---").join(" | ")} |`];
  for (const [name, f] of STAGES) lines.push(`| ${name} | ${orders.map((o) => cell(rows.filter((r) => r.order === o).map(f))).join(" | ")} |`);
  return lines.join("\n");
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map((l) => JSON.parse(l));
  const bad = rows.filter((r) => r.exact !== true || !r.paint || r.errors.length);
  if (bad.length) console.log(`refused rows: ${bad.map((r) => `load ${r.load} press ${r.order}`).join(", ")}`);
  console.log(summary(rows.filter((r) => !bad.includes(r))));
}
