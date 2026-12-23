// Rebuild a visit's kept files (.samples from the product's decoder, .rgba = paintReference) so verdict.mjs can be mutated.
import fs from "node:fs";
import { createRequire } from "node:module";
globalThis.require = createRequire(import.meta.url);
globalThis.__dirname = "/tmp";
const [repo, bundle, metaFile, visitDir, kind] = process.argv.slice(2);
const realFetch = globalThis.fetch;
globalThis.fetch = async (u) => {
  const p = u instanceof URL ? u.pathname : String(u);
  if (p.startsWith("/")) { const b = fs.readFileSync(p); return { arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), text: async () => b.toString() }; }
  return realFetch(u);
};
const { built } = await import(`${repo}/client/decode/wasm-glue.js`);
const ht = await import(`${repo}/client/decode/htj2k.js`);
const { paintReference } = await import(`${repo}/client/paint/reference.js`);
await ht.init(await built("openjph"));
const b = fs.readFileSync(bundle);
const n = b.readUInt32LE(12);
const table = [...Array(n)].map((_, k) => ({ off: Number(b.readBigUInt64LE(16 + 12 * k)), len: b.readUInt32LE(24 + 12 * k) }));
const meta = JSON.parse(fs.readFileSync(metaFile));
const rows = JSON.parse(fs.readFileSync(`${visitDir}/${kind}.json`));
const mid = Math.floor(n / 2);
for (const [i, name] of [[0, "first"], [mid, "jump"], [(mid + 10) % n, "scroll"]]) {
  const { off, len } = table[i];
  const d = ht.decodeFrame(new Uint8Array(b.buffer, b.byteOffset + off, len));
  fs.writeFileSync(`${visitDir}/${name}.samples`, new Uint8Array(d.pixels));
  const display = rows.paints.find((p) => p.i === i && p.display).display;
  const frame = { width: meta.width, height: meta.height, bits: meta.bitsStored, components: 1, signed: false, samples: new Uint16Array(d.pixels) };
  fs.writeFileSync(`${visitDir}/${name}.rgba`, paintReference(frame, display, rows.side, rows.side, 1));
}
