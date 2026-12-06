// Blind re-derivation from rows: Tsf = max_i(a_i - i/r) ms; first picture = a_0 (amended) and firstMs; wait = Tsf - first.
import fs from 'node:fs';
const files = process.argv.slice(2);
const cells = new Map(); let left = 0, leftVoid = 0, loadsAll = 0;
for (const f of files) {
  const rows = fs.readFileSync(f, 'utf8').trim().split('\n').map(JSON.parse);
  const voids = new Set(rows.filter(r => r.kind === 'relay' && r.void).map(r => `${r.set}|${r.k}`));
  for (const r of rows) {
    if (r.kind) continue; loadsAll++;
    const key = `${r.set}|${r.k}`;
    const n = r.bytes.length;
    const whole = Object.keys(r.at).length === n && (r.arm === 'V' ? r.delivered === 'view' : r.exact === n);
    if (voids.has(key)) { leftVoid++; continue; }
    if (!whole || r.errors.length) { left++; console.log('LEFT', f, key, r.arm, r.round, r.exact, n, r.errors); continue; }
    const per = 1000 / r.rate;
    let tsf = -Infinity; for (let i = 0; i < n; i++) tsf = Math.max(tsf, r.at[i] - i * per);
    const a0 = r.at[0];
    const meanB = r.bytes.reduce((s, b) => s + b, 0) / n;
    const G = r.kbit * 1000 / 8; // bytes/s
    const bG = meanB / G * 1000;
    const pred = Math.max(0, (n - 1) * (bG - per));
    const c = cells.get(key + '|' + r.arm) ?? []; c.push({ tsf, a0, wait: tsf - a0, waitF: r.firstMs == null ? null : tsf - r.firstMs, fill: r.fillMs, pred, n, per, file: f.split('/').pop() });
    cells.set(key + '|' + r.arm, c);
  }
}
const med = a => { const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
console.log('loads', loadsAll, 'voided', leftVoid, 'left other', left);
for (const [k, c] of [...cells].sort()) {
  const f = (x) => x == null ? '-' : x.toFixed(0);
  console.log(k.padEnd(24), 'n', c.length, 'Tsf', f(med(c.map(x => x.tsf))), 'a0', f(med(c.map(x => x.a0))), 'wait', f(med(c.map(x => x.wait))),
    'waitFirstMs', c[0].waitF == null ? '-' : f(med(c.map(x => x.waitF))), 'pred', f(c[0].pred), 'bound', f(c[0].per + 50), 'dur', f(c[0].n * c[0].per), 'files', [...new Set(c.map(x=>x.file))].join(','));
}
