const run = async (root, seed, g, keepAhead) => {
  const { Controller } = await import(`${root}/client/view/controller.js?${seed}${g}${keepAhead}`);
  let s = seed; const rnd = () => ((s = (s * 1103515245 + 12345) % 2 ** 31) / 2 ** 31);
  const frames = 40, log = [];
  const frame = (i) => ({ frameIndex: i, info: { pixels: new Uint16Array([i]).buffer, width: 1, height: 1, bits: 16, components: 1, signed: false, min: 0, max: 0, route: "av1" } });
  const c = new Controller({ meta: { frameCount: frames, width: 1, height: 1, bitsStored: 16, window: { center: [3], width: [6] }, codec: "av1", lossy: { q: 8, g, depth: 10 }, exactSeries: "s" },
    fillMode: true, keepAhead, size: { width: 2, height: 3, dpr: 1 }, emit: (t, e) => log.push(`${t} ${JSON.stringify({ ...e, at: 0, fillMs: 0, firstShownMs: 0 })}`), paint: (f) => (log.push(`paint ${f && new Uint16Array(f.info.pixels)[0]}`), {}), budget: 12 });
  c.client = { requestFrame: () => Promise.resolve(), cancel: () => Promise.resolve(), fill() {} };
  c.store.downloader = { want: (m, d) => log.push(`want ${m.join()} ${d}`) };
  c.exactClient = { requestFrame: () => Promise.resolve() };
  let pos = 0;
  for (let k = 0; k < 300; k++) {
    const r = rnd();
    if (r < 0.6) { pos = Math.max(0, Math.min(frames - 1, pos + (rnd() < 0.7 ? 1 : -1) * (1 + Math.floor(rnd() * 3)))); c.show(pos); }
    else { const a = c.store.asked; if (a.length) { const i = a[Math.floor(rnd() * Math.min(a.length, 6))]; for (let j = i - (i % g); j < Math.min(i - (i % g) + g, frames); j++) c.take(frame(j)); } }
    if (rnd() < 0.3) await new Promise(setImmediate);
  }
  await c.repaint();
  return log.join("\n");
};
let bad = 0;
for (const g of [1, 8]) for (const ka of [false, true]) for (let seed = 1; seed <= 40; seed++) {
  const [a, b] = [await run("/tmp/claude-0/base", seed, g, ka), await run("/tmp/claude-0/ls", seed, g, ka)];
  if (a !== b) { bad++; if (bad < 3) console.log("differs", g, ka, seed); }
}
console.log("runs 160, differing", bad);
