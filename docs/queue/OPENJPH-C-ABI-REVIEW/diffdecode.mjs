// node diffdecode.mjs <htj2k.js> <parDir> <cabiDir> <framesDir>: every frame through both builds via htj2k.js, at levels 0-3,
// on one reused decoder and on a fresh one, with undecodable inputs between; prints counts and every difference.
import { readFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import { createHash } from "node:crypto";
const [js, parDir, cabiDir, dir] = process.argv.slice(2);
globalThis.require = createRequire(import.meta.url);
globalThis.fetch = async (url) => new Response(readFileSync(url));
const files = readdirSync(dir).filter((f) => /\.(j2c|jph)$/.test(f)).sort();
const garbage = [new Uint8Array(0), new TextEncoder().encode("not a codestream at all, a README"), null];
const h = (b) => createHash("sha256").update(b).digest("hex").slice(0, 16);
async function run(build, tag, level) {
  globalThis.__dirname = build;
  const m = await import(`${js}?${tag}-${level}`);
  await m.init({ glue: `${build}/openjph.js`, wasm: `${build}/openjph.wasm`, dir: build, levels: { frames: 1e9, level } });
  const out = [];
  let k = 0;
  for (const f of files) {
    const cs = new Uint8Array(readFileSync(`${dir}/${f}`));
    for (const avoid of [false, true]) {
      for (const bytes of [cs, garbage[k++ % 3] ?? cs.subarray(0, cs.length >> 1)]) {
        try {
          const r = m.decodeFrame(bytes, { index: 0 }, avoid);
          out.push(`${f} L${level} avoid=${avoid} n=${bytes.length}: ${JSON.stringify(r.info)} ${r.byteCount} ${r.range.min}..${r.range.max} ${r.route} ${h(new Uint8Array(r.pixels.buffer ?? r.pixels, r.pixels.byteOffset ?? 0, r.pixels.byteLength))}`);
        } catch (e) {
          out.push(`${f} L${level} avoid=${avoid} n=${bytes.length}: threw`);
        }
      }
    }
  }
  return out;
}
let same = 0, diff = 0, decoded = 0, threw = 0;
for (const level of [0, 1, 2, 3]) {
  const a = await run(parDir, "par", level), b = await run(cabiDir, "cabi", level);
  a.forEach((x, i) => {
    if (x === b[i]) { same++; x.includes(": threw") ? threw++ : decoded++; }
    else { diff++; if (diff <= 15) console.log(`DIFF\n  par  ${x}\n  cabi ${b[i]}`); }
  });
}
console.log(`frames ${files.length}; outcomes equal ${same} (decoded ${decoded}, refused ${threw}); different ${diff}`);
