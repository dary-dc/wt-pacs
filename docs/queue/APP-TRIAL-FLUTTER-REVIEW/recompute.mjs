// Recompute every kept paint of the run from the bundle with the product's decoder: samples, digest, display, reference paint.
//   node recompute.mjs REPO BUNDLE METADATA ARTIFACT_DIR...    each ARTIFACT_DIR holds <round>-<kind>/ as the run left it
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
globalThis.require = createRequire(import.meta.url);
globalThis.__dirname = "/tmp";
const [repo, bundle, metaFile, ...systems] = process.argv.slice(2);
const realFetch = globalThis.fetch;
globalThis.fetch = async (u) => {
  const p = u instanceof URL ? u.pathname : String(u);
  if (p.startsWith("/")) { const b = fs.readFileSync(p); return { arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), text: async () => b.toString() }; }
  return realFetch(u);
};
const { built } = await import(`${repo}/client/decode/wasm-glue.js`);
const ht = await import(`${repo}/client/decode/htj2k.js`);
const { hasher } = await import(`${repo}/client/decode/xxh3.js`);
const { paintReference } = await import(`${repo}/client/paint/reference.js`);
await ht.init(await built("openjph"));
const h = await hasher();
const b = fs.readFileSync(bundle);
const n = b.readUInt32LE(12);
const table = [...Array(n)].map((_, k) => ({ off: Number(b.readBigUInt64LE(16 + 12 * k)), len: b.readUInt32LE(24 + 12 * k) }));
const meta = JSON.parse(fs.readFileSync(metaFile));
const mid = Math.floor(n / 2);
const decoded = new Map();
function frame(i) {
  if (!decoded.has(i)) {
    const { off, len } = table[i];
    const d = ht.decodeFrame(new Uint8Array(b.buffer, b.byteOffset + off, len));
    const bytes = new Uint8Array(d.pixels).slice();
    const s = new Uint16Array(bytes.buffer);
    let min = Infinity, max = -Infinity;
    for (const v of s) { if (v < min) min = v; if (v > max) max = v; }
    decoded.set(i, { bytes, s, min, max, digest: String(h.init().update(bytes).digest("hex")) });
  }
  return decoded.get(i);
}
// controller.js display's rule, no window in the metadata, no depth cut, no user window: the decoded range.
const browserVoi = (f) => ({ center: (f.min + f.max) / 2, width: Math.max(1, Math.abs(f.max - f.min) + 1) });
const differ = (a, c) => { let count = 0, worst = 0; for (let k = 0; k < a.length; k++) { const x = Math.abs(a[k] - c[k]); if (x) count++; worst = Math.max(worst, x); } return { count, worst, bytes: a.length === c.length }; };
for (const sys of systems) {
  for (const visit of fs.readdirSync(sys).filter((d) => /^\d+-(plain|change)$/.test(d)).sort()) {
    const dir = path.join(sys, visit);
    const rows = JSON.parse(fs.readFileSync(path.join(dir, `${visit.split("-")[1]}.json`)));
    const out = { sys: path.basename(sys), visit };
    for (const [i, name] of [[0, "first"], [mid, "jump"], [(mid + 10) % n, "scroll"]]) {
      const f = frame(i);
      const kept = fs.readFileSync(path.join(dir, `${name}.samples`));
      const display = rows.paints.find((p) => p.i === i && p.display).display;
      const want = browserVoi(f);
      const ref = paintReference({ width: meta.width, height: meta.height, bits: meta.bitsStored, components: 1, signed: false, samples: f.s }, display, rows.side, rows.side, 1);
      out[name] = {
        i,
        digest: f.digest === meta.digests.frames[i],
        samples: Buffer.compare(kept, Buffer.from(f.bytes)) === 0,
        display: display.voi.center === want.center && display.voi.width === want.width && display.rescale.slope === 1 && display.rescale.intercept === 0,
        paint: differ(fs.readFileSync(path.join(dir, `${name}.rgba`)), ref),
      };
    }
    console.log(JSON.stringify(out));
  }
}
