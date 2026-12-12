// node client/view-element/fmp4.test.mjs — the fMP4 writer the element path appends: the init segment's description of the
// stream, a full-range stream's colour box, each fragment's placement and its sample without temporal delimiters; and the
// progressive file `?play=element-url` plays: its moov first, its tables, each sample in place.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { sequence } from "../decode/av1-payload.js";
import { TIMESCALE, fragment, frameTicks, initSegment, progressive, sample } from "./fmp4.js";

const AV1 = fileURLToPath(new URL("../contract/av1/", import.meta.url));
let failed = 0;
const check = (ok, what) => ok || (failed++, console.error(`FAIL ${what}`));

/** The boxes of `bytes` from `at` to `end`, by type, their bodies; the containers named are walked into. */
const CONTAINERS = new Set(["moov", "trak", "mdia", "minf", "stbl", "moof", "traf", "mvex", "dinf"]);
function boxes(bytes, at = 0, end = bytes.length, out = {}) {
  const v = new DataView(bytes.buffer, bytes.byteOffset);
  while (at < end) {
    const size = v.getUint32(at);
    const type = String.fromCharCode(...bytes.subarray(at + 4, at + 8));
    out[type] = bytes.subarray(at + 8, at + size);
    if (CONTAINERS.has(type)) boxes(bytes, at + 8, at + size, out);
    if (type === "stsd") boxes(bytes, at + 16, at + size, out);
    if (type === "av01") boxes(bytes, at + 8 + 78, at + size, out);
    at += size;
  }
  return out;
}
const unit = (name) => new Uint8Array(readFileSync(`${AV1}${name}.av1`));
const temporalDelimiter = Uint8Array.of(0x12, 0);

/** The init segment carries the sequence header OBU whole in av1C, its fields from the header, and the track's size. */
{
  const key = unit("yuv420");
  const s = sequence(key);
  const b = boxes(initSegment(key, 552, 420));
  check(b.ftyp && b.moov && b.mvex && b.trex, "ftyp, moov and mvex with trex: a fragmented file");
  check(b.av1C[0] === 0x81 && b.av1C[1] === ((s.profile << 5) | s.level), "av1C: marker, version, profile and level from the header");
  check(b.av1C[2] === ((s.mono << 4) | (s.ss[0] << 3) | (s.ss[1] << 2) | s.csp), "av1C: mono and subsampling from the header");
  check(sequence(b.av1C.subarray(4))?.mc === s.mc, "av1C's configOBUs: the sequence header OBU, readable alone");
  const v = new DataView(b.av01.buffer, b.av01.byteOffset);
  check(v.getUint16(24) === 552 && v.getUint16(26) === 420, "the sample entry's width and height");
  check(new DataView(b.mdhd.buffer, b.mdhd.byteOffset).getUint32(12) === TIMESCALE, "mdhd's timescale");
  check(!b.colr, "a limited-range stream carries no colr box");
  check(boxes(initSegment(unit("g8"), 64, 48)).av1C[2] & 0x10, "av1C: a 4:0:0 stream says mono");
}

/** A full-range stream carries colr nclx with the full-range flag and its primaries, transfer and matrix. */
{
  const key = unit("g8x20/000");
  const s = sequence(key);
  const { colr } = boxes(initSegment(key, 64, 48));
  check(s.range === 1 && colr && String.fromCharCode(...colr.subarray(0, 4)) === "nclx", "a full-range stream: colr nclx");
  const v = colr && new DataView(colr.buffer, colr.byteOffset);
  check(v && v.getUint16(4) === s.cp && v.getUint16(6) === s.tc && v.getUint16(8) === s.mc && colr[10] === 0x80, "colr: cp, tc, mc and the full-range bit");
}

/** A fragment is placed by tfdt at index × duration, flagged sync for a key frame, its mdat the sample. */
{
  const key = unit("yuv420");
  const d = frameTicks(32);
  check(d === 512, "32 frames a second: 512 ticks a frame");
  const f = fragment(key, 5, true, d);
  const b = boxes(f);
  const tfdt = new DataView(b.tfdt.buffer, b.tfdt.byteOffset);
  check(tfdt.getUint32(8) === 5 * d, "tfdt: frame 5 at 5 durations");
  const trun = new DataView(b.trun.buffer, b.trun.byteOffset);
  check(trun.getUint32(8) === f.length - b.mdat.length, "trun's data offset: the mdat's payload from the moof's start");
  check(trun.getUint32(12) === d && trun.getUint32(16) === b.mdat.length, "trun: duration and size");
  check(trun.getUint32(20) === 0x02000000, "a key frame: sync");
  check(new DataView(boxes(fragment(key, 6, false, d)).trun.buffer, boxes(fragment(key, 6, false, d)).trun.byteOffset).getUint32(20) === 0x01010000, "a frame after the key: not sync, depends on others");
  check(Buffer.compare(b.mdat, sample(key)) === 0, "mdat: the sample");
}

