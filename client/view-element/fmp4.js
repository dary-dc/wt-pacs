/**
 * Fragmented MP4 for one AV1 track, for the video element's `SourceBuffer`: an init segment from the series' sequence header,
 * one moof + mdat a frame. docs/design/us-element-play.md §2.2
 */
import { sequence } from "../decode/av1-payload.js";

const OBU_SEQUENCE_HEADER = 1;
const OBU_TEMPORAL_DELIMITER = 2;
/** Units of `tfdt` and `trun` durations: ticks a second. */
export const TIMESCALE = 16384;

const u32 = (n) => [(n >>> 24) & 255, (n >>> 16) & 255, (n >>> 8) & 255, n & 255];
const u16 = (n) => [(n >>> 8) & 255, n & 255];
const ascii = (s) => [...s].map((c) => c.charCodeAt(0));
const zeros = (n) => new Array(n).fill(0);

function box(type, ...parts) {
  const body = parts.flatMap((p) => (p instanceof Uint8Array ? [...p] : p));
  return [...u32(8 + body.length), ...ascii(type), ...body];
}
const full = (type, version, flags, ...parts) => box(type, [version, (flags >> 16) & 255, (flags >> 8) & 255, flags & 255], ...parts);

/** Each OBU of a temporal unit, `{ type, start, end }`; every OBU must carry its size field. */
function obus(unit) {
  const out = [];
  for (let at = 0; at < unit.length; ) {
    const header = unit[at];
    if (!(header & 2)) throw new Error("undecodable: fmp4: an OBU without its size field");
    let p = at + 1 + ((header >> 2) & 1);
    let size = 0;
    for (let shift = 0; ; shift += 7) {
      const b = unit[p++];
      size += (b & 127) * 2 ** shift;
      if (!(b & 128)) break;
    }
    out.push({ type: (header >> 3) & 15, start: at, end: p + size });
    at = p + size;
  }
  return out;
}

/** The sample: the temporal unit without its temporal delimiters (AV1-ISOBMFF §2.4). */
export function sample(unit) {
  const kept = obus(unit).filter((o) => o.type !== OBU_TEMPORAL_DELIMITER);
  if (kept.length && kept.every((o, i) => i === 0 || o.start === kept[i - 1].end) && kept.at(-1).end === unit.length) return unit.subarray(kept[0].start);
  return Uint8Array.from(kept.flatMap((o) => [...unit.subarray(o.start, o.end)]));
}

/** `av1C` and, for a full-range stream, `colr`: without it Chromium converts full range as limited (us-element.md §2). */
function described(header) {
  const s = sequence(header);
  if (!s) throw new Error("undecodable: fmp4: no sequence header");
  const obu = obus(header).find((o) => o.type === OBU_SEQUENCE_HEADER);
  const av1C = box("av1C", [0x81, (s.profile << 5) | s.level,
    (s.tier << 7) | ((s.bits > 8) << 6) | ((s.bits === 12) << 5) | (s.mono << 4) | (s.ss[0] << 3) | (s.ss[1] << 2) | s.csp, 0], header.subarray(obu.start, obu.end));
  const colr = s.range ? box("colr", ascii("nclx"), u16(s.cp), u16(s.tc), u16(s.mc), [0x80]) : [];
  return [...av1C, ...colr];
}

/** The sample tables of a fragmented file: every sample is in its fragments. */
const NO_SAMPLES = [full("stts", 0, 0, u32(0)), full("stsc", 0, 0, u32(0)), full("stsz", 0, 0, u32(0), u32(0)), full("stco", 0, 0, u32(0))];

/**
 * ftyp + moov for a `width` × `height` track; `header` is the series' sequence header OBU (or a key frame's unit). `duration` in
 * ticks and `tables` (the stbl's boxes after stsd) describe a progressive file's samples; left out, the file is fragmented.
 */
