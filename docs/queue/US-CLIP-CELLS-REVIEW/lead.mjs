// US-CLIP-CELLS-REVIEW: the exact arm read from the first ask. T0 fitted per load from frames 5.. as a_i - (b_0+..+b_i)/G;
// frame 0's delay a_0 - T0 in frame times b/G; T_sf against §1's in-order model from T0; the wait §1 predicts less (lag - 1) b/G.
//   node lead.mjs cell-2026-12-06.jsonl rerun-void-2026-12-06.jsonl   (a relay's VOID voids its own file's loads of that cell)
import fs from 'node:fs';
const med = (a) => { const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const cells = new Map();
for (const f of process.argv.slice(2)) {
  const rows = fs.readFileSync(f, 'utf8').trim().split('\n').map(JSON.parse);
  const voided = new Set(rows.filter((r) => r.kind === 'relay' && r.void).map((r) => `${r.set} ${r.k}`));
  for (const r of rows) {
    if (r.kind || r.arm !== 'E' || voided.has(`${r.set} ${r.k}`)) continue;
    const n = r.bytes.length, per = 1000 / r.rate, G = r.kbit / 8; // G in bytes a ms
    const a = Array.from({ length: n }, (_, i) => r.at[i]);
    let cum = 0; const t0 = [];
    a.forEach((x, i) => { cum += r.bytes[i]; if (i >= 5) t0.push(x - cum / G); });
    const T0 = med(t0), bG = cum / n / G;
    const tsf = Math.max(...a.map((x, i) => x - i * per));
    const lag = (a[0] - T0) / bG;
    const pred = Math.max(0, (n - 1) * (bG - per));
    const c = cells.get(`${r.set} ${r.k}`) ?? { n, bG, loads: [] };
    c.loads.push({ T0, lag, tsf, model: T0 + Math.max(bG, n * bG - (n - 1) * per), wait: tsf - a[0], pred, predLag: Math.max(0, pred - (lag - 1) * bG) });
    cells.set(`${r.set} ${r.k}`, c);
  }
}
console.log('| clip | k | N | b/G ms | frame 0 after T0, frames | T_sf | §1 from T0 | wait | §1 wait | §1 wait less the lag | zero-wait G/G* |');
console.log('| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |');
for (const [key, c] of [...cells].sort()) {
  const m = (f) => med(c.loads.map(f));
  const lag = m((l) => l.lag);
  console.log(`| ${key.replace(' ', ' | ')} | ${c.n} | ${c.bG.toFixed(1)} | ${lag.toFixed(1)} | ${m((l) => l.tsf).toFixed(0)} | ${m((l) => l.model).toFixed(0)} | ${m((l) => l.wait).toFixed(0)} | ${m((l) => l.pred).toFixed(0)} | ${m((l) => l.predLag).toFixed(0)} | ${((c.n - lag) / (c.n - 1)).toFixed(2)} |`);
}
