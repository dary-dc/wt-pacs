import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
const [R, STUD, B] = process.argv.slice(2);
globalThis.require = createRequire(import.meta.url);
globalThis.fetch = async (url) => new Response(readFileSync(String(url).replace(/^file:\/\//, "")));
const { built } = await import(`${R}/client/decode/wasm-glue.js`);
const htj2k = await import(`${R}/client/decode/htj2k.js`);
const { readBundle } = await import(`${R}/lab/devices/sbnd.js`);
const d = await built("openjph"); globalThis.__dirname = d.dir; await htj2k.init(d);
const b = readFileSync(`${STUD}/dbts_b1-middle.lossy.sbnd`);
const { frames } = readBundle(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
let maxd = 0, diffPx = 0, total = 0;
for (const f of frames) {
  writeFileSync("/tmp/claude-0/chk/f.j2c", f);
  execFileSync(`${B}/openjph/bin/ojph_expand`, ["-i", "/tmp/claude-0/chk/f.j2c", "-o", "/tmp/claude-0/chk/o.pgm"], { env: { LD_LIBRARY_PATH: `${B}/openjph/lib` } });
  const pgm = readFileSync("/tmp/claude-0/chk/o.pgm"); const w = new Uint8Array(htj2k.decodeFrame(new Uint8Array(f)).sab);
  const nat = pgm.subarray(pgm.length - w.length); const got = new Uint16Array(w.buffer, w.byteOffset, w.length / 2);
  for (let i = 0; i < got.length; i++) { const n = (nat[2 * i] << 8) | nat[2 * i + 1]; const e = Math.abs(n - got[i]); if (e) diffPx++; if (e > maxd) maxd = e; total++; }
}
console.log(`native vs WASM, lossy: ${diffPx}/${total} samples differ (${(100 * diffPx / total).toFixed(3)} %), max |diff| ${maxd}`);
