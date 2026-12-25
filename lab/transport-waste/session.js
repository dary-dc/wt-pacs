// One reading session over the product's downloader: open, scroll, jump, fill, stop.
// docs/transport/evidence/transport-waste.md §3. ?transport=ts|ws; the result is window.__session.
import { DownloaderClient } from "/client/transport/consumer.js";

const query = new URLSearchParams(location.search);
const transport = query.get("transport") || "ts";
// idle=<ms>: open frame 0, hold the session that long with nothing asked, stop (amendment 3).
const idle = Number(query.get("idle") || 0);
// fillAsks=<n>: during the fill, n asks for the last frame not yet arrived, evenly spaced over its frames (send-window-held.md).
const fillAsks = Number(query.get("fillAsks") || 0);
// trace=1: each frame's arrival and each ask's send and answer, wall-clock ms, to lay beside the server's rows.
const trace = query.get("trace") === "1";
const wall = () => Math.round((performance.timeOrigin + performance.now()) * 10) / 10;
const MODULES = { ts: undefined, ws: "/client/transport/ts/dist/ws-session.js" };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function run() {
  const cfg = await fetch("/wt/dev-transport.json").then((r) => r.json());
  const frames = Number((await fetch("/series/metadata").then((r) => r.json())).frameCount);
  const got = { frames: 0, bytes: 0, failed: 0, each: new Map() };
  const traced = { arrived: [], asked: [] };
  const settle = [];
  const arrived = (index, bytes) => {
    got.frames++;
    if (trace) traced.arrived.push([index, wall()]);
    got.bytes += bytes.length;
    got.each.set(index, (got.each.get(index) ?? 0) + 1);
    settle.splice(0).forEach((f) => f());
  };
  const client = await DownloaderClient.connect(cfg.wt_url, cfg.cert_sha256, {
    port: new Worker("/client/transport/downloader.js", { type: "module" }),
    decode: false,
    decoders: 0,
    transport: MODULES[transport],
    onFrame: (f) => arrived(f.frameIndex, f.bytes),
    onError: () => {
      got.failed++;
      settle.splice(0).forEach((f) => f());
    },
  });
  const waits = [];
  const ask = async (i) => {
    const at = performance.now();
    const sent = wall();
    const r = await client.requestFrame(i);
    waits.push(Math.round(performance.now() - at));
    if (trace) traced.asked.push([i, sent, wall()]);
    arrived(i, r.bytes);
  };
  const until = (done) => new Promise((resolve) => {
    const check = () => (done() || got.failed ? resolve() : settle.push(check));
    check();
  });
  const t0 = performance.now();
  await ask(0);
  if (idle) {
    await sleep(idle);
    client.close();
    await sleep(1200);
    return { frames: got.frames, unique: got.each.size, bytes: got.bytes, failed: got.failed, ms: Math.round(performance.now() - t0) };
  }
  for (let i = 1; i <= 15; i++) {
    const at = performance.now();
    await ask(i);
    await sleep(Math.max(0, 100 - (performance.now() - at)));
  }
  await ask(25);
  await ask(12);
  const all = Array.from({ length: frames }, (_, i) => i);
  const asks = waits.splice(0);
  const filled = () => got.each.size === frames;
  const waitAll = until(filled);
  const owed = all.filter((i) => !got.each.has(i));
  const fillAt = performance.now();
  const fillWall = wall();
  client.want(owed);
  for (let k = 1; k <= fillAsks; k++) {
    await until(() => filled() || got.each.size >= frames - owed.length + Math.floor((owed.length * k) / (fillAsks + 1)));
    const last = all.findLast((i) => !got.each.has(i));
    if (last !== undefined) await ask(last);
  }
  await waitAll;
  const done = performance.now();
  client.close();
  await sleep(1200);
  return {
    frames: got.frames, unique: got.each.size, bytes: got.bytes, failed: got.failed,
    ms: Math.round(done - t0), fill_ms: Math.round(done - fillAt), asks, fill_asks: waits,
    ...(trace && { fill_wall: fillWall, ...traced }),
  };
}

run().then(
  (r) => (globalThis.__session = r),
  (e) => (globalThis.__session = { error: String(e?.stack ?? e) }),
);
