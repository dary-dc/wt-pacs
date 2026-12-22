// node client/decode/htj2k.test.mjs — htj2k.js's range pass, without a decoder, and its call into the C ABI over a stand-in.
const htj2k = await import("./htj2k.js");
const { finish } = htj2k;

let failed = 0;
const check = (ok, what) => {
  if (!ok) {
    failed++;
    console.error(`FAIL ${what}`);
  }
};
const run = (view, bits, signed) => {
  const range = finish(view, bits, signed);
  return `${[...view]} ${range.min}..${range.max}`;
};

// Raw 12-bit two's-complement patterns in 16-bit containers come out sign-extended, range and all.
check(run(new Int16Array([4095, 1, 2048]), 12, true) === "-1,1,-2048 -2048..1", "12-bit signed raw patterns are extended");
// Samples a decoder already extended are left as they are.
check(run(new Int16Array([-1, 1, -2048]), 12, true) === "-1,1,-2048 -2048..1", "12-bit signed extended samples are unchanged");
// A sample as wide as its container is the view's own: 16-bit and 8-bit signed pass through.
check(run(new Int16Array([-32768, 32767]), 16, true) === "-32768,32767 -32768..32767", "16-bit signed passes through");
check(run(new Int8Array([-128, 127]), 8, true) === "-128,127 -128..127", "8-bit signed passes through");
// Unsigned samples are never touched, whatever their width.
check(run(new Uint16Array([4095, 1]), 12, false) === "4095,1 1..4095", "12-bit unsigned is unchanged");

/**
 * The codestream is written into the heap as it is once the decoder has sized its buffer: a heap that grows there has a
 * new buffer, and a view read before the call is detached. The stand-in grows at every call and decodes by copying.
 */
const GROWING = `var OpenJPHModule = () => {
  const M = { HEAPU8: new Uint8Array(64) };
  const words = (at, ...v) => new Uint32Array(M.HEAPU8.buffer, at, v.length).set(v);
  return Object.assign(M, {
    _htj2k_new: () => 1,
    _htj2k_encoded: () => { const old = M.HEAPU8; M.HEAPU8 = new Uint8Array(old.length + 64); old.buffer.transfer(); return 0; },
    _htj2k_decode: () => { words(8, 2, 1, 8, 1, 0, 0); words(32, 3, 9); M.HEAPU8.copyWithin(48, 0, 2); return 0; },
    _htj2k_info: () => 8, _htj2k_range: () => 32, _htj2k_decoded: () => 48, _htj2k_decoded_size: () => 2, _htj2k_delete() {},
  });
};`;
globalThis.fetch = async () => new Response(GROWING);
await htj2k.init({ glue: "g", wasm: "w", dir: "." });
let grown = null;
try {
  grown = htj2k.decodeFrame(Uint8Array.of(3, 9), { index: 0 });
} catch (err) {
  check(false, `a heap grown by the decoder's buffer takes the codestream: ${err.message}`);
}
check(grown && `${new Uint8Array(grown.pixels)} ${grown.range.min}..${grown.range.max}` === "3,9 3..9", "the C ABI's frame is the codestream's bytes, its range the decoder's");

console.log(failed ? `${failed} failed` : "decoder range pass, C ABI: ok");
process.exit(failed ? 1 : 0);
