const O = await import(process.argv[2] + "/client/view/controller.js");
const N = await import(process.argv[3] + "/client/view/controller.js");
let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
let cases = 0;
for (let t = 0; t < 20000; t++) {
  const n = 1 + Math.floor(rnd() * 400), g = [1, 2, 3, 5, 8, 16][Math.floor(rnd() * 6)], c = Math.floor(rnd() * n);
  const toward = [-1, 0, 1][Math.floor(rnd() * 3)], G = Math.ceil(n / g);
  const held = new Set(); const k = Math.floor(rnd() * Math.min(G, 12));
  for (let i = 0; i < k; i++) held.add(Math.floor(rnd() * G));
  const a = O.wantOrder(c, n, g, toward, held).join(), b = N.wantOrder(c, n, g, toward, held).join();
  if (a !== b) { console.log("DIFF", { n, g, c, toward, held: [...held] }); process.exit(1); }
  cases++;
}
console.log("equal on", cases, "random cases");
// timing, interleaved old/new, n frames, toward 1, c mid
for (const n of [50_000, 200_000]) {
  const r = { old: [], new: [] };
  for (let i = 0; i < 3; i++) for (const [k, M] of (i % 2 ? [["new", N], ["old", O]] : [["old", O], ["new", N]])) {
    const s = performance.now(); M.wantOrder(n >> 1, n, 1, 1); r[k].push(performance.now() - s);
  }
  console.log(n, "old ms", r.old.map(x => x.toFixed(0)).join("/"), "new ms", r.new.map(x => x.toFixed(0)).join("/"));
}
const m = { width: 12000, height: 12000, bitsStored: 16 };
console.log("memoryWindow old", O.memoryWindow(m), "new", N.memoryWindow(m), "| 11585² 16-bit", N.memoryWindow({width:11585,height:11585,bitsStored:16}), "| no size", N.memoryWindow({bitsStored:16}), "| 0x0", O.memoryWindow({width:0,height:0,bitsStored:8}), N.memoryWindow({width:0,height:0,bitsStored:8}));
