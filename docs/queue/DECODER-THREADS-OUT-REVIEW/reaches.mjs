// node reaches.mjs TREE — whether a threaded lab build's descriptor, built as lab/downloader-cost/page.js (`lab:cb2`)
// and lab/av1/decode/memory/page.js (`openjph: "cb2"`) build it, reaches the glue's factory with `mainScriptUrlOrBlob`,
// the script a -pthread build starts its helpers from. A recorder glue stands in for the build: behaviour, no build run.
import http from "node:http";
const tree = process.argv[2];
const glue = `var OpenJPHModule = async (o) => { globalThis.seen = o.mainScriptUrlOrBlob ?? null; return { HTJ2KDecoder: class {} }; };`;
const server = http.createServer((q, r) => r.end(q.url.endsWith(".js") ? glue : new Uint8Array(8))).listen(0);
const base = `http://127.0.0.1:${server.address().port}`;
const htj2k = await import(`${tree}/client/decode/htj2k.js`);
const descriptors = {
  "downloader-cost lab:cb2": ((n) => ({ glue: `${base}/lab/.openjph-build/wasm/${n}.js`, wasm: `${base}/lab/.openjph-build/wasm/${n}.wasm`, dir: `${base}/lab/.openjph-build/wasm` }))("cb2"),
  "memory openjph cb2": (([dir, name]) => ({ glue: `${dir}/${name}.js`, wasm: `${dir}/${name}.wasm`, dir }))([`${base}/lab/.openjph-build/wasm`, "cb2"]),
};
for (const [arm, d] of Object.entries(descriptors)) {
  globalThis.seen = undefined;
  await htj2k.init(d);
  console.log(`${arm}: mainScriptUrlOrBlob ${globalThis.seen === d.glue ? "= its glue" : `missing (${globalThis.seen})`}`);
}
server.close();
