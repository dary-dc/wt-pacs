// LOSSLESS-LOST-FIX-REVIEW probe: usage node walks.mjs <root with client/>; prints one line a scenario.
import assert from "node:assert/strict";
const root = process.argv[2];
const { Controller } = await import(`${root}/client/view/controller.js`);
const frame = (i) => ({ frameIndex: i, info: { pixels: new Uint16Array([0,0,0,0,0,0]).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 0, exact: undefined, route: "av1" } });
const exactFrame = (i, exact = true) => ({ frameIndex: i, info: { ...frame(i).info, pixels: new Uint16Array([9,9,9,9,9,9]).buffer, exact, route: "htj2k" } });
const tick = () => new Promise(setImmediate);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function rig({ frames = 24, budget = 4, g = 1 } = {}) {
  const painted = [], events = [], exactAsks = [];
  const c = new Controller({ meta: { frameCount: frames, width: 3, height: 2, bitsStored: 16, window: { center: [3], width: [6] }, codec: "av1", lossy: { q: 8, g, depth: 10 }, exactSeries: "s" },
    fillMode: true, size: { width: 2, height: 3, dpr: 1 }, emit: (t, e) => events.push([t, e]), paint: (f) => (painted.push({ f, i: c.current }), {}), budget, exactRetryMs: 5 });
  c.client = { requestFrame: () => Promise.resolve(), cancel: () => Promise.resolve(), fill() {} };
  c.store.downloader = { want: () => {} };
  let answer = (i) => Promise.resolve(exactFrame(i));
  c.exactClient = { requestFrame: (i) => (exactAsks.push(i), answer(i)) };
  const deliver = () => { const gs = new Set(c.store.asked.map((i) => i - (i % g))); for (const k of gs) for (let i = k; i < Math.min(k + g, frames); i++) c.take(frame(i)); };
  const step = async (i) => { const s = c.show(i); deliver(); await Promise.race([s, sleep(50)]); await c.repaint(); };
  const walk = async (a, b) => { for (let i = a; i !== b; i += Math.sign(b - a)) await step(i + Math.sign(b - a)); };
  const shown = (i) => events.filter(([t, e]) => t === "shown" && e.i === i).map(([, e]) => e.quality);
  return { c, painted, events, exactAsks, deliver, step, walk, shown, setAnswer: (f) => (answer = f) };
}
// A timed FIFO exact series: one decoder, `ms` an ask, served in order of asking.
function timedFifo(r, ms) {
  const f = { inFlight: 0, most: 0, served: [], at: {} };
  let chain = Promise.resolve();
  const t0 = performance.now();
  r.setAnswer((i) => {
    f.most = Math.max(f.most, ++f.inFlight);
    const p = chain.then(() => sleep(ms)).then(() => { f.inFlight--; f.served.push(i); f.at[i] = Math.round(performance.now() - t0); return exactFrame(i); });
    chain = p;
    return p;
  });
  f.t0 = t0;
  return f;
}
async function prepared(top) {
  const r = rig({ frames: 24, budget: 4 });
  for (let i = 2; i <= 7; i++) { await r.step(i); await r.c.showExact(); }
  await r.walk(7, top);
  return r;
}
const out = [];
// 1. fast scroll back 20 -> 2 in one go, decode 40 ms an ask
{
  const r = await prepared(20); const f = timedFifo(r, 40); const n0 = r.exactAsks.length;
  for (let i = 19; i >= 2; i--) { r.c.show(i); r.deliver(); }
  const tStop = Math.round(performance.now() - f.t0);
  await sleep(400);
  out.push(`1 fast scroll back 20->2, 40 ms a decode: asks ${r.exactAsks.slice(n0)}, most in flight ${f.most}, served ${f.served}, hand's slice 2 served at ${f.at[2]} ms (stop at ${tStop} ms)`);
}
// 2. cine back 20 -> 2, a step every 15 ms, decode 40 ms an ask; then stays on 2
{
  const r = await prepared(20); const f = timedFifo(r, 40); const n0 = r.exactAsks.length;
  const exactWhenShown = [];
  for (let i = 19; i >= 2; i--) { r.c.show(i); r.deliver(); await sleep(15); if (i <= 7) exactWhenShown.push(`${i}:${r.shown(i).at(-1) ?? "-"}`); }
  const tStop = Math.round(performance.now() - f.t0);
  await sleep(400); await r.c.repaint();
  const passed = r.exactAsks.slice(n0).filter((i) => i !== 2);
  out.push(`2 cine back 20->2, 15 ms a step, 40 ms a decode: asks ${r.exactAsks.slice(n0)}, most in flight ${f.most}, served ${f.served}, stop ${tStop} ms, 2 served ${f.at[2]} ms; passed slices decoded ${passed.length}; label at 2 after: ${r.shown(2).at(-1)}`);
}
// 3. a far press (16) in flight, then fast scroll back 8 -> 2
{
  const r = await prepared(16); const f = timedFifo(r, 40); const n0 = r.exactAsks.length;
  r.c.showExact();
  for (let i = 15; i >= 2; i--) { r.c.show(i); r.deliver(); }
  await sleep(500);
  out.push(`3 press 16 then fast scroll 15->2: asks ${r.exactAsks.slice(n0)}, most in flight ${f.most}, served ${f.served}`);
}
// 4. second ask refused, and second ask lost then the connection back
for (const kind of ["refused", "lost"]) {
  const r = rig({ frames: 24, budget: 4 });
  await r.step(1); await r.c.showExact(); await r.walk(1, 12);
  let down = true;
  r.setAnswer((i) => down ? Promise.reject(Object.assign(new Error(`${kind}`), { lost: kind === "lost" })) : Promise.resolve(exactFrame(i)));
  const n0 = r.exactAsks.length, p0 = r.painted.length;
  await r.walk(12, 1);
  await sleep(40);
  const mid = r.shown(1).at(-1), waiting = r.events.filter(([t, e]) => t === "waiting" && e.i === 1).length, viewPainted = r.painted.filter((p) => p.i === 1 && new Uint16Array(p.f.info.pixels)[0] === 0).length;
  const asksDown = r.exactAsks.length - n0;
  down = false; await sleep(40); await r.c.repaint();
  out.push(`4 second ask ${kind}: asks while down ${asksDown}, label while down ${mid}, waiting events ${waiting}, view painted at 1 after the loss: ${viewPainted}; after back: label ${r.shown(1).at(-1)}`);
}
// 5. the last unpressed ask's slice refused, pressed again (its button), then the hand moves to another dropped exact slice
{
  const r = rig({ frames: 24, budget: 4 });
  for (const i of [2, 5]) { await r.step(i); await r.c.showExact(); }
  await r.walk(5, 16);
  let hang = null;
  r.setAnswer((i) => Promise.reject(Object.assign(new Error("refused"), { lost: false })));
  await r.walk(16, 5); await sleep(20); await r.c.repaint();
  const l5 = r.shown(5).at(-1);
  // press 5 again: its ask hangs (a far, slow wire); then the hand goes to 2
  const pending = [];
  r.setAnswer((i) => new Promise((res) => pending.push({ i, res })));
  const n0 = r.exactAsks.length;
  r.c.showExact();
  await r.walk(5, 2); await sleep(30);
  out.push(`5 slice 5 refused (label ${l5}), pressed again and hanging, hand to 2: asks ${r.exactAsks.slice(n0)} (2 ${r.exactAsks.slice(n0).includes(2) ? "asked beside the press" : "NOT asked: held behind the press"})`);
  for (const p of pending) p.res(exactFrame(p.i));
  await sleep(30);
  out.push(`  after the press is answered: asks ${r.exactAsks.slice(n0)}`);
}
console.log(out.join("\n"));
process.exit(0);
