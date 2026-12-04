// node writer.mjs LISTJS STUDIES MODE: a sketch of §4.1's writer, not the product. Writes STUDIES/index.sums, "<id> <cksum CRC>" a line.
// MODE read: a line for every served id it read; MODE listed: only for ids a row names or a link opens (the text's "a series it listed").
// MODE zlib: as read, but the CRC from node's zlib.crc32, which is not cksum's.
import { readdirSync, readFileSync, writeFileSync, renameSync, existsSync } from "node:fs";
import { crc32 } from "node:zlib";
const [listjs, dir, mode] = process.argv.slice(2);
const { rowsOf } = await import(listjs);
const cksum = (b) => { // POSIX cksum: CRC-32 poly 0x04C11DB7, MSB first, the length appended, complemented
  let c = 0; const step = (x) => { c ^= x << 24; for (let k = 0; k < 8; k++) c = c & 0x80000000 ? (c << 1) ^ 0x04c11db7 : c << 1; c >>>= 0; };
  for (const x of b) step(x); for (let n = b.length; n; n = Math.floor(n / 256)) step(n & 255); return (~c) >>> 0;
};
const ids = readdirSync(dir).filter((f) => f.endsWith(".sbnd")).map((f) => f.slice(0, -5))
  .filter((id) => existsSync(`${dir}/${id}.metadata.json`) && /^[A-Za-z0-9_-]{1,22}$/.test(id)).sort();
const bytes = new Map(ids.map((id) => [id, readFileSync(`${dir}/${id}.metadata.json`)]));
const rows = rowsOf(ids, ids.map((id) => JSON.parse(bytes.get(id))));
const listed = new Set(rows.flatMap((r) => [r.name, ...[r.href, ...r.ways.map((w) => w.href)].filter(Boolean).map((h) => new URLSearchParams(h.slice(2)).get("series"))]));
const keep = mode === "listed" ? ids.filter((id) => listed.has(id)) : ids;
const sum = mode === "zlib" ? (b) => crc32(b) : cksum;
writeFileSync(`${dir}/.index.sums`, keep.map((id) => `${id} ${sum(bytes.get(id))}\n`).join(""));
renameSync(`${dir}/.index.sums`, `${dir}/index.sums`);
