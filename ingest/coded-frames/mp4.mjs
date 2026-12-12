// An optimal-quality ultrasound view as one progressive MP4, the clip `?play=element-url` plays from its URL: the samples are
// the transport file's own AV1 frames, so nothing the exact path reads changes. docs/design/us-element-play.md §8
//
//   node ingest/coded-frames/mp4.mjs ID.sbnd ID.metadata.json ID.mp4     exit 3, nothing written, for a series the element does not play
import { readFileSync, renameSync, writeFileSync } from "node:fs";
import { parsePayload } from "../../client/decode/av1-payload.js";
import { frameTicks, progressive } from "../../client/view-element/fmp4.js";
import { headerOf, unfit } from "../../client/view-element/element.js";

/** Each frame's bytes of an SBND bundle: docs/FIXTURES.md §SBND series bundle. */
export function frames(file) {
  const v = new DataView(file.buffer, file.byteOffset, file.byteLength);
  if (String.fromCharCode(...file.subarray(0, 4)) !== "SBND" || v.getUint32(4, true) !== 1) throw new Error("not an SBND version 1 bundle");
  return Array.from({ length: v.getUint32(12, true) }, (_, i) => {
    const offset = Number(v.getBigUint64(16 + 12 * i, true));
    return file.subarray(offset, offset + v.getUint32(16 + 12 * i + 8, true));
  });
}

/** The clip's rate: the page's `cineFps` (client/viewer/viewer.js), which maps the video's time to a frame. */
export const fps = (meta) => 1000 / (meta.frameTimeMs ?? (meta.cineRate ? 1000 / meta.cineRate : 100));

/** The MP4 of series `meta` from its bundle's bytes. */
export function clip(sbnd, meta) {
  const units = frames(sbnd).map((f) => parsePayload(f).frames[0]);
  if (units.length !== meta.frameCount) throw new Error(`${units.length} frames in the bundle, ${meta.frameCount} in the metadata`);
  return progressive(headerOf(meta), meta.width, meta.height, units, meta.lossy.g, frameTicks(fps(meta)));
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const [sbnd, metaPath, out] = process.argv.slice(2);
  if (!out) {
    console.error("usage: mp4.mjs ID.sbnd ID.metadata.json ID.mp4");
    process.exit(2);
  }
  const meta = JSON.parse(readFileSync(metaPath, "utf8"));
  const why = unfit(meta);
  if (why) {
    console.error(`${metaPath}: no MP4 — ${why}`);
    process.exit(3);
  }
  const bytes = clip(new Uint8Array(readFileSync(sbnd)), meta);
  writeFileSync(`${out}.part`, bytes);
  renameSync(`${out}.part`, out);
  console.log(`${out}: ${meta.frameCount} frames, ${bytes.length} B`);
}
