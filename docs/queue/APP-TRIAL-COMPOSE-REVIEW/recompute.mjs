// Recompute each kept paint from the bundle: product WASM decode, XXH3 against the metadata, paintReference against the kept .rgba and the screen crop.
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { createRequire } from "node:module";
globalThis.require = createRequire(import.meta.url);
globalThis.__dirname = "/tmp";
const [repo, bundle, metaFile, ...outs] = process.argv.slice(2);
globalThis.fetch = async (u) => { const b = fs.readFileSync(u instanceof URL ? u.pathname : String(u)); return { arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), text: async () => b.toString(), json: async () => JSON.parse(b) }; };
const { built } = await import(`${repo}/client/decode/wasm-glue.js`);
const ht = await import(`${repo}/client/decode/htj2k.js`);
const { hasher } = await import(`${repo}/client/decode/xxh3.js`);
const { paintReference } = await import(`${repo}/client/paint/reference.js`);
await ht.init(await built("openjph"));
const h = await hasher();
const b = fs.readFileSync(bundle);
const n = b.readUInt32LE(12);
const table = [...Array(n)].map((_, k) => ({ off: Number(b.readBigUInt64LE(16 + 12 * k)), len: b.readUInt32LE(24 + 12 * k) }));
const meta = JSON.parse(fs.readFileSync(metaFile));
const dig = (u8) => String(h.init().update(u8).digest("hex"));
const decoded = {};
for (const i of [0, 28, 38]) {
  const d = ht.decodeFrame(new Uint8Array(b.buffer, b.byteOffset + table[i].off, table[i].len));
  decoded[i] = new Uint16Array(d.pixels);
  console.log(`frame ${i}: digest ${dig(new Uint8Array(d.pixels)) === meta.digests.frames[i] ? "matches" : "DIFFERS"}`);
}
function png(file) {
  const buf = fs.readFileSync(file); let at = 8, w, hgt, type; const idat = [];
  while (at < buf.length) { const len = buf.readUInt32BE(at), kind = buf.toString("latin1", at + 4, at + 8), d = buf.subarray(at + 8, at + 8 + len);
    if (kind === "IHDR") [w, hgt, type] = [d.readUInt32BE(0), d.readUInt32BE(4), d[9]]; if (kind === "IDAT") idat.push(d); at += 12 + len; }
  const bpp = type === 6 ? 4 : 3, raw = zlib.inflateSync(Buffer.concat(idat)), st = w * bpp, rows = Buffer.alloc(hgt * st);
  for (let y = 0; y < hgt; y++) { const f = raw[y * (st + 1)]; for (let x = 0; x < st; x++) { const v = raw[y * (st + 1) + 1 + x];
    const a = x >= bpp ? rows[y * st + x - bpp] : 0, u = y ? rows[(y - 1) * st + x] : 0, c = x >= bpp && y ? rows[(y - 1) * st + x - bpp] : 0, p = a + u - c;
    const pa = Math.abs(p - a), pb = Math.abs(p - u), pc = Math.abs(p - c);
    rows[y * st + x] = (v + [0, a, u, (a + u) >> 1, pa <= pb && pa <= pc ? a : pb <= pc ? u : c][f]) & 255; } }
  return { w, hgt, bpp, rows };
}
const cmp = (a, r) => { let c = 0, wst = 0; for (let k = 0; k < r.length; k++) { const d = Math.abs(a[k] - r[k]); if (d) c++; if (d > wst) wst = d; } return a.length === r.length ? `${c} differ, max ${wst}` : `length ${a.length} vs ${r.length}`; };
for (const out of outs) for (const v of fs.readdirSync(out).filter((d) => /^\d-(plain|change)$/.test(d)).sort()) {
  const dir = path.join(out, v), rows = JSON.parse(fs.readFileSync(path.join(dir, v.split("-")[1] + ".json")));
  const line = [];
  for (const [name, i] of [["first", 0], ["jump", 28], ["scroll", 38]]) {
    const display = rows.paints.find((p) => p.i === i && p.display)?.display;
    const ref = paintReference({ width: meta.width, height: meta.height, bits: meta.bitsStored, components: 1, signed: false, samples: decoded[i] }, display, rows.side, rows.side, 1);
    const samples = fs.readFileSync(path.join(dir, `${name}.samples`));
    line.push(`${name}: samples ${dig(samples) === meta.digests.frames[i] ? "ok" : "BAD"}, paint ${cmp(fs.readFileSync(path.join(dir, `${name}.rgba`)), ref)}`);
    if (name === "scroll" && fs.existsSync(path.join(dir, "screen.png")) && rows.view) {
      const s = png(path.join(dir, "screen.png")), side = rows.side, crop = Buffer.alloc(side * side * 4);
      for (let r = 0; r < side; r++) for (let x = 0; x < side; x++) for (let c = 0; c < 4; c++) crop[(r * side + x) * 4 + c] = c < 3 ? s.rows[(rows.view.y + r) * s.w * s.bpp + (rows.view.x + x) * s.bpp + c] : s.bpp === 4 ? s.rows[(rows.view.y + r) * s.w * s.bpp + (rows.view.x + x) * s.bpp + 3] : 255;
      line.push(`screen ${s.w}x${s.hgt} at ${rows.view.x},${rows.view.y}: ${cmp(crop, ref)}`);
    }
  }
  console.log(out.split("/").slice(-1)[0], v, line.join("; "));
}
