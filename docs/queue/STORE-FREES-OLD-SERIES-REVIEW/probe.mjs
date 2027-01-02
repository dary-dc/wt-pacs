import { readFileSync } from "node:fs"; globalThis.fetch = async (url) => new Response(readFileSync(String(url).replace(/^file:\/\//, "")));
const [{ openCache }, { standInRoot, frameFile }] = await Promise.all([import(process.argv[2] + "/cache.js"), import(process.argv[2] + "/opfs-stand-in.mjs")]);
const b = (i, n = 64) => Uint8Array.from({ length: n }, (_, k) => (i * 7 + k) & 255);
const s = (n) => ({ key: `https://h.invalid/id/${n}`, identity: `2 frames, ${n}` });
const open = (root, x) => openCache(x, { root: async () => root });
// P1: the store left exactly full by one series; a new series opens.
{ const root = standInRoot(); const a = await open(root, s("a")); await a.write(1, b(1)); await a.write(2, b(2));
  root.quota = root.used(); const c = await open(root, s("c")); await c.write(1, b(1));
  const aGone = (await frameFile(root, s("a").key, 1).catch(() => null)) === null;
  console.log(`P1 full at open: new series onDisk=${c.onDisk()} kept=${c.kept()} a freed=${aGone}`); }
// P2: 'recent' refused at open (full), then a third series: which is freed?
{ const root = standInRoot(); for (const n of ["a", "b"]) { const x = await open(root, s(n)); await x.write(1, b(1)); await x.write(2, b(2)); }
  root.quota = root.used() + 30; // room for a manifest, not for a longer 'recent'
  const c = await open(root, s("c")); root.quota = root.used() + 8; await c.write(1, b(1));
  const recent = await (await (await root.getFileHandle("recent")).getFile()).text();
  console.log(`P2 recent=${JSON.stringify(recent)} c onDisk=${c.onDisk()} kept=${c.kept()}`);
  const d = await open(root, s("d")); root.quota = root.used() + 8; await d.write(1, b(1));
  const cGone = (await frameFile(root, s("c").key, 1).catch(() => null)) === null;
  console.log(`P2 then d: d kept=${d.kept()} c (opened just before d) freed=${cGone}`); }
