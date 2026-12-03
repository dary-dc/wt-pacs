/**
 * A level series beside an exact HTJ2K series: entry i < F is frame i's smallest prefix that decodes at `--level` to
 * what the whole codestream decodes to there, entry F + i the rest. Each frame checked: whole by its digest, the
 * prefix equal at the level, a byte short not. client/README.md §Deliveries
 *
 *   node scripts/level-series.mjs FRAMES METADATA OUT [--level 1] [--pack target/release/pack-series]
 *     FRAMES/NNN.htj2k and METADATA as the ingest writes them → OUT.sbnd and OUT.metadata.json (the page's)
 */
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const argv = process.argv.slice(2);
const [FRAMES, METADATA, OUT] = argv;
const arg = (k, d) => (argv.includes(k) ? argv[argv.indexOf(k) + 1] : d);
const level = Number(arg("--level", 1));
if (!OUT || !Number.isInteger(level) || level < 1) throw new Error("usage: level-series.mjs FRAMES METADATA OUT [--level L ≥ 1]");

const OJPH = fileURLToPath(new URL("../client/decode/wasm/built/openjph", import.meta.url));
globalThis.require = createRequire(import.meta.url);
globalThis.__dirname = OJPH;
globalThis.fetch = async (url) => new Response(readFileSync(url instanceof URL ? url : url));
const htj2k = await import("../client/decode/htj2k.js");
const { hasher } = await import("../client/decode/xxh3.js");
const meta = JSON.parse(readFileSync(METADATA, "utf8"));
const F = meta.frameCount;
await htj2k.init({ glue: `${OJPH}/openjph.js`, wasm: `${OJPH}/openjph.wasm`, dir: OJPH, levels: { frames: F, level } });
const xxh3 = await hasher();
const hash = (sab) => xxh3.init().update(new Uint8Array(sab)).digest("hex");
if ((meta.codec ?? "htj2k") !== "htj2k" || meta.digests?.algorithm !== "xxh3-64") throw new Error(`${METADATA}: an HTJ2K series with xxh3-64 frame digests`);

const same = (a, b) => a.length === b.length && a.every((x, k) => x === b[k]);
/** Entry 0 decodes at the level, entry F whole: the samples, or null where the decoder refuses the bytes. */
function decode(bytes, at) {
  try {
    return new Uint8Array(htj2k.decodeFrame(bytes, { index: at ? 0 : F }).pixels);
  } catch {
    return null;
  }
}

const dir = mkdtempSync(path.join(tmpdir(), "level-series-"));
const shares = [];
for (let i = 0; i < F; i++) {
  const n = (k) => String(k).padStart(3, "0");
  const cs = new Uint8Array(readFileSync(path.join(FRAMES, `${n(i)}.htj2k`)));
  if (hash(decode(cs, 0).buffer) !== meta.digests.frames[i]) throw new Error(`frame ${i}: the whole frame is not its digest`);
  const truth = decode(cs, level);
  const holds = (k) => same(decode(cs.subarray(0, k), level) ?? [], truth);
  let [lo, hi] = [1, cs.length];
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (holds(mid)) hi = mid;
    else lo = mid + 1;
  }
  if (holds(lo - 1)) throw new Error(`frame ${i}: a prefix one byte short still holds level ${level}`);
  writeFileSync(path.join(dir, `${n(i)}.htj2k`), cs.subarray(0, lo));
  writeFileSync(path.join(dir, `${n(F + i)}.htj2k`), cs.subarray(lo));
  shares.push(lo / cs.length);
}
const page = { ...meta, resolutionPreview: { level } };
writeFileSync(path.join(dir, "metadata.json"), JSON.stringify({ ...page, frameCount: 2 * F }));
execFileSync(arg("--pack", "target/release/pack-series"), ["--metadata", path.join(dir, "metadata.json"), "--frames", dir, "--output", `${OUT}.sbnd`], { stdio: "ignore" });
writeFileSync(`${OUT}.metadata.json`, JSON.stringify(page));
rmSync(dir, { recursive: true });
const pct = (x) => (100 * x).toFixed(1);
console.log(`${path.basename(OUT)}: level ${level}, ${F} prefixes ${pct(Math.min(...shares))}–${pct(Math.max(...shares))} % of a frame, ${pct(shares.reduce((a, b) => a + b) / F)} % on average`);
