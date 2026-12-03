// A lossy HTJ2K set's digests as the client's OpenJPH-WASM decodes it (make_lossy_bundles.py says why), into DIR/metadata.json.
//
//   node lab/devices/wasm_digests.mjs DIR
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";

globalThis.require = createRequire(import.meta.url);
globalThis.fetch = async (url) => new Response(readFileSync(String(url).replace(/^file:\/\//, "")));
const { built } = await import("../../client/decode/wasm-glue.js");
const htj2k = await import("../../client/decode/htj2k.js");
const { hasher } = await import("../../client/decode/xxh3.js");

const dir = process.argv[2];
const d = await built("openjph");
globalThis.__dirname = d.dir;
await htj2k.init(d);
const xxh3 = await hasher();
const meta = JSON.parse(readFileSync(`${dir}/metadata.json`, "utf8"));
meta.digests.frames = readdirSync(dir).filter((f) => f.endsWith(".htj2k")).sort()
  .map((f) => xxh3.init().update(new Uint8Array(htj2k.decodeFrame(new Uint8Array(readFileSync(`${dir}/${f}`))).sab)).digest());
writeFileSync(`${dir}/metadata.json`, `${JSON.stringify(meta, null, 1)}\n`);
