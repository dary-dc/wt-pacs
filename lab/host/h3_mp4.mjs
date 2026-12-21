// An optimal-quality AV1 series as one fragmented MP4, made by the element path's own writer (`fmp4.js` and `av1-payload.js`
// in DECODE, a checkout's client/decode/): the file arm S's element and fetch cells serve. docs/transport/delivery-prior-art.md
// §8.1. Writes OUT.mp4 and OUT.mp4.json (the codec string, frames, fps).
//
//   node lab/host/h3_mp4.mjs DECODE ID.sbnd ID.metadata.json OUT.mp4
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";

const [decode, sbnd, metaPath, out] = process.argv.slice(2);
if (!out) {
  console.log("h3_mp4.mjs DECODE ID.sbnd ID.metadata.json OUT.mp4");
  process.exit(2);
}
const { fragment, frameTicks, initSegment } = await import(path.resolve(decode, "fmp4.js"));
const { codecString, parsePayload, sequence } = await import(path.resolve(decode, "av1-payload.js"));

/** Each frame's bytes of an SBND bundle: docs/FIXTURES.md §SBND series bundle. */
export function frames(file) {
  const v = new DataView(file.buffer, file.byteOffset, file.byteLength);
  if (String.fromCharCode(...file.subarray(0, 4)) !== "SBND" || v.getUint32(4, true) !== 1) throw new Error("not an SBND version 1 bundle");
  const count = v.getUint32(12, true);
  return Array.from({ length: count }, (_, i) => {
    const at = 16 + 12 * i;
    const offset = Number(v.getBigUint64(at, true));
    return file.subarray(offset, offset + v.getUint32(at + 8, true));
  });
}

const meta = JSON.parse(readFileSync(metaPath, "utf8"));
if (meta.codec !== "av1" || !meta.lossy || !meta.sequenceHeader) throw new Error("not an optimal-quality AV1 series with its sequence header");
const header = Uint8Array.from(meta.sequenceHeader.match(/../g), (b) => parseInt(b, 16));
const fps = meta.cineRate ?? (meta.frameTimeMs ? 1000 / meta.frameTimeMs : 25);
const units = frames(readFileSync(sbnd)).map((f) => parsePayload(f).frames[0]);
const parts = [initSegment(header, meta.width, meta.height), ...units.map((u, k) => fragment(u, k, k % meta.lossy.g === 0, frameTicks(fps)))];
writeFileSync(out, Buffer.concat(parts));
const codecs = codecString(sequence(header));
writeFileSync(`${out}.json`, `${JSON.stringify({ codecs, frames: units.length, fps, g: meta.lossy.g })}\n`);
console.log(`${out}: ${units.length} frames, ${parts.reduce((n, p) => n + p.length, 0)} bytes, codecs ${codecs}`);
