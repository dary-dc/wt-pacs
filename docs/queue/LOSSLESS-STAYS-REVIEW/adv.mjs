import assert from "node:assert/strict";
const which = process.argv[2] ?? "/tmp/claude-0/ls";
const { Controller } = await import(`${which}/client/view/controller.js`);
const frame = (i) => ({ frameIndex: i, info: { pixels: new Uint16Array([0,0,0,0,0,0]).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 0, exact: undefined, route: "av1" } });
const exactFrame = (i, exact = true) => ({ frameIndex: i, info: { ...frame(i).info, pixels: new Uint16Array([9,9,9,9,9,9]).buffer, exact, route: "htj2k" } });
const tick = () => new Promise(setImmediate);
function rig({ frames = 24, budget = 4, g = 1, keepAhead = false, answer } = {}) {
  const painted = [], events = [], wants = [], exactAsks = [];
  const c = new Controller({ meta: { frameCount: frames, width: 3, height: 2, bitsStored: 16, window: { center: [3], width: [6] }, codec: "av1", lossy: { q: 8, g, depth: 10 }, exactSeries: "s" },
    fillMode: true, keepAhead, size: { width: 2, height: 3, dpr: 1 }, emit: (t, e) => events.push([t, e]), paint: (f, d) => (painted.push({ f, i: c.current }), {}), budget, exactRetryMs: 5 });
  c.client = { requestFrame: () => Promise.resolve(), cancel: () => Promise.resolve(), fill() {} };
  c.store.downloader = { want: (m) => wants.push(m.join()) };
  c.exactClient = { requestFrame: (i) => (exactAsks.push(i), (answer ?? (() => Promise.resolve(exactFrame(i))))(i)) };
  const deliver = () => { const gs = new Set(c.store.asked.map((i) => i - (i % g))); for (const k of gs) for (let i = k; i < Math.min(k + g, frames); i++) c.take(frame(i)); };
  const step = async (i) => { const s = c.show(i); deliver(); await Promise.race([s, new Promise((r) => setTimeout(r, 200))]); await c.repaint(); };
  const walk = async (a, b) => { for (let i = a; i !== b; i += Math.sign(b - a)) await step(i + Math.sign(b - a)); };
  const viewPaintedAt = (i, after) => painted.slice(after).filter((p) => p.i === i && new Uint16Array(p.f.info.pixels)[0] === 0).length;
  const shown = (i) => events.filter(([t, e]) => t === "shown" && e.i === i).map(([, e]) => e.quality);
  return { c, painted, events, wants, exactAsks, deliver, step, walk, viewPaintedAt, shown };
}
const results = [];
const t = async (name, fn) => { try { await fn(); results.push(`ok   ${name}`); } catch (e) { results.push(`FAIL ${name}: ${e.message.split("\n")[0]}`); } };

await t("A left in flight, evicted on its own hold, back: no view painted", async () => {
  for (const g of [1, 8]) {
    const p = Promise.withResolvers(); let first = true;
    const r = rig({ g, budget: g === 1 ? 4 : 16, answer: (i) => first ? (first = false, p.promise) : Promise.resolve(exactFrame(i)) });
    await r.step(1); const pressed = r.c.showExact();
    await r.walk(1, 20); p.resolve(exactFrame(1)); await pressed;
    const mark = r.painted.length;
    await r.walk(20, 0);
    assert.equal(r.viewPaintedAt(1, mark), 0, `g ${g}: view painted at 1`);
    assert.deepEqual(r.exactAsks, [1, 1], `g ${g}`);
  }
});
await t("B keep-ahead (?window=v0), groups of 8: away and back, no view painted", async () => {
  const r = rig({ g: 8, budget: 16, keepAhead: true });
  await r.step(1); await r.c.showExact(); const mark = r.painted.length;
  await r.walk(1, 23); await r.walk(23, 0);
  assert.equal(r.viewPaintedAt(1, mark), 0);
  assert.ok(!r.wants.slice(1).some((w) => w.split(",").includes("1")) , "view asked: " + r.wants.filter(w=>w.split(",").includes("1")).length);
});
await t("C fast scroll (no await between steps), back and forth thrice: no view painted", async () => {
  const r = rig({ g: 1, budget: 4 });
  await r.step(5); await r.c.showExact(); const mark = r.painted.length;
  for (let k = 0; k < 3; k++) { for (let i = 6; i < 20; i++) { r.c.show(i); r.deliver(); } for (let i = 19; i >= 0; i--) { r.c.show(i); r.deliver(); if (i === 5) await tick(); } }
  for (let k = 0; k < 20; k++) await tick();
  await r.c.repaint();
  assert.equal(r.viewPaintedAt(5, mark), 0);
});
await t("D exact session lost after the slice was exact: what is shown on the way back", async () => {
  let lost = false;
  const r = rig({ answer: (i) => lost ? Promise.reject(Object.assign(new Error("session lost"), { lost: true })) : Promise.resolve(exactFrame(i)) });
  await r.step(1); await r.c.showExact(); await r.walk(1, 12); lost = true; const mark = r.painted.length;
  await r.walk(12, 1); for (let k = 0; k < 10; k++) { await new Promise((z) => setTimeout(z, 10)); r.deliver(); } await r.c.repaint();
  results.push(`     D: view painted at 1 after loss: ${r.viewPaintedAt(1, mark)}, last label ${r.shown(1).at(-1)}`);
});
await t("E a far slice's exact ask in flight delays the current exact slice", async () => {
  const hang = Promise.withResolvers();
  const r = rig({ answer: (i) => i === 15 ? hang.promise : Promise.resolve(exactFrame(i)) });
  await r.step(1); await r.c.showExact(); await r.walk(1, 15); r.c.showExact();
  await r.walk(15, 1);
  results.push(`     E: at 1 with 15's ask hanging, exact asks ${r.exactAsks}, painted slice of last paint ${new Uint16Array(r.painted.at(-1).f.info.pixels)[0] === 9 ? "exact" : "view/other"}, store has 1: ${r.c.store.has(1)}`);
  hang.resolve(exactFrame(15)); for (let k = 0; k < 10; k++) await tick(); await r.c.repaint();
  results.push(`     E: after 15 resolves, asks ${r.exactAsks}, store has 1: ${r.c.store.has(1)}`);
});
await t("F lossless only on a frame whose digest matched (view frame claiming exact)", async () => {
  const r = rig({ answer: (i) => Promise.resolve(exactFrame(i, false)) });
  await r.step(1);
  const f = frame(2); f.info.exact = true; r.c.take(f);
  await r.c.showExact(); await r.step(2); await r.step(1);
  assert.ok(!r.events.some(([t, e]) => t === "shown" && e.quality === "lossless"));
});
console.log(results.join("\n"));
