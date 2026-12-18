// node fast-scroll.mjs <repo> — on demand, every frame on the device: steps 0 to 40, five late decodes, then 40's.
const { Controller } = await import(`${process.argv[2]}/client/view/controller.js`);
const frame = (i) => ({ frameIndex: i, info: { pixels: new Uint16Array(6).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 5, exact: true, stamps: { cacheRead: 1 } } });
const painted = [];
const meta = { frameCount: 64, width: 3, height: 2, window: { center: [3], width: [6] } };
const c = new Controller({ meta, decode: 1, size: { width: 2, height: 3, dpr: 1 }, emit: () => {}, paint: (f) => (painted.push(f), {}) });
c.client = { requestFrame: () => new Promise(() => {}), cancel: () => Promise.resolve(), fill: () => {} };
const wants = [];
c.store.downloader = { want: (m) => wants.push(m.join()) };
c.take({ ...frame(0) }); await c.repaint(); painted.length = 0;
for (let i = 1; i <= 40; i++) c.show(i);
for (const i of [3, 9, 17, 26, 33, 40]) c.take(frame(i));
await c.repaint();
console.log(JSON.stringify({ wants: wants.length, lastWant: wants.at(-1), painted: [...c.store.keys()].filter((k) => painted.includes(c.store.get(k))), held: [...c.store.keys()].sort((a, b) => a - b), budget: "memoryWindow(meta)" }));
