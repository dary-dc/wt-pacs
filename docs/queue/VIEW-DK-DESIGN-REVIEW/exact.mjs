// VIEW-DK-DESIGN-REVIEW: today's #parts (controller.js) against ask-model.md §14.2's order(c, n, D, K, ...) for the three presets.
// Run from a checkout of claude/release-v0 (62a084283): cp this file to lab/view-dk/ and run node lab/view-dk/exact.mjs
import { wantFrom, windowOrder } from "../../client/view/controller.js";
const today = (preset, c, n, w, g, wanted, toward) => {
  const fillMode = preset !== "on-demand", keepAhead = preset === "window" && fillMode && w < n;
  if (keepAhead) return windowOrder(c, n, w, g, wanted, toward);
  const order = wantFrom(c, n, fillMode, w, g, wanted, toward); return { order, decode: order.length };
};
const proposed = (c, n, D, K, g, wanted, toward) => {
  if (D === 1) { const o = [c]; return { order: o, decode: 1 }; }
  if (K === 0) { const o = wantFrom(c, n, true, D, g, wanted, toward); return { order: o, decode: o.length }; }
  return windowOrder(c, n, D, g, wanted, toward);
};
const DK = { default: (w, n) => [w, 0], "on-demand": () => [1, 0], window: (w, n) => [w, n] };
const bad = {}; let total = 0;
for (const n of [1, 2, 8, 50, 64, 250]) for (const g of [1, 8]) for (const w of [1, 2, 16, 20, 50, 64, 120, 300]) for (const c of [0, 7, 25, n - 1].filter((c) => c < n))
  for (const toward of [0, 1, -1]) for (const wanted of [new Set(), new Set([Math.floor(c / g) + 1])]) for (const p of Object.keys(DK)) {
    total++; const [D, K] = DK[p](w, n);
    const a = today(p, c, n, w, g, wanted, toward), b = proposed(c, n, D, K, g, wanted, toward);
    if (a.decode !== b.decode || a.order.join() !== b.order.join()) { const k = `${p} ${w >= n ? "w>=n" : w === 1 ? "w=1" : "w<n"} g${g}`; (bad[k] ??= []).push({ n, w, c, toward, today: [a.order.length, a.decode], proposed: [b.order.length, b.decode] }); }
  }
console.log("inputs", total);
for (const [k, v] of Object.entries(bad)) console.log(k, v.length, JSON.stringify(v[0]));
const ex = (n, w, g, c, toward) => { const a = today("window", c, n, w, g, new Set(), toward), b = proposed(c, n, w, n, g, new Set(), toward);
  console.log(`window n${n} w${w} g${g} c${c} toward${toward}: today decode ${a.decode} order ${a.order.slice(0, 8)}... ; proposed decode ${b.decode} order ${b.order.slice(0, 8)}...`); };
ex(64, 300, 1, 25, 1); ex(64, 300, 8, 25, 0); ex(50, 50, 8, 0, 0);
// the fix the review suggests: K>0 only while D < n (K clamped to n - D)
let left = 0; for (const n of [1, 2, 8, 50, 64, 250]) for (const g of [1, 8]) for (const w of [2, 16, 20, 50, 64, 120, 300]) for (const c of [0, 7, 25, n - 1].filter((c) => c < n)) for (const toward of [0, 1, -1]) for (const wanted of [new Set(), new Set([Math.floor(c / g) + 1])]) for (const p of Object.keys(DK)) {
  const [D, K0] = DK[p](w, n), K = Math.min(K0, Math.max(0, n - D)); const a = today(p, c, n, w, g, wanted, toward), b = proposed(c, n, D, K, g, wanted, toward);
  if (a.decode !== b.decode || a.order.join() !== b.order.join()) left++; }
console.log("with K clamped to n - D, w >= 2: mismatches", left);
