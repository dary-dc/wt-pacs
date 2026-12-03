/**
 * One decoder instance. Pixels are written once, into a buffer transferred straight to the consumer
 * over the port the downloader handed out. docs/ARCHITECTURE.md §The decoders
 */
import { claim, shareFrames, transferOf } from "./frame-buffer.js";
import { hasher } from "./xxh3.js";

let codec = null;
let toConsumer = null;
let queue = Promise.resolve();
/** The series' XXH3-64 per frame, 16 hex digits, and the hasher; absent, every frame is unchecked. docs/FIXTURES.md §Frame digests */
let digests = null;
let xxh3 = null;
/** Under `pixels: "slots"`, the view worker's slots (frame-buffer.js), and the decodes waiting for its `freed`. */
let slots = null;
let dry = [];
/** clock.js's `now`, not imported: an import is one more fetch before this worker starts. */
const now = () => performance.timeOrigin + performance.now();

/** Both codec modules: `init(config)`, then `decodeFrame(bytes, unit, avoid, out)` → `{ info, sab, byteOffset, byteCount, range, route, refusal }`, into `unit.slot` where it fits, `avoid` a route not to take, `out()` the next frame may start. */
async function init(m) {
  shareFrames(m.pixels === "shared");
  slots = m.slots ?? null;
  if (slots) toConsumer.onmessage = ({ data }) => data.kind === "freed" && dry.splice(0).forEach((wake) => wake());
  // Only an AV1 series loads AV1 code; which decoder takes a payload is chosen per payload. docs/av1/payload-format.md
  codec = await import(m.decoder?.codec === "av1" ? "./av1.js" : "./htj2k.js");
  await codec.init({ ...m.decoder, groupLength: m.groupLength });
  digests = m.digests ?? null;
  if (digests) xxh3 = await hasher();
}

const hash = ({ sab, byteOffset = 0, byteCount }) => xxh3.init().update(new Uint8Array(sab, byteOffset, byteCount)).digest("hex");

/** A mismatch is decoded once more on another route, never asked again: docs/adr/exactness-in-production.md §2 */
async function checked(m, r) {
  const want = digests?.[m.index];
  if (!want) return { ...r, exact: "unchecked" };
  const got = hash(r);
  if (got === want) return { ...r, exact: true };
  const first = `${r.route} gave ${got}, not ${want}`;
  try {
    const again = await codec.decodeFrame(m.bytes, m, r.route);
    const second = hash(again);
    if (second === want) return { ...again, exact: true, mismatchOn: r.route };
    // In a slot, the second decode wrote over the first.
    const kept = again.sab === r.sab && again.byteOffset === r.byteOffset ? again : r;
    return { ...kept, exact: false, reason: `${first}; ${again.route} gave ${second}` };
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
    } catch (err) {
      postMessage({ kind: "init-failed", reason: String(err?.message ?? err) });
    }
    return;
  }
  // A decoder that answers later still takes its frames in order: the next once this one ends, or once its codec says.
  if (m.kind === "decode") queue = queue.then(() => new Promise((next) => decode(m, next).finally(next)));
};

/** A slot for the next frame, claimed as its decode begins, so a decoder holds one at a time; while every slot is held, the view is told and answers. */
async function slotFor(stamps) {
  const t0 = now();
  for (let s = claim(slots); ; s = claim(slots)) {
    if (s) return s;
    const freed = new Promise((wake) => dry.push(wake));
    toConsumer.postMessage({ kind: "dry" });
    await freed;
    stamps.slotWaitMs = now() - t0;
  }
}

/** Only the view frees a slot, so a frame that failed or outgrew its slot hands it back. */
const letGo = ({ slot, take }) => toConsumer.postMessage({ kind: "free", slot, take });

async function decode(m, next) {
  const stamps = { ...m.stamps };
  let s = slots && (await slotFor(stamps));
  m.slot = s?.bytes;
  stamps.decodeStart = now();
  try {
    const r = await checked(m, await codec.decodeFrame(m.bytes, m, undefined, next));
    stamps.decodeEnd = now();
    if (s && r.sab !== slots.buffer) {
      letGo(s);
      s = null;
    }
    toConsumer.postMessage(picture(m, r, stamps, s ?? {}), transferOf(r.sab));
    s = null;
    // The wire buffer goes back to the transport's ring, where the next frame is read into it.
    postMessage({ kind: "done", index: m.index, gen: m.gen, exact: r.exact, byteCount: r.byteCount, buffer: m.bytes.buffer }, [m.bytes.buffer]);
  } catch (err) {
    if (s) letGo(s);
    const reason = String(err?.message ?? err);
    postMessage({ kind: "failed", index: m.index, gen: m.gen, reason, buffer: m.bytes.buffer }, [m.bytes.buffer]);
  }
}

function picture(m, { info, sab, byteOffset, byteCount, range, route, refusal, exact, reason, mismatchOn }, stamps, { slot, take }) {
  return {
    kind: "frame",
    index: m.index,
    gen: m.gen,
    pixels: sab,
    byteOffset,
    slot,
    take,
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
