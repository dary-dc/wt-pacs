// Byte i of pattern k is (31·i + 7 + k) mod 256, on both sides: Doors.swift's `pattern` is the same formula.
export const MIB = 1 << 20;

const byteOf = (i, k) => (31 * i + 7 + k) & 255;

export function pattern(bytes, k) {
  const out = new Uint8Array(bytes);
  for (let i = 0; i < bytes; i++) out[i] = byteOf(i, k);
  return out;
}

/** "A" or "B" when `got` is exactly that pattern from byte `offset` on and `length` long, else what it is. */
export function which(got, length, offset = 0) {
  if (got.length !== length) return `length ${got.length}`;
  let isA = true, isB = true;
  for (let i = 0; i < length && (isA || isB); i++) {
    isA &&= got[i] === byteOf(i + offset, 0);
    isB &&= got[i] === byteOf(i + offset, 1);
  }
  if (isA) return "A";
  if (isB) return "B";
  for (let i = 0; i < length; i++) if (got[i] !== byteOf(i + offset, 0) && got[i] !== byteOf(i + offset, 1)) return `neither at ${i}`;
  return "mixed";
}

export function loop16(s, swap = false) {
  const out = new Uint16Array(s.length);
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    out[i] = swap ? ((c & 255) << 8) | (c >> 8) : c;
  }
  return new Uint8Array(out.buffer);
}