/** The sample drops temporal delimiters, wherever they are, and keeps every other OBU in order. */
{
  const key = unit("yuv420");
  const kept = sample(key);
  const withTd = Uint8Array.from([...temporalDelimiter, ...kept]);
  check(Buffer.compare(sample(withTd), kept) === 0, "a leading temporal delimiter dropped");
  check(!sample(withTd).some((_, i, a) => i === 0 && a[0] === 0x12), "the sample does not start with a temporal delimiter");
  check(sample(Uint8Array.of(0x12, 0)).length === 0, "a unit of a delimiter alone: an empty sample");
  let threw = "";
  try {
    sample(Uint8Array.of(0x10, 0));
  } catch (e) {
    threw = e.message;
  }
  check(threw.includes("size field"), "an OBU without its size field is refused");
}

/**
 * The progressive file: ftyp and moov before mdat, no mvex; stts, stss, stsc, stsz and one chunk at stco place each frame's
 * sample, bit for bit, at its offset; every g-th frame a sync sample; the movie, track and media last n frames.
 */
{
  const units = Array.from({ length: 20 }, (_, k) => unit(`g8x20/${String(k).padStart(3, "0")}`));
  const [g, d] = [8, frameTicks(25)];
  const file = progressive(units[0], 64, 48, units.map((u, k) => (k % 3 ? u : Uint8Array.from([...temporalDelimiter, ...u]))), g, d);
  const b = boxes(file);
  const top = [];
  for (let at = 0; at < file.length; at += new DataView(file.buffer, file.byteOffset).getUint32(at)) top.push(String.fromCharCode(...file.subarray(at + 4, at + 8)));
  check(top.join() === "ftyp,moov,mdat", `top-level boxes ftyp, moov, mdat in order: ${top}`);
  check(!b.mvex, "no mvex: not a fragmented file");
  const u32s = (body, from) => Array.from({ length: (body.length - from) / 4 }, (_, k) => new DataView(body.buffer, body.byteOffset).getUint32(from + 4 * k));
  check(u32s(b.stts, 4).join() === `1,20,${d}`, "stts: 20 samples, one duration each");
  check(u32s(b.stss, 4).join() === "3,1,9,17", "stss: frames 0, 8 and 16 sync, numbered from 1");
  check(u32s(b.stsc, 4).join() === "1,1,20,1", "stsc: one chunk of 20 samples");
  const sizes = u32s(b.stsz, 12);
  check(sizes.length === 20 && sizes.every((n, k) => n === sample(units[k]).length), "stsz: each sample's size, delimiters dropped");
  let at = u32s(b.stco, 4)[1];
  check(u32s(b.stco, 4)[0] === 1 && at === file.length - b.mdat.length, "stco: one chunk, at the mdat's payload");
  check(units.every((u, k) => {
    const same = Buffer.compare(file.subarray(at, at + sizes[k]), sample(u)) === 0;
    at += sizes[k];
    return same;
  }) && at === file.length, "each sample at its place in the mdat, bit for bit, and nothing after the last");
  const mdhd = new DataView(b.mdhd.buffer, b.mdhd.byteOffset);
  const [mvhd, tkhd] = [b.mvhd, b.tkhd].map((x) => new DataView(x.buffer, x.byteOffset));
  check(mvhd.getUint32(16) === 20 * d && tkhd.getUint32(20) === 20 * d && mdhd.getUint32(16) === 20 * d, "mvhd, tkhd and mdhd: 20 frames long");
  check(Buffer.compare(b.av1C, boxes(initSegment(units[0], 64, 48)).av1C) === 0, "av1C: the fragmented file's");
}

console.log(failed ? `fmp4: ${failed} claims fail` : "fmp4: every claim holds");
process.exit(failed ? 1 : 0);
