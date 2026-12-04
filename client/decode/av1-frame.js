/**
 * An AV1 payload's decoded pictures as decoder.js's contract, whichever decoder made them. A picture is
 * `{ width, height, bits, planes: [{ heap, offset, stride }] }` in samples: one plane for grey, the
 * coded planes for colour. The payload's split, colour transform and offset are undone here.
 * docs/av1/payload-format.md
 */
import { frameBuffer } from "./frame-buffer.js";

let nativePack = false;
export const packNatively = (on) => void (nativePack = on);

const refuse = (why) => {
  throw new Error(`undecodable: av1 payload: ${why}`);
};

/** Whether every sample of `planes` is `mid`: a grey stream's chroma when it is coded 4:2:0. */
export function neutral(planes, width, height, mid) {
  for (const { heap, offset, stride } of planes) {
    for (let y = 0; y < height; y++) {
      for (let s = offset + y * stride, x = 0; x < width; x++, s++) if (heap[s] !== mid) return false;
    }
  }
  return true;
}

/** The top picture checked against the payload's header and placed. */
export function begin(pic, payload) {
  const f = output(pic, payload);
  if (payload.rct) unrct(f, pic);
  else if (nativePack && !payload.split && f.components === 1 && !f.offset && !f.signed && f.out.BYTES_PER_ELEMENT === pic.planes[0].heap.BYTES_PER_ELEMENT) copyRows(f, pic);
  else place(f, pic, payload.split, !payload.split);
  return f;
}

/** The contract's return, the low picture OR-ed in first when the frame is split. */
export function end(f, low) {
  if (low) place(f, lowChecked(f, low), 0, true);
  return result(f);
}

/** begin() and end() of a split frame as one pass: each sample read from both pictures, merged, ranged, written once. */
export function merge(pic, low, payload) {
  const f = output(pic, payload);
  const [t] = pic.planes;
  const [b] = lowChecked(f, low).planes;
  const { out, mask, offset, range } = f;
  const k = payload.split;
  for (let y = 0, o = 0; y < pic.height; y++) {
    for (let x = 0, s = t.offset + y * t.stride, q = b.offset + y * b.stride; x < pic.width; x++, s++, q++, o++) {
      // The mask is the two passes' wrap of the shifted top in `out`.
      const v = (((t.heap[s] << k) & mask) | b.heap[q]) - offset;
      out[o] = v;
      if (v < range.min) range.min = v;
      if (v > range.max) range.max = v;
    }
  }
  return result(f);
}

function output(pic, payload) {
  const components = pic.planes.length;
  if (pic.bits !== payload.depth) refuse(`top stream ${pic.bits}-bit, header says ${payload.depth}`);
  if (payload.rct && components !== 3) refuse(`top stream of ${components} planes under rct, not three`);
  const plainRgb = payload.bits === 8 && payload.depth === 8 && !payload.split && !payload.signed;
  if (!payload.rct && components === 3 && !plainRgb) refuse("three planes without rct");
  const { signed, offset } = payload;
  const fitsInt8 = offset <= 128 && (1 << payload.bits) - 1 - offset <= 127;
  const bits = signed && payload.bits <= 8 && !fitsInt8 ? 9 : payload.bits;
  const wide = bits > 8;
  const pixels = frameBuffer(pic.width * pic.height * components * (wide ? 2 : 1));
  const out = wide ? (signed ? new Int16Array(pixels) : new Uint16Array(pixels)) : signed ? new Int8Array(pixels) : new Uint8Array(pixels);
  const mask = wide ? 0xffff : 0xff;
  return { pic, out, pixels, components, bits, signed, mask, offset, range: { min: Infinity, max: -Infinity } };
}

function lowChecked(f, low) {
  if (low.bits !== 8) refuse(`low stream ${low.bits}-bit, not 8`);
  if (low.planes.length !== 1 || low.width !== f.pic.width || low.height !== f.pic.height) {
    refuse(`a low picture of ${low.width}x${low.height}x${low.planes.length} under ${f.pic.width}x${f.pic.height}`);
  }
  return low;
}

function result(f) {
  const { width, height } = f.pic;
  const info = { width, height, bitsPerSample: f.bits, componentCount: f.components, isSigned: f.signed };
  // As decoder.js's unranged(): an 8-bit colour frame's window is its sample type's.
  const range = f.components === 3 && f.bits === 8 && !f.signed ? { min: 0, max: 255 } : f.range;
  return { info, pixels: f.pixels, byteCount: f.pixels.byteLength, range };
}

/** R, G, B out of planes G, B, R, shifted and OR-ed in; the last placement undoes the offset and takes the range. */
function place(f, pic, shift, last) {
  const { out, components, mask, offset, range } = f;
  const { width, height } = pic;
  for (let c = 0; c < components; c++) {
    const { heap, offset: base, stride } = pic.planes[components === 1 ? 0 : (c + 2) % 3];
    for (let y = 0; y < height; y++) {
      let s = base + y * stride;
      let o = y * width * components + c;
      if (!last) {
        for (let x = 0; x < width; x++, s++, o += components) out[o] = heap[s] << shift;
        continue;
      }
      for (let x = 0; x < width; x++, s++, o += components) {
        // A signed output holds the unsigned coded value wrapped until here; the mask unwraps it.
        const v = ((out[o] & mask) | heap[s]) - offset;
        out[o] = v;
        if (v < range.min) range.min = v;
        if (v > range.max) range.max = v;
      }
    }
  }
}

/** place() of an unsplit unsigned plane with no offset, as a native copy a row, then the range. */
function copyRows(f, { width, height, planes: [{ heap, offset, stride }] }) {
  const { out, range } = f;
  for (let y = 0; y < height; y++) out.set(heap.subarray(offset + y * stride, offset + y * stride + width), y * width);
  let min = Infinity;
  let max = -Infinity;
  for (let i = 0; i < out.length; i++) {
    const v = out[i];
    if (v < min) min = v;
    if (v > max) max = v;
  }
  range.min = Math.min(range.min, min);
  range.max = Math.max(range.max, max);
}

/** JPEG 2000's reversible colour transform undone: planes Y, B − G + 256, R − G + 256 to R, G, B. docs/av1/payload-format.md §Representation at ingest */
function unrct(f, pic) {
  const { out } = f;
  const { width, height, planes: [y, cb, cr] } = pic;
  for (let r = 0, o = 0; r < height; r++) {
    for (let x = 0, sy = y.offset + r * y.stride, sb = cb.offset + r * cb.stride, sr = cr.offset + r * cr.stride; x < width; x++, o += 3) {
      const b = cb.heap[sb + x] - 256;
      const red = cr.heap[sr + x] - 256;
      const g = y.heap[sy + x] - ((b + red) >> 2);
      out[o] = red + g;
      out[o + 1] = g;
      out[o + 2] = b + g;
    }
  }
}
