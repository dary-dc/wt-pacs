import { writeFileSync } from "node:fs";
const dir = process.argv[2]; const N = 2, FP = "0123456789abcdef";
const exact = { frameCount: N, codec: "htj2k", width: 4, height: 4, bitsStored: 12, signed: false, photometric: "MONOCHROME2", sourceFingerprint: FP, digests: { algorithm: "xxh3-64", frames: Array(N).fill("fedcba9876543210") } };
const view = { ...exact, digests: undefined, codec: "av1", lossy: { q: 8, g: 1, depth: 12 }, exactSeries: "s" };
function bundle(meta, frames = meta.frameCount) { const m = Buffer.from(JSON.stringify(meta)); const h = Buffer.alloc(16 + 12 * frames); h.write("SBND", 0, "latin1"); h.writeUInt32LE(1, 4); h.writeUInt32LE(m.length, 8); h.writeUInt32LE(frames, 12); for (let i = 0; i < frames; i++) { h.writeBigUInt64LE(BigInt(h.length + m.length + i), 16 + 12 * i); h.writeUInt32LE(1, 24 + 12 * i); } return Buffer.concat([h, m, Buffer.alloc(frames)]); }
for (const [id, meta, own = meta] of [["s", exact, { ...exact, sourceFingerprint: "aaaaaaaaaaaaaaaa" }], ["s-q8-g1", view], ["s-q8-g8", view], ["t", { ...exact, sourceFingerprint: "bbbbbbbbbbbbbbbb" }], ["t-q8-g8", { ...view, exactSeries: "t", sourceFingerprint: "bbbbbbbbbbbbbbbb" }]]) {
  writeFileSync(`${dir}/${id}.metadata.json`, JSON.stringify(meta)); writeFileSync(`${dir}/${id}.sbnd`, bundle(own)); }
