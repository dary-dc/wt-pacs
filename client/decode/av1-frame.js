/**
 * An AV1 payload's decoded picture as decoder.js's contract, whichever decoder made it. A picture is
 * `{ width, height, bits, planes: [{ heap, offset, stride }] }` in samples, one grey plane. The payload's offset is
 * undone here. docs/av1/payload-format.md
 */
import { frameBuffer } from "./frame-buffer.js";

const refuse = (why) => {
  throw new Error(`undecodable: av1 payload: ${why}`);
};

/** The picture checked against the payload's header and placed. */
export function begin(pic, payload) {
  const f = output(pic, payload);
  if (!f.offset && !f.signed && f.out.BYTES_PER_ELEMENT === pic.planes[0].heap.BYTES_PER_ELEMENT) copyRows(f, pic);
  else place(f, pic);
  return f;
}

/** The contract's return. */
export function end(f) {
  const { width, height } = f.pic;
  const info = { width, height, bitsPerSample: f.bits, componentCount: 1, isSigned: f.signed };
  return { info, pixels: f.pixels, byteCount: f.pixels.byteLength, range: f.range };
}

function output(pic, payload) {
  if (pic.bits !== payload.depth) refuse(`stream ${pic.bits}-bit, header says ${payload.depth}`);
  if (pic.planes.length !== 1) refuse("three planes: lossless AV1 colour, decoded in the lab only");
  const { signed, offset } = payload;
  const fitsInt8 = offset <= 128 && (1 << payload.bits) - 1 - offset <= 127;
  const bits = signed && payload.bits <= 8 && !fitsInt8 ? 9 : payload.bits;
  const wide = bits > 8;
  const pixels = frameBuffer(pic.width * pic.height * (wide ? 2 : 1));
  const out = wide ? (signed ? new Int16Array(pixels) : new Uint16Array(pixels)) : signed ? new Int8Array(pixels) : new Uint8Array(pixels);
  return { pic, out, pixels, bits, signed, offset, range: { min: Infinity, max: -Infinity } };
}

/** Each sample less the offset, and the range. */
function place(f, { width, height, planes: [{ heap, offset: base, stride }] }) {
  const { out, offset, range } = f;
  for (let y = 0, o = 0; y < height; y++) {
    for (let x = 0, s = base + y * stride; x < width; x++, s++, o++) {
      const v = heap[s] - offset;
      out[o] = v;
      if (v < range.min) range.min = v;
      if (v > range.max) range.max = v;
    }
  }
}

/** place() of an unsigned plane with no offset, as a native copy a row, then the range. */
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
