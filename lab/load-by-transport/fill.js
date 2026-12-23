// One reader's session over the product's downloader: docs/server/evidence/load-by-transport.md §5.
// ?transport=wt|ws&url=&hash=&cell=fill|idle|reconnect; the result is globalThis.__session, the frames so far __arrived.
import { DownloaderClient } from "/client/transport/consumer.js";

const query = new URLSearchParams(location.search);
const MODULES = { wt: undefined, ws: "/client/transport/ts/dist/ws-session.js" };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const hex = (buf) => Array.from(new Uint8Array(buf), (b) => b.toString(16).padStart(2, "0")).join("");

async function run() {
  const digests = await fetch("/lab/load-by-transport/.series/digests.json").then((r) => r.json());
  const frames = digests.length;
  const got = new Map();
  const checks = [];
  let failed = 0;
  let settle = () => {};
  globalThis.__arrived = 0;
  const arrived = (index, bytes) => {
    if (got.has(index)) return;
    got.set(index, bytes.length);
    globalThis.__arrived = got.size;
    checks.push(crypto.subtle.digest("SHA-256", bytes).then((d) => hex(d) === digests[index]));
    settle();
  };
  const dial = () => DownloaderClient.connect(query.get("url"), query.get("hash"), {
    port: new Worker("/client/transport/downloader.js", { type: "module" }),
    decode: false,
    decoders: 0,
    transport: MODULES[query.get("transport")],
    onFrame: (f) => arrived(f.frameIndex, f.bytes),
    onError: () => {
      failed++;
      settle();
    },
  });
  const until = (done) => new Promise((resolve) => {
    settle = () => (done() || failed) && resolve();
    settle();
  });
  const t0 = performance.now();
  const first = await dial();
  const dialMs = performance.now() - t0;
  const all = Array.from({ length: frames }, (_, i) => i);
  const cell = query.get("cell") || "fill";
  let survived;
  if (cell === "idle") {
    arrived(0, (await first.requestFrame(0)).bytes);
    await sleep(60_000);
    survived = await Promise.race([first.requestFrame(1).then((r) => (arrived(1, r.bytes), true), () => false), sleep(10_000).then(() => false)]);
    first.close();
  } else {
    first.want(all);
    if (cell === "reconnect") {
      await until(() => got.size >= frames / 2);
      const second = await dial();
      second.want(all.filter((i) => !got.has(i)));
      await sleep(5_000);
      first.close();
      await until(() => got.size === frames);
      second.close();
    } else {
      await until(() => got.size === frames);
      first.close();
    }
  }
  const ms = performance.now() - t0;
  const exact = (await Promise.all(checks)).filter(Boolean).length;
  const bytes = [...got.values()].reduce((a, b) => a + b, 0);
  await sleep(500);
  return { frames: got.size, exact, bytes, failed, dial_ms: Math.round(dialMs), ms: Math.round(ms), survived };
}

run().then(
  (r) => (globalThis.__session = r),
  (e) => (globalThis.__session = { error: String(e?.stack ?? e) }),
);
