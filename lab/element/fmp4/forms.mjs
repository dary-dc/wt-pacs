// FMP4-WT's two forms of one clip: docs/video-containers/evidence/fmp4-wt.md §1.
//   node forms.mjs SET_DIR OUT [frames]   (SET_DIR as lab/av1/fetch_data.sh writes it; ffmpeg with libaom-av1)
// OUT/c: the product's AV1 payloads, one temporal unit a frame; OUT/s: the same frames as fragments, the init segment last.
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fragment, initSegment, TIMESCALE } from "./fmp4.js";

const [setDir, out, framesArg] = process.argv.slice(2);
const meta = JSON.parse(readFileSync(path.join(setDir, "metadata.json")));
const { width: W, height: H } = meta;
const N = Math.min(Number(framesArg || meta.frameCount), meta.frameCount);
const G = 8, RATE = 32;
const DURATION = TIMESCALE / RATE;

const cw = Math.ceil(W / 2), ch = Math.ceil(H / 2);
const neutral = Buffer.alloc(2 * cw * ch, 128);
const y4m = [Buffer.from(`YUV4MPEG2 W${W} H${H} F${RATE}:1 Ip A1:1 C420jpeg XCOLORRANGE=FULL\n`)];
for (let i = 0; i < N; i++) y4m.push(Buffer.from("FRAME\n"), readFileSync(path.join(setDir, `${String(i).padStart(3, "0")}.raw`)), neutral);
const obu = execFileSync("ffmpeg", ["-loglevel", "error", "-f", "yuv4mpegpipe", "-i", "-", "-c:v", "libaom-av1", "-cpu-used", "6",
  "-crf", "8", "-b:v", "0", "-lag-in-frames", "0", "-auto-alt-ref", "0", "-aq-mode", "0", "-denoise-noise-level", "0", "-threads", "1",
  "-g", String(G), "-keyint_min", String(G), "-pix_fmt", "yuv420p", "-color_range", "pc", "-f", "obu", "-"],
{ input: Buffer.concat(y4m), maxBuffer: 1 << 28 });

/** Temporal units: each starts at a temporal delimiter OBU. */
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

const payload = (tu) => {
  const head = Buffer.alloc(20);
  head.set([1, 8, 8, 0, 0, 0, 0, 0]);
  head.writeUInt32LE(0, 8);
  head.writeUInt32LE(1, 12);
  head.writeUInt32LE(tu.length, 16);
  return Buffer.concat([head, tu]);
};
const forms = { c: [], s: [] };
units.forEach(([a, b], i) => {
  const tu = new Uint8Array(obu.subarray(a, b));
  forms.c.push(payload(tu));
  forms.s.push(Buffer.from(fragment(tu, i, i % G === 0, DURATION)));
});
forms.s.push(Buffer.from(initSegment(new Uint8Array(obu.subarray(...units[0])), W, H)));
for (const [form, entries] of Object.entries(forms)) {
  mkdirSync(path.join(out, form), { recursive: true });
  entries.forEach((e, i) => writeFileSync(path.join(out, form, `${String(i).padStart(3, "0")}.av1`), e));
  writeFileSync(path.join(out, form, "metadata.json"), JSON.stringify({ frameCount: entries.length, codec: "av1", width: W, height: H, groupLength: G, rate: RATE, form }));
}
const sum = (a) => a.reduce((s, e) => s + e.length, 0);
console.log(JSON.stringify({ frames: N, c: sum(forms.c), s: sum(forms.s.slice(0, N)), init: forms.s[N].length,
  perFrame: forms.c.map((e, i) => forms.s[i].length - e.length) }));
