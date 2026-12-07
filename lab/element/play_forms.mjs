// Protocol B's fixture (docs/design/us-element.md §6): a clip at Q 8 G 8, full range, in two forms, each as fragmented MP4 for the
// video element and as temporal units for WebCodecs, so both arms play the same frames.
//   node play_forms.mjs SET_DIR OUT   (SET_DIR as lab/av1/fetch_data.py writes it; ffmpeg with libaom-av1)
// OUT/<form>.mp4: the init segment, then one moof + mdat a frame. OUT/<form>.units: n, n u32 lengths, the units (hwclip.py's
// packing). OUT/E420-drop.mp4: E420 without the fragment of the first group's last frame, which no later frame references.
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { codecString, sequence } from "../../client/decode/av1-payload.js";
import { fragment, initSegment, TIMESCALE } from "./fmp4/fmp4.js";

const [setDir, out] = process.argv.slice(2);
const meta = JSON.parse(readFileSync(path.join(setDir, "metadata.json")));
const { width: W, height: H, frameCount: N } = meta;
const G = 8, RATE = 32, DROPPED = G - 1;

function encode(form) {
  const mono = form === "E400";
  const chroma = mono ? Buffer.alloc(0) : Buffer.alloc(2 * Math.ceil(W / 2) * Math.ceil(H / 2), 128);
  const y4m = [Buffer.from(`YUV4MPEG2 W${W} H${H} F${RATE}:1 Ip A1:1 ${mono ? "Cmono" : "C420jpeg"} XCOLORRANGE=FULL\n`)];
  for (let i = 0; i < N; i++) y4m.push(Buffer.from("FRAME\n"), readFileSync(path.join(setDir, `${String(i).padStart(3, "0")}.raw`)), chroma);
  return execFileSync("ffmpeg", ["-loglevel", "error", "-f", "yuv4mpegpipe", "-i", "-", "-c:v", "libaom-av1", "-cpu-used", "6",
    "-crf", "8", "-b:v", "0", "-lag-in-frames", "0", "-auto-alt-ref", "0", "-aq-mode", "0", "-denoise-noise-level", "0", "-threads", "1",
    "-g", String(G), "-keyint_min", String(G), "-pix_fmt", mono ? "gray" : "yuv420p", "-color_range", "pc", "-f", "obu", "-"],
  { input: Buffer.concat(y4m), maxBuffer: 1 << 28 });
}

/** Temporal units: each starts at a temporal delimiter OBU. */
function split(obu) {
  const units = [];
  for (let at = 0; at < obu.length; ) {
    const header = obu[at];
    let p = at + 1 + ((header >> 2) & 1), size = 0;
    for (let shift = 0; ; shift += 7) { const b = obu[p++]; size += (b & 127) * 2 ** shift; if (!(b & 128)) break; }
    if (((header >> 3) & 15) === 2) units.push([at, p + size]);
    else units.at(-1)[1] = p + size;
    at = p + size;
  }
  if (units.length !== N) throw new Error(`${units.length} temporal units for ${N} frames`);
  return units.map(([a, b]) => new Uint8Array(obu.subarray(a, b)));
}

mkdirSync(out, { recursive: true });
const forms = {};
for (const form of ["E420", "E400"]) {
  const units = split(encode(form));
  const fragments = units.map((u, i) => fragment(u, i, i % G === 0, TIMESCALE / RATE));
  const init = initSegment(units[0], W, H);
  writeFileSync(path.join(out, `${form}.mp4`), Buffer.concat([init, ...fragments]));
  if (form === "E420") writeFileSync(path.join(out, "E420-drop.mp4"), Buffer.concat([init, ...fragments.filter((_, i) => i !== DROPPED)]));
  const lengths = Buffer.alloc(4 * (units.length + 1));
  lengths.writeUInt32LE(units.length, 0);
  units.forEach((u, i) => lengths.writeUInt32LE(u.length, 4 * (i + 1)));
  writeFileSync(path.join(out, `${form}.units`), Buffer.concat([lengths, ...units]));
  forms[form] = { codec: codecString(sequence(units[0])), bytes: units.reduce((s, u) => s + u.length, 0) };
}
writeFileSync(path.join(out, "forms.json"), JSON.stringify({ clip: path.basename(setDir), width: W, height: H, frames: N, rate: RATE, g: G,
  dropped: DROPPED, forms }, null, 1) + "\n");
console.log(JSON.stringify(forms));
