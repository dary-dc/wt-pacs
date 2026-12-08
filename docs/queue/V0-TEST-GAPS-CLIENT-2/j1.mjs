const root = process.argv[2];
const ref = await import(`${root}/client/decode/av1-frame.js`);
const mut = await import(`${root}/client/decode/av1-frame-mut.js`);
let cells = 0, diff = 0, copied = 0;
for (const bits of [1, 2, 4, 6, 7, 8, 9, 10, 11, 12]) for (const depth of [8, 10, 12]) {
  if (depth < bits && depth !== bits) continue;
  const payload = { bits, depth: bits <= 8 ? 8 : bits <= 10 ? 10 : 12, split: 0, signed: true, rct: false, offset: 0 };
  // every value a signed source with offset 0 can hold: 0 .. 2^bits-1, and the decoder's whole range of the depth too
  for (const top of [(1 << bits) - 1, (1 << payload.depth) - 1]) {
    const n = top + 1, Heap = payload.depth > 8 ? Uint16Array : Uint8Array;
    const heap = Heap.from({ length: n }, (_, i) => i);
    const pic = { width: n, height: 1, bits: payload.depth, planes: [{ heap, offset: 0, stride: n }] };
    const a = ref.end(ref.begin(pic, payload), null), b = mut.end(mut.begin(pic, payload), null);
    const px = Buffer.from(a.pixels).equals(Buffer.from(b.pixels)); if (!px) console.log("PIXELS DIFFER"); const same = Buffer.from(a.pixels).equals(Buffer.from(b.pixels)) && a.range.min === b.range.min && a.range.max === b.range.max && JSON.stringify(a.info) === JSON.stringify(b.info);
    cells++; diff += !same;
    console.log(`bits ${bits} depth ${payload.depth} values 0..${top}: ${same ? "same" : "DIFFERENT"} out ${a.info.bitsPerSample}-bit range ${a.range.min}..${a.range.max} / ${b.range.min}..${b.range.max}`);
  }
}
console.log(`${cells} cells, ${diff} different`);
