// node sizes.mjs [ids]: a synthetic list index; "ids" adds the study list fields with identifiers (random text, little to compress).
// Synthetic list index: one row per exact series, with two AV1 views and a level series, list fields and dial fields.
import { gzipSync } from "node:zlib";
let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const id = (k, s) => `dbt_${String(k).padStart(6, "0")}${s}`;
function row(k) {
  const n = 40 + Math.floor(rnd() * 240), w = 2048 + Math.floor(rnd() * 8) * 64, h = 1664 + Math.floor(rnd() * 8) * 64;
  const dial = { n, w, h, bits: 12 };
  const str = (m) => Array.from({ length: m }, () => "ABCDEFGHIJKLMNOPQRSTUVWXYZ ^"[Math.floor(rnd() * 28)]).join("");
  const who = process.argv[2] !== "ids" ? {} : { patient: str(22), patientId: String(Math.floor(rnd() * 1e9)), birth: `19${10 + Math.floor(rnd() * 89)}0${1 + Math.floor(rnd() * 9)}1${Math.floor(rnd() * 9)}`, studyDate: `2026${String(1 + Math.floor(rnd() * 12)).padStart(2, "0")}${String(1 + Math.floor(rnd() * 28)).padStart(2, "0")}`, accession: String(Math.floor(rnd() * 1e8)), description: str(28) };
  return { ...who, id: id(k, ""), modality: rnd() < 0.7 ? "MG" : "US", frames: n, width: w, height: h,
    ways: [
      { text: "AV1 view, single frames", series: id(k, "_q8g1"), dial: { ...dial, codec: "av1", g: 1 } },
      { text: "AV1 view, groups of 16", series: id(k, "_q24g16"), dial: { ...dial, codec: "av1", g: 16 } },
      { text: "exact series", series: id(k, "_q8g1"), delivery: "exact" },
      { text: "resolution preview", series: id(k, "_q8g1"), delivery: "level" } ] };
}
for (const N of [10, 100, 1000, 10000, 100000]) {
  const rows = Array.from({ length: N }, (_, k) => row(k));
  const raw = Buffer.from(JSON.stringify(rows)); const gz = gzipSync(raw, { level: 6 });
  console.log(`${process.argv[2] ?? "no ids"}\t${N}\t${raw.length}\t${gz.length}\t${(raw.length / N).toFixed(0)}\t${(gz.length / N).toFixed(1)}`);
}