export function initSegment(header, width, height, { duration = 0, tables } = {}) {
  const matrix = [...u32(0x10000), ...u32(0), ...u32(0), ...u32(0), ...u32(0x10000), ...u32(0), ...u32(0), ...u32(0), ...u32(0x40000000)];
  const entry = box("av01", zeros(6), u16(1), zeros(16), u16(width), u16(height), u32(0x480000), u32(0x480000), u32(0), u16(1),
    zeros(32), u16(24), u16(0xffff), described(header));
  const stbl = box("stbl", full("stsd", 0, 0, u32(1), entry), ...(tables ?? NO_SAMPLES));
  const minf = box("minf", full("vmhd", 0, 1, zeros(8)), box("dinf", full("dref", 0, 0, u32(1), full("url ", 0, 1))), stbl);
  const mdia = box("mdia", full("mdhd", 0, 0, u32(0), u32(0), u32(TIMESCALE), u32(duration), u16(0x55c4), u16(0)),
    full("hdlr", 0, 0, u32(0), ascii("vide"), zeros(12), ascii("video"), [0]), minf);
  const trak = box("trak", full("tkhd", 0, 3, u32(0), u32(0), u32(1), u32(0), u32(duration), zeros(8), u16(0), u16(0), u16(0), u16(0),
    matrix, u32(width << 16), u32(height << 16)), mdia);
  const mvhd = full("mvhd", 0, 0, u32(0), u32(0), u32(TIMESCALE), u32(duration), u32(0x10000), u16(0x100), zeros(10), matrix, zeros(24), u32(2));
  const mvex = tables ? [] : box("mvex", full("trex", 0, 0, u32(1), u32(1), u32(0), u32(0), u32(0)));
  return Uint8Array.from([...box("ftyp", ascii("iso6"), u32(0), ascii("iso6"), ascii("av01"), ascii("mp41")), ...box("moov", mvhd, trak, mvex)]);
}

/**
 * One progressive MP4 of the coded frames `units`, its moov first so the player holds every sample's place before any media:
 * one chunk, every `g`-th frame a key frame, each `duration` ticks. docs/design/us-element-play.md §8
 */
export function progressive(header, width, height, units, g, duration) {
  const samples = units.map(sample);
  const n = samples.length;
  const keys = samples.map((_, k) => k).filter((k) => k % g === 0);
  const tables = (offset) => [full("stts", 0, 0, u32(1), u32(n), u32(duration)), full("stss", 0, 0, u32(keys.length), ...keys.map((k) => u32(k + 1))),
    full("stsc", 0, 0, u32(1), u32(1), u32(n), u32(1)), full("stsz", 0, 0, u32(0), u32(n), ...samples.map((s) => u32(s.length))),
    full("stco", 0, 0, u32(1), u32(offset))];
  const media = samples.reduce((sum, s) => sum + s.length, 0);
  const head = (offset) => initSegment(header, width, height, { duration: n * duration, tables: tables(offset) });
  const at = head(0).length + 8;
  if (at + media > 2 ** 32 - 1) throw new Error("fmp4: a progressive file past 4 GiB needs co64");
  const out = new Uint8Array(at + media);
  out.set(head(at));
  out.set([...u32(8 + media), ...ascii("mdat")], at - 8);
  samples.reduce((p, s) => (out.set(s, p), p + s.length), at);
  return out;
}

const SYNC = 0x02000000;
const NON_SYNC = 0x01010000;

/** moof + mdat of frame `index`, `duration` ticks long, its sample from `unit`; `tfdt` places it whatever the append order. */
export function fragment(unit, index, key, duration) {
  const data = sample(unit);
  const moofOf = (offset) => box("moof", full("mfhd", 0, 0, u32(index + 1)),
    box("traf", full("tfhd", 0, 0x020000, u32(1)), full("tfdt", 1, 0, u32(0), u32(index * duration)),
      full("trun", 0, 0x000701, u32(1), u32(offset), u32(duration), u32(data.length), u32(key ? SYNC : NON_SYNC))));
  const size = moofOf(0).length;
  const out = new Uint8Array(size + 8 + data.length);
  out.set(moofOf(size + 8));
  out.set([...u32(8 + data.length), ...ascii("mdat")], size);
  out.set(data, size + 8);
  return out;
}

/** Ticks a frame for a clip of `fps` frames a second, so `playbackRate` stays 1. */
export const frameTicks = (fps) => Math.round(TIMESCALE / fps);
