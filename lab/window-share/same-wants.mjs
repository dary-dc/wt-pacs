// The wants each build sends on a path: node same.mjs <tree> ; prints one line per want.
const tree = process.argv[2];
const { Controller } = await import(`${tree}/client/view/controller.js`);
const c = new Controller({ meta: { frameCount: 50, width: 1, height: 1, codec: "av1", lossy: { g: Number(process.argv[3]) } }, decode: Infinity, budget: 15, size: { width: 1, height: 1, dpr: 1 }, emit() {}, paint: async () => ({}) });
const out = [];
c.store.want = (order) => out.push(order.join());
const up = Array.from({ length: 24 }, (_, k) => k + 1);
for (const i of up) c.show(i);
console.log(out.join("\n"));
