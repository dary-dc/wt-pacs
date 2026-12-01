import { readFileSync } from "node:fs";
const pic = () => ({ width: 1, height: 1, bits: 8, planes: [{ heap: Uint8Array.of(7), offset: 0, stride: 1 }] });
const stubs = { "./av1-webcodecs.js": { init: async () => {}, probe: async () => true, picture: async () => pic() },
                "./av1-dav1d.js": { init: async () => {}, picture: () => pic() } };
globalThis.VideoDecoder = class {};
const units = Array.from({ length: 20 }, (_, i) => {
  const f = new Uint8Array(readFileSync(`/home/user/rel/client/contract/av1/g8x20/${String(i).padStart(3, "0")}.av1`));
  const o = new Uint8Array(20 + f.length); o.set([1, 8, 8]); const v = new DataView(o.buffer);
  v.setUint32(12, 1, true); v.setUint32(16, f.length, true); o.set(f, 20); return o; });
const mods = {};
for (const a of ["parent", "fix"]) { mods[a] = await import(`./${a}/av1.js`); await mods[a].init({}, async (p) => stubs[p]); }
const FRAMES = 20000;
const once = async (a) => { const m = mods[a]; const t = performance.now();
  for (let k = 0; k < FRAMES; k++) { const i = k % 20; await m.decodeFrame(units[i], { key: i % 8 === 0, gen: 0, index: i }); }
  return (performance.now() - t) * 1000 / FRAMES; };
for (const a of ["parent", "fix"]) await once(a); // warm-up, uncounted
const rows = [];
for (let r = 0; r < 12; r++) for (const a of (r % 2 ? ["fix", "parent", "parent", "fix"] : ["parent", "fix", "fix", "parent"])) rows.push({ r, a, us: await once(a) });
const med = (x) => { const s = [...x].sort((p, q) => p - q); return (s[(s.length - 1) >> 1] + s[s.length >> 1]) / 2; };
const by = (a) => rows.filter((x) => x.a === a).map((x) => x.us);
const ratios = [...Array(12).keys()].map((r) => { const f = rows.filter((x) => x.r === r); const m = (a) => f.filter((x) => x.a === a).reduce((s, x) => s + x.us, 0) / 2; return m("fix") / m("parent"); });
console.log(JSON.stringify(rows));
console.log(`parent median ${med(by("parent")).toFixed(3)} us/frame [${Math.min(...by("parent")).toFixed(3)}-${Math.max(...by("parent")).toFixed(3)}]`);
console.log(`fix    median ${med(by("fix")).toFixed(3)} us/frame [${Math.min(...by("fix")).toFixed(3)}-${Math.max(...by("fix")).toFixed(3)}]`);
console.log(`fix/parent per-round median ${med(ratios).toFixed(3)} [${Math.min(...ratios).toFixed(3)}-${Math.max(...ratios).toFixed(3)}], fix faster in ${ratios.filter((x) => x < 1).length} of 12`);
