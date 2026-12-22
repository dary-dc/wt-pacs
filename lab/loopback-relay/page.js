// One load over the product's downloader: a whole series, or asks one at a time. Query: transport=wt|ws,
// wt_url, cert, ws_url, load=fill|asks, frames, asks, seed. The result is window.__loopbackRelay.
import { DownloaderClient } from "/client/transport/consumer.js";

const q = new URLSearchParams(location.search);
const frames = Number(q.get("frames"));
const result = (globalThis.__loopbackRelay = { load: q.get("load"), transport: q.get("transport") });
const ms = (t) => Math.round(t * 10) / 10;

let checksum = 0;
let bytes = 0;
/** One byte per 4 KiB and the last: the bytes are read, and both arms must agree on them in any order. */
function touch(b) {
  let h = 0;
  for (let i = 0; i < b.length; i += 4096) h = (h * 31 + b[i]) >>> 0;
  if (b.length) h = (h * 31 + b[b.length - 1]) >>> 0;
  checksum = (checksum + h) >>> 0;
  bytes += b.length;
}

/** A seeded shuffle of the series, so asks name frames no load has fetched and both arms ask the same ones. */
function shuffled(n, seed) {
  const a = Array.from({ length: n }, (_, i) => i);
  let s = seed >>> 0 || 1;
  for (let i = n - 1; i > 0; i--) {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    const j = s % (i + 1);
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

async function run() {
  let delivered = 0;
  let fillDone;
  const filled = new Promise((r) => (fillDone = r));
  const client = await DownloaderClient.connect(q.get("wt_url"), q.get("cert"), {
    port: new Worker("/client/transport/downloader.js", { type: "module" }),
    decode: false,
    decoders: 0,
    transport: q.get("transport") === "ws" ? "/client/transport/ts/dist/ws-session.js" : undefined,
    ...(q.get("transport") === "ws" ? { wsUrl: q.get("ws_url") } : {}),
    onFrame: (f) => {
      if (delivered === 0) result.first_frame_ms = ms(performance.now());
      touch(f.bytes);
      if (++delivered === frames) fillDone();
    },
    onError: ({ frameIndex, reason }) => {
      result.error = `frame ${frameIndex}: ${reason}`;
      fillDone();
    },
  });
  result.session_ms = ms(performance.now());
  if (result.load === "fill") {
    const t0 = performance.now();
    client.want(Array.from({ length: frames }, (_, i) => i));
    await filled;
    result.fill_ms = ms(performance.now() - t0);
    result.delivered = delivered;
  } else {
    result.ask_ms = [];
    for (const frame of shuffled(frames, Number(q.get("seed"))).slice(0, Number(q.get("asks")))) {
      await new Promise((r) => setTimeout(r, 100));
      const t0 = performance.now();
      const r = await client.requestFrame(frame);
      result.ask_ms.push(ms(performance.now() - t0));
      touch(r.bytes);
    }
  }
  Object.assign(result, { bytes, checksum });
  client.close();
}

run().then(
  () => (result.done = true),
  (e) => ((result.error = String(e?.stack ?? e)), (result.done = true)),
);
