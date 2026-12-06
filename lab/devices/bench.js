/** Cell 1's in-memory decode bench and arm C2's exact fill, each a downloader beside the viewer's: lab/devices/README.md §The round */
import { built } from "../../client/decode/wasm-glue.js";
import { DownloaderClient } from "../../client/transport/consumer.js";
import { pairOf } from "../../client/viewer/pair.js";
import { decodeHeld, decodersFor } from "./held.js";

const epochMs = () => performance.timeOrigin + performance.now();

const groupOf = (meta) => (meta.lossy?.g > 1 ? { groupLength: meta.lossy.g, frameCount: meta.frameCount } : {});

/** Every frame of `indices` handed to `take`, or the first refusal; the downloader closed either way. */
async function fill(url, certHash, opts, indices, take) {
  const left = new Set(indices);
  let settle;
  const all = new Promise((resolve, reject) => (settle = { resolve, reject }));
  const client = await DownloaderClient.connect(url, certHash, {
    ...opts,
    fill: indices,
    onFrame: (f) => left.delete(f.frameIndex) && (take(f), left.size || settle.resolve()),
    onError: ({ frameIndex, reason }) => settle.reject(new Error(`frame ${frameIndex}: ${reason}`)),
  });
  try {
    await all;
  } finally {
    client.close();
  }
}

/** The first `count` frames decoded from memory by `decoders` decoder workers, each frame timed where the product times it. */
export async function bench({ meta, transport, count, decoders }) {
  const indices = [...Array(Math.min(count, meta.frameCount)).keys()];
  const coded = new Map();
  await fill(transport.wt_url, transport.cert_sha256, { transport: transport.module, decode: false, ...groupOf(meta) }, indices, (f) => coded.set(f.frameIndex, f.bytes));
  return decodeHeld(await decodersFor(meta, decoders), meta, coded);
}

/** Arm C2: the whole exact series on its own downloader once the view has filled, every frame checked by its digest. */
export async function exactFill(meta, transport, decoders) {
  const p = pairOf(meta);
  if (!p) return { failure: "exactFill: the series has no exact series" };
  const [exact, t] = await Promise.all([p.metadata, p.transport].map((u) => fetch(u).then((r) => r.json())));
  const frames = [];
  const issuedAt = epochMs();
  const opts = { transport: transport.module, transportFile: new URL(p.transport, location).href, digests: exact.digests.frames, decoder: await built("openjph"), ...(decoders && { decoders }) };
  try {
    await fill(t.wt_url, t.cert_sha256, opts, [...Array(exact.frameCount).keys()], (f) => frames.push({ i: f.frameIndex, at: epochMs(), exact: f.info.exact, route: f.info.route,
      kb: +(f.info.wireBytes / 1024).toFixed(1), decodeMs: f.info.stamps.decodeEnd - f.info.stamps.decodeStart }));
  } catch (e) {
    return { issuedAt, frames, failure: `exactFill: ${e.message}` };
  }
  const notExact = frames.find((f) => f.exact !== true);
  return { issuedAt, spanMs: Math.max(...frames.map((f) => f.at)) - issuedAt, frames, failure: notExact ? `exactFill: frame ${notExact.i} decoded ${notExact.exact}, not exact` : null };
}
