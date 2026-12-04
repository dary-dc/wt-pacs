// node apart.mjs LISTJS: realrows.mjs (its generator copied, same seed), port 4433, each view's dial fields moved out of its link into its own field and port dropped (LIST-ON-SCREEN.md §4.1's shape); the real rowsOf over synthetic metadata (an exact series, its level series, two AV1 views a study), its rows' JSON bytes.
import { gzipSync } from "node:zlib";
const { rowsOf } = await import(process.argv[2]);
const DIAL = ["n", "size", "bits", "lossy", "fp"];
const apart = (row) => ({ ...row, ways: row.ways.map(({ text, href }) => {
  const u = new URL(href, "http://h");
  if (!u.searchParams.has("n")) return { text, href };
  const dial = Object.fromEntries(DIAL.map((k) => [k, u.searchParams.get(k)]));
  for (const k of ["port", ...DIAL]) u.searchParams.delete(k);
  return { text, href: u.pathname + u.search, dial };
}) });
const port = 4433;
let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const hex = () => Array.from({ length: 16 }, () => "0123456789abcdef"[Math.floor(rnd() * 16)]).join("");
function study(k) {
  const id = `dbt_${String(k).padStart(6, "0")}`, n = 40 + Math.floor(rnd() * 240);
  const w = 2048 + Math.floor(rnd() * 8) * 64, h = 1664 + Math.floor(rnd() * 8) * 64, fp = hex();
  const base = { frameCount: n, width: w, height: h, bitsStored: 12, signed: false, modality: rnd() < 0.7 ? "MG" : "US", sourceFingerprint: fp };
  const exact = { ...base, codec: "htj2k", digests: { algorithm: "xxh3-64", frames: Array.from({ length: n }, hex) } };
  const level = { ...exact, resolutionPreview: { levels: 2 } };
  const view = (g) => ({ ...base, codec: "av1", exactSeries: id, lossy: { q: 8, g, depth: 10 }, digests: { algorithm: "xxh3-64", frames: Array.from({ length: n }, hex) } });
  return [[id, exact], [`${id}-level`, level], [`${id}-q8-g1`, view(1)], [`${id}-q8-g8`, view(8)]];
}
for (const N of [10, 100, 1000]) {
  const all = Array.from({ length: N }, (_, k) => study(k)).flat();
  const ids = all.map(([i]) => i), metas = all.map(([, m]) => m);
  const rows = rowsOf(ids, metas, port).map(apart);
  if (rows.length !== N) throw new Error(`rows ${rows.length}, not ${N}`);
  const raw = Buffer.from(JSON.stringify(rows)), gz = gzipSync(raw, { level: 6 });
  const metaGz = metas.reduce((s, m) => s + gzipSync(Buffer.from(JSON.stringify(m)), { level: 6 }).length, 0);
  console.log(`apart\t${N}\t${raw.length}\t${gz.length}\t${(raw.length / N).toFixed(0)}\t${(gz.length / N).toFixed(1)}\tmetadata gz a row ${(metaGz / N / 1024).toFixed(1)} KB`);
}
console.log(JSON.stringify(apart(rowsOf(...(() => { const a = study(0); return [a.map(([i]) => i), a.map(([, m]) => m)]; })(), port)[0])));
