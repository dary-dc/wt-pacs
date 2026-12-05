// node client/decode/level.test.mjs — a frame at a resolution level through the product's OpenJPH build, against a witness
// that shares no code with it: the reversible 5/3 analysis (T.800 Annex F) of the whole frame, its LL band clamped.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const OJPH = fileURLToPath(new URL("./wasm/built/openjph", import.meta.url));
globalThis.require = createRequire(import.meta.url);
globalThis.__dirname = OJPH;
globalThis.fetch = async (url) => new Response(readFileSync(url));
const htj2k = await import("./htj2k.js");
const FRAMES = 2;
await htj2k.init({ glue: `${OJPH}/openjph.js`, wasm: `${OJPH}/openjph.wasm`, dir: OJPH, levels: { frames: FRAMES, level: 1 } });
const cs = new Uint8Array(readFileSync(new URL("../contract/frames/grey-16.j2c", import.meta.url)));

let failed = 0;
const check = (ok, what) => {
  if (!ok) failed++;
  console[ok ? "log" : "error"](`${ok ? "ok" : "FAIL"} ${what}`);
};
const same = (a, b) => a.length === b.length && a.every((x, k) => x === b[k]);

/** One 5/3 analysis step along a line: its low band, sample 0 even (the image origin is 0). lab/av1/decode/resolution-level/ll.py */
function analyse(x) {
  const n = x.length;
  if (n === 1) return x.slice();
  const at = (k) => x[k < n ? k : 2 * n - 2 - k];
  const d = Array.from({ length: n >> 1 }, (_, k) => x[2 * k + 1] - ((at(2 * k) + at(2 * k + 2)) >> 1));
  const hi = (k) => d[Math.max(0, Math.min(d.length - 1, k))];
  return Array.from({ length: (n + 1) >> 1 }, (_, k) => x[2 * k] + ((hi(k - 1) + hi(k) + 2) >> 2));
}

/** The LL band `level` times over, clamped to the stored range: what a level picture must equal. */
function lowBand(samples, width, height, level, top) {
  let rows = Array.from({ length: height }, (_, y) => Array.from(samples.subarray(y * width, (y + 1) * width)));
  for (let l = 0; l < level; l++) {
    const cols = rows[0].map((_, x) => analyse(rows.map((r) => r[x])));
    rows = cols[0].map((_, y) => analyse(cols.map((c) => c[y])));
  }
  return Uint16Array.from(rows.flat(), (v) => Math.max(0, Math.min(top, v)));
}

const whole = htj2k.decodeFrame(cs, { index: FRAMES });
const { width, height, bitsPerSample } = whole.info;
const truth = lowBand(new Uint16Array(whole.pixels), width, height, 1, 2 ** bitsPerSample - 1);

/** An entry below `levels.frames` decodes at the level: half each side, rounded up, every sample the witness's. */
const level = htj2k.decodeFrame(cs, { index: 0 });
check(level.info.width === Math.ceil(width / 2) && level.info.height === Math.ceil(height / 2) && level.route === "htj2k-level", `level 1 of ${width}×${height} is ${level.info.width}×${level.info.height}, route ${level.route}`);
check(same(new Uint16Array(level.pixels), truth), "level 1's samples equal the 5/3 LL band of the whole frame");

/** The smallest prefix that decodes at the level decodes to the same picture; a byte short of it does not. */
const at = (n) => {
  try {
    return same(new Uint16Array(htj2k.decodeFrame(cs.subarray(0, n), { index: 1 }).pixels), truth);
  } catch {
    return false;
  }
};
let lo = 1;
for (let hi = cs.length; lo < hi; ) {
  const mid = (lo + hi) >> 1;
  if (at(mid)) hi = mid;
  else lo = mid + 1;
}
check(lo < cs.length / 2 && at(lo) && !at(lo - 1), `a prefix of ${lo} of ${cs.length} bytes holds level 1, ${lo - 1} does not`);

/** The decoder object is reused: a whole frame after a level picture is the whole frame again, bit for bit. */
const again = htj2k.decodeFrame(cs, { index: FRAMES + 1 });
check(again.info.width === width && same(new Uint8Array(again.pixels), new Uint8Array(whole.pixels)) && again.route === "htj2k", "a whole frame after a level picture is whole");

console.log(failed ? `${failed} failed` : "resolution level: ok");
process.exit(failed ? 1 : 0);
