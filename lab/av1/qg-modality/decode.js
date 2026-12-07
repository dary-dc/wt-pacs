// One stream in a worker of its own: a fresh decoder opened off the clock, then every unit in order, one in flight,
// and a jump to the middle group's middle frame from its key frame on a fresh decoder. README.md §Timed.
import { dav1d, fetchBytes, hex, webcodecs } from "../profiles/decoders.js";

onmessage = async ({ data: o }) => {
  try {
    const blob = await fetchBytes(o.file);
    const units = [];
    let at = 0;
    for (const n of o.sizes) units.push(blob.subarray(at, (at += n)));
    const d = o.decoder === "dav1d" ? await dav1d() : await webcodecs(units[0]);
    await d.decode(units[0]);
    await d.flush();
    await d.fresh();
    const ms = [];
    const hashes = [];
    for (const u of units) {
      const t0 = performance.now();
      const px = await d.decode(u);
      ms.push(performance.now() - t0);
      hashes.push(await hex(px));
    }
    await d.fresh();
    const key = Math.floor(units.length / 2 / o.g) * o.g;
    const to = Math.min(key + Math.floor(o.g / 2), units.length - 1);
    const t0 = performance.now();
    let px;
    for (let i = key; i <= to; i++) px = await d.decode(units[i]);
    const jumpMs = performance.now() - t0;
    postMessage({ ms, hashes, jump: { key, to, ms: jumpMs, hash: await hex(px) } });
  } catch (e) {
    postMessage({ error: String(e?.message ?? e) });
  }
};
