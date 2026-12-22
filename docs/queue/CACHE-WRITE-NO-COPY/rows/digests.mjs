// The series' metadata with each frame's XXH3-64 over its PGM samples, two bytes little-endian: docs/FIXTURES.md §Frame digests.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";

const [dir, n] = [process.argv[2], Number(process.argv[3])];
globalThis.fetch = async (u) => new Response(readFileSync(String(u).replace(/^file:\/\//, "")));
const { hasher } = await import("/home/user/wt-pacs/client/decode/xxh3.js");
const h = await hasher();
const digests = [];
for (let i = 0; i < n; i++) {
  const pgm = readFileSync(`${dir}/${String(i).padStart(3, "0")}.pgm`);
  let at = 0;
  for (let fields = 0; fields < 4; at++) if (/\s/.test(String.fromCharCode(pgm[at])) && !/\s/.test(String.fromCharCode(pgm[at - 1]))) fields++;
  const be = pgm.subarray(at);
  const le = Buffer.alloc(be.length);
  for (let k = 0; k < be.length; k += 2) [le[k], le[k + 1]] = [be[k + 1], be[k]];
  digests.push(h.init().update(le).digest("hex"));
}
console.log(JSON.stringify({ frameCount: n, codec: "htj2k", photometric: "MONOCHROME2", modality: "CT", width: 512, height: 512, bitsStored: 12,
  window: { center: [2048], width: [4096], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: digests } }));
