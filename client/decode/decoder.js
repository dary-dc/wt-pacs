/**
 * One decoder instance. Pixels are written once, into a buffer transferred straight to the consumer
 * over the port the downloader handed out. docs/ARCHITECTURE.md §The decoders
 */
import { shareFrames, transferOf } from "./frame-buffer.js";
import { hasher } from "./xxh3.js";

let codec = null;
let toConsumer = null;
let queue = Promise.resolve();
/** The series' XXH3-64 per frame, 16 hex digits, and the hasher; absent, every frame is unchecked. docs/FIXTURES.md §Frame digests */
let digests = null;
let xxh3 = null;
/** Epoch ms around the warm decode, carried on the first picture's stamps: lab lever `warm`, lab/exact-levers/README.md. */
let warmed = null;
/** clock.js's `now`, not imported: an import is one more fetch before this worker starts. */
const now = () => performance.timeOrigin + performance.now();

/** Both codec modules: `init(config)`, then `decodeFrame(bytes, unit, avoid, out)` → `{ info, pixels, byteCount, range, route, refusal }`, `avoid` a route not to take, `out()` the next frame may start. */
async function init(m) {
  shareFrames(m.pixels === "shared");
  // Only an AV1 series loads AV1 code; which decoder takes a payload is chosen per payload. docs/av1/payload-format.md
  codec = await import(m.decoder?.codec === "av1" ? "./av1.js" : "./htj2k.js");
  await codec.init({ ...m.decoder, groupLength: m.groupLength });
  digests = m.digests ?? null;
  if (digests) xxh3 = await hasher();
}

const hash = (pixels) => xxh3.init().update(new Uint8Array(pixels)).digest("hex");

/** A mismatch is decoded once more on another route, never asked again: docs/adr/exactness-in-production.md §2 */
async function checked(m, r) {
  const want = digests?.[m.index];
  if (!want) return { ...r, exact: "unchecked" };
  const got = hash(r.pixels);
  if (got === want) return { ...r, exact: true };
  const first = `${r.route} gave ${got}, not ${want}`;
  try {
    const again = await codec.decodeFrame(m.bytes, m, r.route);
    const second = hash(again.pixels);
    if (second === want) return { ...again, exact: true, mismatchOn: r.route };
    return { ...r, exact: false, reason: `${first}; ${again.route} gave ${second}` };
  } catch (err) {
    return { ...r, exact: false, reason: `${first}; no second decode: ${err?.message ?? err}` };
  }
}

onmessage = async (e) => {
  const m = e.data;
  if (m.kind === "init") {
    toConsumer = m.toConsumer;
    try {
      await init(m);
      postMessage({ kind: "ready" });
      if (m.warm) queue = queue.then(() => warm(m.warm));
    } catch (err) {
      postMessage({ kind: "init-failed", reason: String(err?.message ?? err) });
    }
    return;
  }
  // A decoder that answers later still takes its frames in order: the next once this one ends, or once its codec says.
  if (m.kind === "decode") queue = queue.then(() => new Promise((next) => decode(m, next).finally(next)));
};

/** One decode and check of a codestream no frame asked for, its picture dropped, so the first frame finds the code run once. */
async function warm(bytes) {
  const start = now();
  try {
    const r = await codec.decodeFrame(bytes, { index: -1 });
    if (xxh3) hash(r.pixels);
    warmed = { warmStart: start, warmEnd: now() };
  } catch (err) {
    warmed = { warmStart: start, warmEnd: now(), warmFailed: String(err?.message ?? err) };
  }
}

async function decode(m, next) {
  const stamps = { ...m.stamps, ...warmed, decodeStart: now() };
  warmed = null;
  try {
    const r = await checked(m, await codec.decodeFrame(m.bytes, m, undefined, next));
    stamps.decodeEnd = now();
    toConsumer.postMessage(picture(m, r, stamps), transferOf(r.pixels));
    // The wire buffer goes back to the transport's ring, where the next frame is read into it.
    postMessage({ kind: "done", index: m.index, gen: m.gen, exact: r.exact, byteCount: r.byteCount, buffer: m.bytes.buffer }, [m.bytes.buffer]);
  } catch (err) {
    const reason = String(err?.message ?? err);
    postMessage({ kind: "failed", index: m.index, gen: m.gen, reason, buffer: m.bytes.buffer }, [m.bytes.buffer]);
  }
}

function picture(m, { info, pixels, byteCount, range, route, refusal, exact, reason, mismatchOn }, stamps) {
  return {
    kind: "frame",
    index: m.index,
    gen: m.gen,
    pixels,
    width: info.width,
    height: info.height,
    bits: info.bitsPerSample,
    components: info.componentCount,
    signed: info.isSigned,
    min: range.min,
    max: range.max,
    byteCount,
    route,
    refusal,
    exact,
    reason,
    mismatchOn,
    wireBytes: m.bytes.length,
    stamps,
  };
}
