// node js_decode.mjs TREE LIST  — LIST lines: "<name> <g> <file>..." ; decodes each series through TREE's client/decode/av1.js (dav1d route)
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
const [tree, list] = process.argv.slice(2);
const OUT = `${tree}/client/decode/wasm/built/dav1d`;
globalThis.require = createRequire(`${tree}/client/decode/av1.js`);
globalThis.__dirname = OUT;
globalThis.fetch = async (url) => new Response(readFileSync(String(url).replace(/^file:\/\//, "")));
const av1 = await import(`${tree}/client/decode/av1.js`);
const dav1d = await import(`${tree}/client/decode/av1-dav1d.js`);
for (const line of readFileSync(list, "utf8").trim().split("\n")) {
  const [name, g, ...files] = line.split(" ");
  const G = Number(g);
  await av1.init({ glue: `${OUT}/dav1d.js`, wasm: `${OUT}/dav1d.wasm`, dir: OUT, groupLength: G, refuseWebCodecs: true }, async (p) => (p === "./av1-dav1d.js" ? dav1d : import(new URL(p, `file://${tree}/client/decode/`).href)));
  for (let i = 0; i < files.length; i++) {
    const bytes = new Uint8Array(readFileSync(files[i]));
    let rec;
    try {
      const r = await av1.decodeFrame(bytes, { key: i % G === 0, index: i });
      rec = { sha: createHash("sha256").update(new Uint8Array(r.pixels)).digest("hex").slice(0, 16), info: r.info, range: r.range, route: r.route };
    } catch (e) {
      rec = { err: String(e.message).slice(0, 120) };
    }
    console.log(JSON.stringify({ name, i, ...rec }));
  }
}
