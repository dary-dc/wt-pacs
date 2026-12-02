// node exact-bench.mjs <parent tree> <change tree> [rounds]: showExact then showOptimal on a held frame, the exact
// series answering at once; ABBA-interleaved, µs per press. Prints one JSON row per run.
const [A, B, rounds = 30] = process.argv.slice(2);
const load = async (root) => (await import(`${root}/client/view/controller.js`)).Controller;
const C = { A: await load(A), B: await load(B) };
const frame = (i, exact) => ({ frameIndex: i, info: { pixels: new Uint16Array(6).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 5, exact, stamps: {} } });
function make(Controller) {
  const c = new Controller({ meta: { frameCount: 4, width: 3, height: 2, codec: "av1", lossy: { q: 30, g: 1, depth: 10 }, exactSeries: "s", window: { center: [3], width: [6] } },
    fillMode: false, size: { width: 2, height: 3, dpr: 1 }, emit: () => {}, paint: () => ({ uploaded: false }) });
  c.client = { requestFrame: (i) => Promise.resolve(frame(i, true)), cancel: () => Promise.resolve(), fill: () => {} };
  for (const i of [0, 1, 2, 3]) c.take(frame(i, true));
  c.exactClient = { requestFrame: (i) => Promise.resolve(frame(i, true)) };
  return c;
}
async function run(Controller, presses = 2000) {
  const c = make(Controller);
  const t = performance.now();
  for (let k = 0; k < presses; k++) { await c.showExact(); await c.showOptimal(); }
  return ((performance.now() - t) * 1000) / presses;
}
for (const k of ["A", "B"]) await run(C[k]);
const us = { A: [], B: [] };
for (let r = 0; r < rounds; r++) for (const k of r % 2 ? ["B", "A", "A", "B"] : ["A", "B", "B", "A"]) us[k].push(await run(C[k]));
const med = (a) => a.toSorted((x, y) => x - y)[a.length >> 1];
console.log(JSON.stringify({ node: process.version, rounds, presses: 2000, parentUs: med(us.A), changeUs: med(us.B), ratio: med(us.B) / med(us.A) }));
