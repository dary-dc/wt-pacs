// VIEW-DK-DESIGN-FIX: ask-model.md §14.2's corrected order(c, n, D, K, ...) against today's #parts, and the keep part it leaves at D = 1. docs/client/evidence/ask-model.md §14.2
// Run from a checkout of claude/release-v0 (62a084283): cp this file to lab/view-dk/ and run node lab/view-dk/dk-exact.mjs
import { wantFrom, windowOrder } from "../../client/view/controller.js";
const today = (preset, c, n, w, g, wanted, toward) => {
  const fillMode = preset !== "on-demand", keepAhead = preset === "window" && fillMode && w < n;
  if (keepAhead) return windowOrder(c, n, w, g, wanted, toward);
  const order = wantFrom(c, n, fillMode, w, g, wanted, toward);
  return { order, decode: order.length };
};
const order = (c, n, D, K, g, wanted, toward, clamp = true) => {
  const keep = clamp ? Math.min(K, Math.max(0, n - D)) : K;
  if (D === 1) return { order: keep ? [c, ...windowOrder(c, n, 1, g, wanted, toward).order.filter((i) => i !== c)] : [c], decode: 1 };
  if (keep === 0) { const o = wantFrom(c, n, true, D, g, wanted, toward); return { order: o, decode: o.length }; }
  return windowOrder(c, n, D, g, wanted, toward);
};
const presets = { default: (w) => [w, 0], "on-demand": () => [1, 0], window: (w, n) => [w, n] };
const run = (clamp) => {
  const bad = {}; let total = 0;
  for (const n of [1, 2, 8, 50, 64, 250]) for (const g of [1, 8]) for (const w of [1, 2, 16, 20, 50, 64, 120, 300]) for (const c of [0, 7, 25, n - 1].filter((c) => c < n))
    for (const toward of [0, 1, -1]) for (const wanted of [new Set(), new Set([Math.floor(c / g) + 1])]) for (const p of Object.keys(presets)) {
      total++; const [D, K] = presets[p](w, n);
      const a = today(p, c, n, w, g, wanted, toward), b = order(c, n, D, K, g, wanted, toward, clamp);
      if (a.decode !== b.decode || a.order.join() !== b.order.join()) { const k = `${p} ${w === 1 ? "w=1" : w >= n ? "w>=n" : "w<n"} g${g}`; bad[k] = (bad[k] ?? 0) + 1; }
    }
  console.log(`${clamp ? "clamped" : "unclamped (the mutant)"}: inputs ${total}, mismatches`, JSON.stringify(bad));
};
run(true); run(false);
// What setWant keeps coded (downloader.js: the decode part widened by wholeGroups, keepOrder the rest), D = 1, K = n.
const wholeGroups = (idx, g, n) => g === 1 ? idx : idx.flatMap((i) => Array.from({ length: Math.min(g, n - (i - (i % g))) - (i % g) }, (_, k) => i + k));
for (const [n, g, c] of [[64, 1, 25], [64, 8, 25], [50, 8, 0]]) {
  const { order: o, decode } = order(c, n, 1, n, g, new Set(), 0);
  const head = new Set(wholeGroups(o.slice(0, decode), g, n));
  console.log(`D 1 K ${n} n${n} g${g} c${c}: decode part ${head.size} frames, keep order ${o.slice(decode).filter((i) => !head.has(i)).length} frames`);
}
