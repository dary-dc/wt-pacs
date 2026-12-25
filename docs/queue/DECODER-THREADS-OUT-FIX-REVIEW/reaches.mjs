// node reaches.mjs TREE — whether lab/downloader-cost/page.js's `labDecoder` and lab/av1/decode/memory/page.js's
// `variant` (their own source, cut from TREE's pages) give the glue's factory `mainScriptUrlOrBlob` = the build's glue,
// through TREE's client/decode/htj2k.js. A recorder glue stands in for the -pthread build: behaviour, no build run.
import http from "node:http";
import { readFileSync } from "node:fs";
import { register } from "node:module";
const tree = process.argv[2];
register(`data:text/javascript,${encodeURIComponent(`export const resolve = (s, c, next) =>
  /^\\/(lab|client)\\//.test(s) ? { url: "file://${tree}" + s, shortCircuit: true } : next(s, c);`)}`);
const recorder = `var OpenJPHModule = async (o) => { globalThis.seen = o.mainScriptUrlOrBlob ?? null; return { HTJ2KDecoder: class {} }; };`;
const server = http.createServer((q, r) => r.end(q.url.endsWith(".js") ? recorder : new Uint8Array(8))).listen(0);
const base = `http://127.0.0.1:${server.address().port}`;
const realFetch = globalThis.fetch;
globalThis.fetch = (u, ...a) => realFetch(String(u).startsWith("/") ? base + u : u, ...a);
const { threadedGlue } = await import(`${tree}/lab/decode-threads/loader.js`);
const htj2k = await import(`${tree}/client/decode/htj2k.js`);
const cut = (file, re) => readFileSync(`${tree}/${file}`, "utf8").match(re)[0];
const labDecoder = new Function("threadedGlue", `${cut("lab/downloader-cost/page.js", /const labDecoder = .*;/)}\nreturn labDecoder;`)(threadedGlue);
const memory = cut("lab/av1/decode/memory/page.js", /function variant\(entry\) \{[\s\S]*?\n\}\n/);
const OPENJPH = cut("lab/av1/decode/memory/page.js", /const OPENJPH = .*;/);
const variant = new Function("threadedGlue", "VARIANT", `${OPENJPH}\nconst DAV1D = "", MUTATE = null;\n${memory}\nreturn variant;`);
const arms = {
  "downloader-cost lab:cb2": ["/lab/.openjph-build/wasm/cb2.js", labDecoder("cb2")],
  "memory openjph cb2": ["/lab/.openjph-build/wasm/cb2.js", variant(threadedGlue, "cb2")({ variants: { cb2: { codec: "htj2k", openjph: "cb2" } } }).decoder],
  "memory htj2k4 (unthreaded, own glue)": [null, variant(threadedGlue, "htj2k4")({}).decoder],
};
let bad = 0;
for (const [arm, [want, d]] of Object.entries(arms)) {
  globalThis.seen = undefined;
  await htj2k.init(d);
  const ok = globalThis.seen === want;
  bad += !ok;
  console.log(`${arm}: mainScriptUrlOrBlob ${globalThis.seen} ${ok ? "ok" : `FAIL, want ${want}`}`);
}
server.close();
process.exit(bad ? 1 : 0);
