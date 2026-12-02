// One visit: a pass forward then back over n = 50, G = 8, W = 15 on the timed stand-in; prints one JSON row.
const [arm, dwell, perFrame, decodeMs, oneWay] = process.argv.slice(2);
const { world } = await import(`${process.env.ARMS}/${arm}/.probe/timed.mjs`);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const failed = [];
const w = await world("c", { n: 50, g: 8, budget: 15, perFrame: +perFrame, decodeMs: +decodeMs, oneWay: +oneWay });
globalThis.postMessage = (m) => m.kind === "failed" && failed.push(m.index);
while (w.wire.length < 15) await sleep(10);
await sleep(500);
async function pass(path) {
  const before = w.wire.length; let waited = 0, waitMs = 0, stuck = 0;
  for (const i of path) {
    w.c.show(i);
    const s = performance.now();
    while (!w.c.store.has(i) && performance.now() - s < 5000) await sleep(2);
    if (!w.c.store.has(i)) stuck++;
    const d = performance.now() - s;
    if (d > 5) { waited++; waitMs += d; (globalThis.steps ??= []).push(`${i}:${Math.round(d)}`); }
    await sleep(+dwell);
  }
  return { frames: w.wire.length - before, waited, waitMs: Math.round(waitMs), stuck };
}
const forward = await pass(Array.from({ length: 50 }, (_, i) => i));
globalThis.steps.push("/"); globalThis.held0 = Array.from({ length: 50 }, (_, i) => w.c.store.has(i) ? i : null).filter((x) => x !== null).join(","); globalThis.back0 = w.wire.length; globalThis.tb = performance.now(); const backward = await pass(Array.from({ length: 50 }, (_, i) => 49 - i));
console.log(globalThis.steps.join(" ")); console.log("back wire:", w.wire.slice(globalThis.back0).map((x) => x.i + "@" + x.t).join(" ")); console.log("held at back start:", globalThis.held0); console.log(JSON.stringify({ arm, dwell: +dwell, perFrame: +perFrame, forward, backward, failed: failed.length }));
process.exit(0);
