/** An HTJ2K codestream through OpenJPH-WASM, one decoder object reused: docs/decode/README.md §A build of our own */
import { frameBuffer } from "./frame-buffer.js";
import { instantiate } from "./wasm-glue.js";

let M = null;
let dec = null;
/** A level series' `{ frames, level }`: an entry below `frames` is a prefix, decoded at `level` by decodeLevel, which the prebuilt package lacks. client/README.md §Deliveries */
let levels = null;

/** Sign-extend narrow samples (JS shifts are 32-bit) and take the range in one pass — docs/decode/README.md §The range pass. */
export function finish(view, bits, signed) {
  const shift = signed && bits < 8 * view.BYTES_PER_ELEMENT ? 32 - bits : 0;
  let min = Infinity;
  let max = -Infinity;
  // Two loops, not one testing `shift` per sample: docs/decode/README.md §The range pass.
  if (shift) {
    for (let i = 0; i < view.length; i++) {
      const v = (view[i] << shift) >> shift;
      view[i] = v;
      if (v < min) min = v;
      if (v > max) max = v;
    }
  } else {
    for (let i = 0; i < view.length; i++) {
      const v = view[i];
      if (v < min) min = v;
      if (v > max) max = v;
    }
  }
  return { min, max };
}

/** Nothing reads an 8-bit colour frame's range — its window comes from the tags — so no pass takes it. */
export const unranged = (info) => info.componentCount === 3 && info.bitsPerSample === 8 && !info.isSigned;

export async function init(d) {
  // A threaded build starts its helpers from the glue, not from this worker. docs/decode/README.md §Threads
  M = await instantiate(d, `typeof Module !== "undefined" ? Module : OpenJPHModule`, { mainScriptUrlOrBlob: d.glue });
  dec = openDecoder();
  levels = d.levels ?? null;
}

/** `avoid` set: a second decode, in a decoder object of its own, there being one HTJ2K decoder. */
export function decodeFrame(bytes, unit, avoid) {
  const level = levels && unit?.index < levels.frames ? levels.level : 0;
  if (!avoid) return decodeWith(dec, bytes, level);
  const fresh = openDecoder();
  try {
    return decodeWith(fresh, bytes, level);
  } finally {
    fresh.close();
  }
}

/** The product's build answers on a C ABI (wasm/openjph/htj2k_decoder.cpp); npm's package, which the contract rig also runs, in embind objects. */
const openDecoder = () => (M.HTJ2KDecoder ? packaged(new M.HTJ2KDecoder()) : built(M._htj2k_new()));

function packaged(d) {
  return {
    decode(bytes, level) {
      // Already a Uint8Array over the transferred buffer; wrapping it again is a copy. docs/decode/README.md §The range pass
      d.getEncodedBuffer(bytes.length).set(bytes);
      d.readHeader();
      if (level) d.decodeLevel(level);
      else d.decode();
      return { info: d.getFrameInfo(), out: d.getDecodedBuffer(), rangeOf: d.getRange && (() => d.getRange()) };
    },
    close: () => d.delete?.(),
  };
}

function built(d) {
  return {
    decode(bytes, level) {
      // Not M.HEAPU8.set(bytes, M._htj2k_encoded(…)): that reads the view before the call can grow the heap.
      const at = M._htj2k_encoded(d, bytes.length);
      M.HEAPU8.set(bytes, at);
      if (M._htj2k_decode(d, level) !== 0) throw new Error("undecodable: OpenJPH refused the codestream");
      // Views taken after the decode: a heap that grew has a new buffer.
      const heap = M.HEAPU8.buffer;
      const [width, height, bitsPerSample, componentCount, isSigned, isUsingColorTransform] = new Uint32Array(heap, M._htj2k_info(d), 6);
      const info = { width, height, bitsPerSample, componentCount, isSigned: isSigned !== 0, isUsingColorTransform: isUsingColorTransform !== 0 };
      const out = new Uint8Array(heap, M._htj2k_decoded(d), M._htj2k_decoded_size(d));
      const [min, max] = new Int32Array(heap, M._htj2k_range(d), 2);
      return { info, out, rangeOf: () => ({ min, max }) };
    },
    close: () => M._htj2k_delete(d),
  };
}

function decodeWith(dec, bytes, level) {
  const { info, out, rangeOf } = dec.decode(bytes, level);
  const wide = info.bitsPerSample > 8;
  // The reused decoder leaves the previous frame's pixels here when a parse fails, so the header
  // is what says the frame is gone, not the length. docs/decode/README.md §A frame that did not decode
  const declared = info.width * info.height * info.componentCount * (wide ? 2 : 1);
  if (declared === 0 || out.length < declared) {
    throw new Error(`undecodable: ${out.length} bytes for a header declaring ${declared}`);
  }

  const pixels = frameBuffer(out.length);
  new Uint8Array(pixels).set(out);
  const view = wide
    ? (info.isSigned ? new Int16Array(pixels) : new Uint16Array(pixels))
    : (info.isSigned ? new Int8Array(pixels) : new Uint8Array(pixels));
  // A build that takes the range as it packs has sign-extended already. docs/decode/README.md §The range in the pack
  const range = unranged(info)
    ? { min: 0, max: 255 }
    : rangeOf ? rangeOf() : finish(view, info.bitsPerSample, info.isSigned);
  return { info, pixels, byteCount: out.length, range, route: level ? "htj2k-level" : "htj2k" };
}
