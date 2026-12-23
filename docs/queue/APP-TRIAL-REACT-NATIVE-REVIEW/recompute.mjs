// Recompute the trial's paints from the bundle: decode, digest, paintReference, against the screenshot's crop.
import fs from "node:fs";
import { createRequire } from "node:module";
globalThis.require = createRequire(import.meta.url);
globalThis.__dirname = "/tmp";
const [repo, bundle, metaFile, rowsFile, crop] = process.argv.slice(2);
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
const metaLen = b.readUInt32LE(8), n = b.readUInt32LE(12);
const table = [...Array(n)].map((_, k) => ({ off: Number(b.readBigUInt64LE(16 + 12 * k)), len: b.readUInt32LE(24 + 12 * k) }));
const meta = JSON.parse(fs.readFileSync(metaFile));
const rows = JSON.parse(fs.readFileSync(rowsFile));
console.log("hasher keys", Object.keys(h));
const out = {};
for (const i of [0, Math.floor(n / 2), (Math.floor(n / 2) + 10) % n]) {
  const { off, len } = table[i];
  const d = ht.decodeFrame(new Uint8Array(b.buffer, b.byteOffset + off, len));
  const bytes = new Uint8Array(d.pixels);
  const dig = h.init().update(bytes).digest("hex");
  const display = rows.paints.find((p) => p.i === i && p.display)?.display;
  const frame = { width: meta.width, height: meta.height, bits: meta.bitsStored, components: 1, signed: false, samples: new Uint16Array(d.pixels) };
  const ref = paintReference(frame, display, rows.side, rows.side, 1);
  out[i] = { digest: String(dig), want: meta.digests.frames[i], refSha: (await import("node:crypto")).createHash("sha1").update(ref).digest("hex").slice(0, 12) };
  if (i === (Math.floor(n / 2) + 10) % n && crop) {
    const c = fs.readFileSync(crop);
    let diff = 0, worst = 0;
    for (let k = 0; k < c.length; k++) { const x = Math.abs(c[k] - ref[k]); if (x) diff++; worst = Math.max(worst, x); }
    out[i].screen = { bytes: c.length, refBytes: ref.length, diff, worst };
  }
}
console.log(JSON.stringify(out));
