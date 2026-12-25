/**
 * Each copy a frame takes past the socket, timed against a plain copy of the same bytes, every arm on each frame in a
 * seeded order; the decode, the hash and the upload are the product's own code. docs/app/evidence/copies-socket-to-screen.md
 */
import { built } from "/client/decode/wasm-glue.js";
import { instantiate } from "/client/decode/wasm-glue.js";
import { frameBuffer } from "/client/decode/frame-buffer.js";
import { hasher } from "/client/decode/xxh3.js";

const CODED = ["copy-coded", "slice-coded", "D"];
const DECODED = ["copy-out", "copy-kept", "hash", "hash-copies", "clone", "upload", "upload-wasm", "finish-only"];

/** mulberry32: the same seed gives the same order on every runner. */
function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffled(list, next) {
  const out = list.slice();
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(next() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/** The codestreams of an SBND bundle: docs/FIXTURES.md §SBND series bundle. */
function frames(bundle) {
  const v = new DataView(bundle);
  const count = v.getUint32(12, true);
  return Array.from({ length: count }, (_, i) => {
    const at = 16 + 12 * i;
    return new Uint8Array(bundle, Number(v.getBigUint64(at, true)), v.getUint32(at + 8, true)).slice();
  });
}

function gl2(width, height) {
  const gl = new OffscreenCanvas(1, 1).getContext("webgl2");
  if (!gl) throw new Error("no WebGL2 in this worker");
  const tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.R16UI, width, height);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 2);
  const fb = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
  const upload = (view) => {
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, width, height, gl.RED_INTEGER, gl.UNSIGNED_SHORT, view);
    gl.finish();
  };
  /** The texture's red channel read back: R16UI reads as RGBA_INTEGER, UNSIGNED_INT. */
  const readBack = () => {
    const rgba = new Uint32Array(width * height * 4);
    gl.readPixels(0, 0, width, height, gl.RGBA_INTEGER, gl.UNSIGNED_INT, rgba);
    const red = new Uint16Array(width * height);
    for (let i = 0; i < red.length; i++) red[i] = rgba[4 * i];
    return red;
  };
  return { upload, readBack, finish: () => gl.finish(), renderer: gl.getParameter(gl.RENDERER) };
}

const same16 = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);

/** What the engine refuses: a BYOB read into WebAssembly memory, and taking that memory by transfer. */
async function probes(buffer) {
  const out = {};
  const stream = new ReadableStream({ type: "bytes", pull(c) { c.byobRequest?.view && c.byobRequest.respond(0); } });
  try {
    await stream.getReader({ mode: "byob" }).read(new Uint8Array(buffer, 0, 16));
    out.byobIntoWasm = "accepted";
  } catch (e) {
    out.byobIntoWasm = `${e.name}: ${e.message}`;
  }
  try {
    structuredClone(buffer, { transfer: [buffer] });
    out.transferWasm = "accepted";
  } catch (e) {
    out.transferWasm = `${e.name}: ${e.message}`;
  }
  return out;
}

export async function run({ bundle, digests, rounds, seed, mutant, emit }) {
  const coded = frames(bundle);
  const xxh3 = await hasher();
  const hashOf = (buf) => xxh3.init().update(new Uint8Array(buf)).digest("hex");
  const maxCoded = Math.max(...coded.map((c) => c.length));
  const codedDst = new Uint8Array(maxCoded);
  const next = rng(seed);

  // The product's build, glue and calls as client/decode/htj2k.js makes them; its decoder object is private there.
  const M = await instantiate(await built("openjph"), `typeof Module !== "undefined" ? Module : OpenJPHModule`);
  const dec = new M.HTJ2KDecoder();
  const scratch = new Uint8Array(16384);
  let gl = null;
  let kept = null;
  let memory = null;

  for (let round = 0; round < rounds; round++) {
    const order = shuffled(coded.map((_, i) => i), next);
    for (const index of order) {
      const bytes = coded[index];
      const t = {};
      for (const arm of shuffled(CODED, next)) {
        const t0 = performance.now();
        if (arm === "copy-coded") codedDst.set(bytes);
        else if (arm === "slice-coded") bytes.slice();
        else dec.getEncodedBuffer(bytes.length).set(bytes);
        t[arm] = performance.now() - t0;
      }
      const t0 = performance.now();
      dec.getEncodedBuffer(bytes.length).set(bytes);
      dec.readHeader();
      dec.decode();
      t.decode = performance.now() - t0;
      const info = dec.getFrameInfo();
      const out = dec.getDecodedBuffer();
      memory = out.buffer;
      if (info.bitsPerSample <= 8 || info.componentCount !== 1) throw new Error("refused: this bench uploads one 16-bit plane");
      gl ??= gl2(info.width, info.height);
      kept ??= new Uint8Array(out.length);
      const wasmView = mutant === "upload-offset"
        ? new Uint16Array(out.buffer, out.byteOffset + 2, info.width * info.height)
        : new Uint16Array(out.buffer, out.byteOffset, info.width * info.height);
      let frame = null;
      for (const arm of shuffled(DECODED, next)) {
        const s = performance.now();
        if (arm === "copy-out") {
          frame = frameBuffer(out.length);
          new Uint8Array(frame).set(mutant === "copy-short" ? out.subarray(0, out.length - 2) : out);
        } else if (arm === "copy-kept") kept.set(out);
        else if (arm === "hash") hashOf(kept);
        else if (arm === "hash-copies") {
          for (let o = 0; o < out.length; o += 16384) scratch.set(out.subarray(o, o + 16384));
        } else if (arm === "clone") structuredClone(kept.buffer);
        else if (arm === "upload") gl.upload(new Uint16Array(kept.buffer, 0, info.width * info.height));
        else if (arm === "upload-wasm") gl.upload(wasmView);
        else gl.finish();
        t[arm] = performance.now() - s;
      }
      // Exactness, outside the timing: the product's copy against the series' digest, and both uploads read back.
      const want = digests?.[index];
      const got = hashOf(frame);
      const copyExact = same16(new Uint16Array(frame), new Uint16Array(kept.buffer));
      const row = { kind: "frame", round, index, codedBytes: bytes.length, decodedBytes: out.length, ms: t, copyExact, exact: want ? got === want : "unchecked" };
      if (round === 0) {
        gl.upload(new Uint16Array(frame));
        const fromFrame = gl.readBack();
        gl.upload(new Uint16Array(info.width * info.height));
        gl.upload(wasmView);
        const fromWasm = gl.readBack();
        row.uploadExact = same16(fromFrame, new Uint16Array(frame)) && same16(fromWasm, new Uint16Array(frame));
      }
      emit(row);
    }
  }
  emit({ kind: "end", renderer: gl?.renderer, simd: M.getSIMDLevel?.(), crossOriginIsolated, ...(await probes(memory)) });
}
