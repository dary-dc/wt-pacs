// The trial's series: dbts_b1's 50 exact frame sizes, each a 16×16 HTJ2K codestream padded by COM segments, so the
// bytes on the wire are the fixture's and the decode is trivial. Its metadata states dbts_b1's size, so the view's
// memory window is dbts_b1's. lab/want-message/README.md
//
//   [FRAMES=600] [FRAME_BYTES=50000] [SIDE=400] node lab/want-message/series.mjs OUT_DIR && target/release/pack-series --metadata OUT_DIR/metadata.json \
//     --frames OUT_DIR/frames --output OUT_DIR/series.sbnd
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";

const root = path.resolve(import.meta.dirname, "../..");
const out = process.argv[2];
const exact = JSON.parse(readFileSync(path.join(root, "lab/transport-waste/sizes.json"))).exact;
// FRAME_BYTES set: the small-frame fixture, every frame that size; SIDE its stated width and height, so the view's
// memory window (256 MiB decoded) can hold the series whole.
const count = Number(process.env.FRAMES || exact.length);
const sizes = process.env.FRAME_BYTES ? Array.from({ length: count }, () => Number(process.env.FRAME_BYTES)) : exact;
const grey = readFileSync(path.join(root, "client/contract/frames/grey-16.j2c"));
const sot = grey.indexOf(Buffer.from([0xff, 0x90]));
// The frame check hashes the decoded pixels, the same in every frame.
const digest = readFileSync(path.join(root, "client/contract/frames/grey-16.xxh3"), "utf8").trim();

// A COM segment is FF64, its length (itself and the rest, at most 65535), Rcom 0 (binary), then its bytes.
function padded(size, seed) {
  const parts = [grey.subarray(0, sot)];
  let left = size - grey.length;
  for (let k = 0; left > 0; k++) {
    const body = Math.min(65531, Math.max(1, left - 6));
    const seg = Buffer.alloc(6 + body, (seed + k) & 0xff);
    seg.writeUInt16BE(0xff64, 0);
    seg.writeUInt16BE(4 + body, 2);
    seg.writeUInt16BE(0, 4);
    parts.push(seg);
    left -= seg.length;
  }
  parts.push(grey.subarray(sot));
  return Buffer.concat(parts);
}

mkdirSync(path.join(out, "frames"), { recursive: true });
sizes.forEach((size, i) => writeFileSync(path.join(out, "frames", `${String(i).padStart(3, "0")}.htj2k`), padded(size, i)));
writeFileSync(path.join(out, "metadata.json"), JSON.stringify({
  frameCount: sizes.length, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT", width: Number(process.env.SIDE || 2560), height: Number(process.env.SIDE || 3328), bitsStored: 10,
  window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: sizes.map(() => digest) },
}));
