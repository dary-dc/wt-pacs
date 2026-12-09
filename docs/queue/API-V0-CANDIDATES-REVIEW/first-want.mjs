const root = process.argv[2];
const { Controller, wantFrom, memoryWindow } = await import(root + "/client/view/controller.js");
const shapes = {
  plain: { meta: { frameCount: 6, width: 4, height: 4, bitsStored: 12 }, fillMode: true, keepAhead: false },
  "fill=0": { meta: { frameCount: 6, width: 4, height: 4, bitsStored: 12 }, fillMode: false, keepAhead: false },
  "window=v0": { meta: { frameCount: 6, width: 4, height: 4, bitsStored: 12 }, fillMode: true, keepAhead: true },
  level: { meta: { frameCount: 6, width: 4, height: 4, bitsStored: 12, resolutionPreview: { level: 1 } }, fillMode: true, keepAhead: false },
  "group g=3": { meta: { frameCount: 6, width: 4, height: 4, bitsStored: 12, lossy: { g: 3 } }, fillMode: true, keepAhead: false },
};
for (const [k, s] of Object.entries(shapes)) {
  const m = s.meta, n = m.frameCount;
  const page = !s.keepAhead ? wantFrom(0, n, s.fillMode, memoryWindow(m), m.lossy?.g) : undefined;
  const c = new Controller({ meta: m, fillMode: s.fillMode, keepAhead: s.keepAhead, size: { width: 1, height: 1, dpr: 1 }, emit() {}, paint: async () => ({}) });
  const ctl = c.store.want(c.want(), c.decodeFirst);
  console.log(k.padEnd(10), "page", JSON.stringify(page ?? []), "controller", JSON.stringify(ctl), JSON.stringify(page ?? []) === JSON.stringify(ctl) ? "same" : "DIFFERS");
}
