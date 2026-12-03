// Independent check of the lossy bundle: node WASM decode -> SHA-256 vs cloud cell D, XXH3 vs bundle meta, error vs source.
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { createHash } from "node:crypto";
const R = process.argv[2], STUD = process.argv[3], SRC = process.argv[4], CELLD = process.argv[5];
globalThis.require = createRequire(import.meta.url);
globalThis.fetch = async (url) => new Response(readFileSync(String(url).replace(/^file:\/\//, "")));
const { built } = await import(`${R}/client/decode/wasm-glue.js`);
const htj2k = await import(`${R}/client/decode/htj2k.js`);
const { hasher } = await import(`${R}/client/decode/xxh3.js`);
const { readBundle } = await import(`${R}/lab/devices/sbnd.js`);
const d = await built("openjph"); globalThis.__dirname = d.dir; await htj2k.init(d);
const xxh3 = await hasher();
const celld = JSON.parse(readFileSync(CELLD, "utf8"));
for (const kind of ["htj2k", "lossy"]) {
  const b = readFileSync(`${STUD}/dbts_b1-middle.${kind}.sbnd`);
  const { meta, frames } = readBundle(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
  let shaEq = 0, xxEq = 0, worstPsnr = 1e9, maxErr = 0;
  frames.forEach((f, k) => {
    const out = new Uint8Array(htj2k.decodeFrame(new Uint8Array(f)).sab);
    if (kind === "lossy" && createHash("sha256").update(out).digest("hex") === celld.wasm_sha256[k]) shaEq++;
    if (xxh3.init().update(out).digest("hex") === meta.digests.frames[k] || xxh3.init().update(out).digest() === meta.digests.frames[k]) xxEq++;
    const src = new Uint16Array(readFileSync(`${SRC}/${String(meta.excerpt.first + k).padStart(3, "0")}.raw`).buffer.slice(0));
    const got = new Uint16Array(out.buffer, out.byteOffset, out.byteLength / 2);
    let se = 0, m = 0; for (let i = 0; i < src.length; i++) { const e = got[i] - src[i]; se += e * e; if (Math.abs(e) > m) m = Math.abs(e); }
    const psnr = se === 0 ? Infinity : 10 * Math.log10(1023 * 1023 / (se / src.length));
    worstPsnr = Math.min(worstPsnr, psnr); maxErr = Math.max(maxErr, m);
  });
  console.log(`${kind}: ${frames.length} frames; xxh3 = meta ${xxEq}/${frames.length}; sha256 = cell D ${kind === "lossy" ? shaEq : "-"}; worst PSNR vs source ${worstPsnr.toFixed(2)} dB; max |err| ${maxErr}; digest type ${typeof meta.digests.frames[0]} ${meta.digests.frames[0]}`);
}
