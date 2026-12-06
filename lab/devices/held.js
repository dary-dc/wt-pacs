/** Coded frames held in memory decoded by the product's decoder workers, each frame timed where the product times it: cell 1's bench (bench.js) and its static form (static-bench.js). */
import { built } from "../../client/decode/wasm-glue.js";

const epochMs = () => performance.timeOrigin + performance.now();

/** As the viewer configures it: the view through WebCodecs first, HTJ2K through OpenJPH. */
const decoderOf = async (meta) => (meta.codec === "av1" ? { codec: "av1", optimal: meta.lossy !== undefined, ...(await built("dav1d")) } : built("openjph"));
const digestsOf = (meta) => (meta.digests?.algorithm === "xxh3-64" ? meta.digests.frames : undefined);

/** `count` decoder workers for `meta`'s series, started before any clock. */
export async function decodersFor(meta, count) {
  const decoder = await decoderOf(meta);
  return Promise.all(Array.from({ length: count }, () => start({ decoder, groupLength: meta.lossy?.g ?? 1, digests: digestsOf(meta) })));
}

/** `coded` (index → bytes, handed over) decoded by `workers`, which are terminated after. */
export async function decodeHeld(workers, meta, coded) {
  try {
    return { codec: meta.codec ?? "htj2k", decoders: workers.length, cores: navigator.hardwareConcurrency, ...(await timed(workers, [...coded.keys()].sort((a, b) => a - b), meta.lossy?.g ?? 1, coded)) };
  } finally {
    for (const w of workers) w.worker.terminate();
  }
}

/** One product decoder worker, initialised as the downloader initialises its own. */
function start(init) {
  const worker = new Worker(new URL("../../client/decode/decoder.js", import.meta.url), { type: "module" });
  const ch = new MessageChannel();
  return new Promise((resolve, reject) => {
    worker.onmessage = ({ data }) => (data.kind === "ready" ? resolve({ worker, port: ch.port2 }) : reject(new Error(`a decoder did not start: ${data.reason}`)));
    worker.onerror = (e) => reject(new Error(`a decoder did not start: ${e.message}`));
    worker.postMessage({ kind: "init", toConsumer: ch.port1, ...init }, [ch.port1]);
  });
}

/** Whole groups to the decoders, two outstanding each as the downloader's `perDecoder`; the span from the first hand-over to the last frame. */
function timed(workers, indices, g, coded) {
  const groups = [];
  for (let k = 0; k < indices.length; k += g) groups.push(indices.slice(k, k + g));
  const frames = [];
  const failures = [];
  let next = 0;
  return new Promise((resolve) => {
    const finish = () => frames.length + failures.length === indices.length && resolve(summary(t0, frames, failures));
    const give = (w) => {
      const group = groups[next++];
      if (!group) return;
      for (const i of group) w.worker.postMessage({ kind: "decode", index: i, gen: 0, key: i % g === 0, bytes: coded.get(i), stamps: {} }, [coded.get(i).buffer]);
    };
    const ends = (i) => i % g === g - 1 || i === indices.length - 1;
    workers.forEach((w) => {
      w.port.onmessage = ({ data: f }) => {
        if (f.preview) return;
        frames.push({ i: f.index, decoder: workers.indexOf(w), ms: f.stamps.decodeEnd - f.stamps.decodeStart, start: f.stamps.decodeStart, end: f.stamps.decodeEnd, route: f.route, exact: f.exact });
        if (ends(f.index)) give(w);
        finish();
      };
      w.worker.onmessage = ({ data }) => {
        if (data.kind !== "failed") return;
        failures.push({ i: data.index, reason: data.reason });
        if (ends(data.index)) give(w);
        finish();
      };
    });
    const t0 = epochMs();
    for (let round = 0; round < 2; round++) workers.forEach((w) => give(w));
  });
}

function summary(t0, frames, failures) {
  const spanMs = Math.max(...frames.map((f) => f.end)) - t0;
  // As the product: a frame without a digest is `unchecked`, a mismatch fails.
  const wrong = frames.find((f) => f.exact === false);
  const failure = failures[0] ? `frame ${failures[0].i}: ${failures[0].reason}` : wrong ? `frame ${wrong.i} decoded not exact` : null;
  return { frames: frames.sort((a, b) => a.i - b.i), t0, spanMs, effectiveMs: spanMs / (frames.length + failures.length), failures, failure };
}

