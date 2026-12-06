// The product's store (client/transport/cache.js) holding decoded-size frames: written in one browser process, read in
// the next. docs/client/evidence/cache-options.md §7, lab/devices/README.md §The cold read
import { openCache } from "/client/transport/cache.js";

const frameOf = (bytes, i) => {
  const out = new Uint8Array(bytes);
  const words = new Uint32Array(out.buffer, 0, bytes >> 2);
  let x = (0x9e3779b9 ^ (i + 1)) >>> 0;
  for (let k = 0; k < words.length; k++) words[k] = x = (Math.imul(x, 1664525) + 1013904223) >>> 0;
  return out;
};

/** `frames` files of `bytes` each through the store's own write; resolves when the last is on disk. */
window.writeSeries = async (key, frames, bytes) => {
  const cache = await openCache({ key, identity: key });
  let last;
  for (let i = 0; i < frames; i++) last = cache.write(i, frameOf(bytes, i));
  await last;
  return { kept: cache.kept().length, onDisk: cache.onDisk() };
};

/**
 * Each frame's first read in this process, then two reads more in the order `order[i]` gives ("ab" or "ba"): ms of
 * each, and the bytes each gave (the store checks its XXH3; a miss gives none). A mutant holds every first read.
 */
window.readSeries = async (key, order, holdFirstMs = 0) => {
  const cache = await openCache({ key, identity: key });
  const rows = [];
  const timed = async (i, hold = 0) => {
    const t = performance.now();
    for (const end = t + hold; performance.now() < end;);
    const got = await cache.read(i);
    return { ms: performance.now() - t, bytes: got?.length ?? 0 };
  };
  for (let i = 0; i < order.length; i++) {
    const first = await timed(i, holdFirstMs);
    const again = {};
    for (const arm of order[i]) again[arm] = await timed(i);
    rows.push({ frame: i, first, a: again.a, b: again.b });
  }
  return { kept: cache.kept().length, rows };
};

/** `n` reads at once of frames already read, `rounds` times: the store's aggregate rate where the host saturates. */
window.readTogether = async (key, frames, n, rounds) => {
  const cache = await openCache({ key, identity: key });
  const out = [];
  for (let r = 0; r < rounds; r++) {
    const picks = Array.from({ length: n }, (_, k) => (r * n + k) % frames);
    const t = performance.now();
    const got = await Promise.all(picks.map((i) => cache.read(i)));
    out.push({ ms: performance.now() - t, bytes: got.reduce((s, g) => s + (g?.length ?? 0), 0) });
  }
  return out;
};


/** On a phone through the kit's host: `?phase=write` keeps the series, `?phase=read` reads it in a new process and posts its rows. */
const q = new URLSearchParams(location.search);
const KEY = q.get("key") ?? "cold";
const FRAMES = Number(q.get("frames") ?? 48);
const say = (s) => { document.body.append(`${s}\n`); };
const post = (rows) => fetch("/collect", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(rows) });
const phases = {
  write: async () => ({ written: await window.writeSeries(KEY, FRAMES, Number(q.get("bytes") ?? 2560 * 3328 * 2)) }),
  read: async () => {
    const round = Number(q.get("round") ?? 0);
    const order = Array.from({ length: FRAMES }, (_, i) => ((i + round) % 2 ? "ba" : "ab"));
    return { round, read: await window.readSeries(KEY, order), together: { 1: await window.readTogether(KEY, FRAMES, 1, 8), 3: await window.readTogether(KEY, FRAMES, 3, 8) } };
  },
};
if (phases[q.get("phase")]) {
  phases[q.get("phase")]()
    .then((out) => post([{ run: "coldread", phase: q.get("phase"), key: KEY, userAgent: navigator.userAgent, ...out }]).then(() => say(`${q.get("phase")} done`)))
    .catch((e) => say(`failed: ${e.message}`));
}
document.body.dataset.ready = "1";
