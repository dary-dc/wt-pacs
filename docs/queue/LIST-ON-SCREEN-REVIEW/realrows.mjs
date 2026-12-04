// node realrows.mjs LISTJS [port]: the list's real rowsOf over synthetic metadata (an exact series, its level series, two AV1 views a study), its rows' JSON bytes.
import { gzipSync } from "node:zlib";
const { rowsOf } = await import(process.argv[2]);
const port = process.argv[3] ? Number(process.argv[3]) : undefined;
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
  const rows = rowsOf(ids, metas, port);
  if (rows.length !== N) throw new Error(`rows ${rows.length}, not ${N}`);
  const raw = Buffer.from(JSON.stringify(rows)), gz = gzipSync(raw, { level: 6 });
  const metaGz = metas.reduce((s, m) => s + gzipSync(Buffer.from(JSON.stringify(m)), { level: 6 }).length, 0);
  console.log(`${port ?? "no port"}\t${N}\t${raw.length}\t${gz.length}\t${(raw.length / N).toFixed(0)}\t${(gz.length / N).toFixed(1)}\tmetadata gz a row ${(metaGz / N / 1024).toFixed(1)} KB`);
}
console.log(JSON.stringify(rowsOf(...(() => { const a = study(0); return [a.map(([i]) => i), a.map(([, m]) => m)]; })(), port)[0]));
