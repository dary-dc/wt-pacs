/**
 * cell.mjs's rows read by docs/client/evidence/clip-delivery-by-rate.md §2: per (clip, k, arm) the medians and ranges of the
 * first picture, the time to stall-free play, the wait after the first picture and §1's prediction of it; then the
 * three verdict rules on the sound clips.
 *
 *   node lab/clip-switch/summary.mjs ROWS.jsonl [MORE.jsonl ...]   a relay's VOID voids its own file's loads of that (clip, k)
 */
import { readFileSync } from "node:fs";

const SOUND = ["uscine_crc1", "uscine_crc2", "uscine_crc3"];

/** T_sf = max over frames of (ready − i / r), ms after the first ask; null when a frame is missing. */
export function stallFree(at, n, rate) {
  let t = -Infinity;
  for (let i = 0; i < n; i++) {
    if (at[i] == null) return null;
    t = Math.max(t, at[i] - (i * 1000) / rate);
  }
  return t;
}

/** §1's model: frame i ready at T0 + (b_0 + … + b_i) / G, with T0 the load's first picture less one frame's time. */
export function predictedWait(bytes, kbit, rate, firstMs) {
  const t0 = firstMs - (bytes[0] * 8) / kbit;
  let sum = 0;
  const at = bytes.map((b) => t0 + ((sum += b) * 8) / kbit);
  return stallFree(at, bytes.length, rate) - firstMs;
}

const median = (xs) => { const s = [...xs].sort((a, b) => a - b); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

export function summarize(rows) {
  const voided = new Set(rows.filter((r) => r.kind === "relay" && r.void).map((r) => `${r.src} ${r.set} ${r.k}`));
  const cells = new Map();
  let left = 0;
  for (const r of rows.filter((r) => !r.kind)) {
    const n = r.bytes.length;
    const tsf = r.at && stallFree(r.at, n, r.rate);
    if (voided.has(`${r.src} ${r.set} ${r.k}`) || tsf == null || r.errors.length || r.inexact) { left += 1; continue; }
    const key = `${r.set} ${r.k} ${r.arm}`;
    if (!cells.has(key)) cells.set(key, { set: r.set, k: r.k, arm: r.arm, kbit: r.kbit, rate: r.rate, n, loads: [] });
    // Frame 0's ready time is the first picture for both arms: the controller's firstShownMs counts exact frames only.
    const first = r.at[0];
    cells.get(key).loads.push({ first, tsf, wait: tsf - first, pred: predictedWait(r.bytes, r.kbit, r.rate, first), fill: r.fillMs });
  }
  const out = [...cells.values()].map((c) => {
    const col = (f) => { const xs = c.loads.map(f); return { median: median(xs), min: Math.min(...xs), max: Math.max(...xs) }; };
    return { ...c, loads: c.loads.length, first: col((l) => l.first), tsf: col((l) => l.tsf), wait: col((l) => l.wait), pred: col((l) => l.pred), fill: col((l) => l.fill) };
  });
  return { cells: out, left, verdicts: verdicts(out) };
}

/** §2's rules, fixed before the run. */
export function verdicts(cells) {
  const get = (set, k, arm) => cells.find((c) => c.set === set && c.k === k && c.arm === arm && c.loads >= 3);
  const frameMs = (c) => 1000 / c.rate;
  const rule = (fn) => SOUND.map((set) => fn(set)).reduce((a, v) => (a === "not known" || v === "not known" ? "not known" : a && v), true);
  const above = rule((set) => [1.25, 2].every((k) => get(set, k, "E")) ? [1.25, 2].every((k) => { const c = get(set, k, "E"); return c.wait.median <= frameMs(c) + 50; }) : "not known");
  const below = rule((set) => {
    const [e, v] = [get(set, 0.5, "E"), get(set, 0.5, "V")];
    if (!e || !v) return "not known";
    return e.wait.median >= (e.n * frameMs(e)) / 4 && v.wait.median <= frameMs(v) + 50;
  });
  const near = rule((set) => {
    const e = get(set, 0.8, "E");
    if (!e) return "not known";
    return Math.abs(e.wait.median - e.pred.median) <= 0.3 * e.pred.median;
  });
  return { holdsAbove: above, neededBelow: below, thresholdAsTheory: near };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const rows = process.argv.slice(2).flatMap((file, src) => readFileSync(file, "utf8").trim().split("\n").map((l) => ({ ...JSON.parse(l), src })));
  const { cells, left, verdicts: v } = summarize(rows);
  const f = (x) => `${Math.round(x.median)} (${Math.round(x.min)}–${Math.round(x.max)})`;
  console.log("| clip | k | kbit/s | arm | loads | first picture ms | T_sf ms | wait after first ms | predicted wait ms | fill ms |");
  console.log("| --- | --: | --: | --- | --: | --: | --: | --: | --: | --: |");
  for (const c of cells) console.log(`| ${c.set} | ${c.k} | ${c.kbit} | ${c.arm} | ${c.loads} | ${f(c.first)} | ${f(c.tsf)} | ${f(c.wait)} | ${f(c.pred)} | ${f(c.fill)} |`);
  console.log(`\nloads left out: ${left}`);
  console.log(`rule 1, holds above G*: ${v.holdsAbove}; rule 2, needed below: ${v.neededBelow}; rule 3, threshold as theory: ${v.thresholdAsTheory}`);
}
