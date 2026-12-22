// node client/decode/openjph.test.mjs — the product's OpenJPH build through htj2k.js's C ABI: what the browser rig checks, without a browser.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const OJPH = process.env.OPENJPH_DIR ?? fileURLToPath(new URL("./wasm/built/openjph", import.meta.url));
globalThis.require = createRequire(import.meta.url);
globalThis.__dirname = OJPH;
globalThis.fetch = async (url) => new Response(readFileSync(url));
const htj2k = await import("./htj2k.js");
await htj2k.init({ glue: `${OJPH}/openjph.js`, wasm: `${OJPH}/openjph.wasm`, dir: OJPH });
const cs = new Uint8Array(readFileSync(new URL("../contract/frames/grey-16.j2c", import.meta.url)));

let failed = 0;
const check = (ok, what) => {
  if (!ok) failed++;
  console[ok ? "log" : "error"](`${ok ? "ok" : "FAIL"} ${what}`);
};
const refused = (bytes) => {
  try {
    htj2k.decodeFrame(bytes, { index: 0 });
    return false;
  } catch (e) {
    return /undecodable/.test(e.message);
  }
};

/** The range the build takes as it packs is the range of the samples it hands over, min below max. */
const frame = htj2k.decodeFrame(cs, { index: 0 });
const truth = htj2k.finish(new Uint16Array(frame.pixels.slice(0)), frame.info.bitsPerSample, frame.info.isSigned);
check(frame.range.min === truth.min && frame.range.max === truth.max, `grey-16's range ${frame.range.min}..${frame.range.max} is its samples' ${truth.min}..${truth.max}`);

/** A codestream OpenJPH refuses is refused on the reused decoder, not answered with the previous frame. */
check(refused(new Uint8Array(0)), "an empty codestream after a decoded frame is undecodable");
check(refused(cs.subarray(0, cs.length >> 4)), "a sixteenth of a codestream after a decoded frame is undecodable");

console.log(failed ? `${failed} failed` : "openjph build: ok");
process.exit(failed ? 1 : 0);
