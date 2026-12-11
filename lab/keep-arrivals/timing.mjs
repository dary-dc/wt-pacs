// run.mjs's two-tree rows read by the timing rule of docs/queue/KEEP-ARRIVALS-BUILD.md: the jump's time, N / P per preset, cell and form.
//
//   node timing.mjs timing.jsonl
import { readFileSync } from "node:fs";

const median = (xs) => { const s = [...xs].sort((a, b) => a - b); return (s[(s.length - 1) >> 1] + s[s.length >> 1]) / 2; };

/** Bootstrap 95 % interval of median(b) / median(a), seeded so a re-read prints the same. */
export function ratioInterval(a, b, draws = 2000) {
  let seed = 1;
  const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const pick = (xs) => xs.map(() => xs[Math.floor(rand() * xs.length)]);
  const r = Array.from({ length: draws }, () => median(pick(b)) / median(pick(a))).sort((x, y) => x - y);
  return [r[Math.floor(draws * 0.025)], r[Math.floor(draws * 0.975)]];
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map((l) => JSON.parse(l));
  const by = new Map();
  for (const r of rows) {
    if (r.error || r.void) continue;
    const [tree, preset] = r.arm.split(":");
    const key = `${r.form} ${r.cell} ${preset}`;
    if (!by.has(key)) by.set(key, {});
    (by.get(key)[tree] ??= []).push(r.jumpMs);
  }
  console.log(`rows ${rows.length}, kept ${rows.filter((r) => !r.error && !r.void).length}`);
  for (const [key, arms] of [...by].sort()) {
    const p = median(arms.P), n = median(arms.N);
    const aa = arms.AA ? median(arms.AA) / p : 1;
    const band = Math.max(30 / p, 0.05, Math.abs(aa - 1));
    const [lo, hi] = ratioInterval(arms.P, arms.N);
    const verdict = n / p - 1 > band ? "WORSE" : 1 - n / p > band ? "better" : "tie";
    console.log(`${key} | P ${p.toFixed(0)} ms (${arms.P.length})${arms.AA ? ` AA x${aa.toFixed(3)}` : ""} | N x${(n / p).toFixed(3)} [${lo.toFixed(2)}-${hi.toFixed(2)}] (${arms.N.length}) | band ±${(band * 100).toFixed(1)} % | ${verdict}`);
  }
}
