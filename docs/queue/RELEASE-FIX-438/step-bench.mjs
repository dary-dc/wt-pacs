// node step-bench.mjs <treeA> <treeB> <rounds>: ms per step of Controller.show over held frames, A and B interleaved ABBA.
const [A, B, R = "20"] = process.argv.slice(2);
const mods = { A: await import(`${A}/client/view/controller.js`), B: await import(`${B}/client/view/controller.js`) };
const N = 200;
const frame = (i) => ({ frameIndex: i, info: { pixels: new Uint16Array(6).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 5, exact: true, stamps: {} } });
async function run(m, worker) {
  const c = new m.Controller({ meta: { frameCount: N, width: 3, height: 2, window: { center: [3], width: [6] } }, fillMode: true,
    size: { width: 2, height: 3, dpr: 1 }, emit: () => {}, paint: () => ({ uploaded: true }), budget: N });
  c.client = { requestFrame: (i) => Promise.resolve(frame(i)), cancel: () => Promise.resolve(), fill: () => {} };
  for (let i = 0; i < N; i++) c.take(frame(i));
  if (worker) c.store.downloader = { want: () => {} };
  const t0 = performance.now();
  for (let pass = 0; pass < 10; pass++) for (let i = 0; i < N; i++) await c.show(pass % 2 ? N - 1 - i : i);
  return (performance.now() - t0) / (10 * N);
}
const out = { A: { page: [], worker: [] }, B: { page: [], worker: [] } };
for (const w of [false, true]) for (let k = 0; k < 3; k++) { await run(mods.A, w); await run(mods.B, w); }
for (let r = 0; r < +R; r++) for (const w of [false, true]) for (const v of r % 2 ? ["B", "A", "A", "B"] : ["A", "B", "B", "A"]) out[v][w ? "worker" : "page"].push(await run(mods[v], w));
const med = (a) => { const s = [...a].sort((x, y) => x - y); return s[s.length >> 1]; };
for (const k of ["page", "worker"]) console.log(JSON.stringify({ view: k, A_us: +(1000 * med(out.A[k])).toFixed(2), B_us: +(1000 * med(out.B[k])).toFixed(2), ratio: +(med(out.B[k]) / med(out.A[k])).toFixed(3), n: out.A[k].length }));
