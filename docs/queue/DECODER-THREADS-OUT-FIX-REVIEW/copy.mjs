// node copy.mjs TREE — whether lab/decode-bench/copy/htj2k-copy.js's `init` still hands the glue's factory the
// `mainScriptUrlOrBlob` it passes to `instantiate`. A recorder glue stands in for the `-pthread` `copy` build.
import http from "node:http";
import { register } from "node:module";
const tree = process.argv[2];
register(`data:text/javascript,${encodeURIComponent(`export const resolve = (s, c, next) =>
  /^\\/(lab|client)\\//.test(s) ? { url: "file://${tree}" + s, shortCircuit: true } : next(s, c);`)}`);
const recorder = `var OpenJPHModule = async (o) => { globalThis.seen = o.mainScriptUrlOrBlob ?? null; return { HTJ2KDecoder: class {} }; };`;
const server = http.createServer((q, r) => r.end(q.url.endsWith(".js") ? recorder : new Uint8Array(8))).listen(0);
const base = `http://127.0.0.1:${server.address().port}`;
const realFetch = globalThis.fetch;
globalThis.fetch = (u, ...a) => realFetch(String(u).startsWith("/") ? base + u : u, ...a);
const { init } = await import(`${tree}/lab/decode-bench/copy/htj2k-copy.js`);
const glue = "/lab/.openjph-build/wasm/copy.js";
await init({ glue, wasm: "/lab/.openjph-build/wasm/copy.wasm", dir: "/lab/.openjph-build/wasm" });
console.log(`copy: mainScriptUrlOrBlob ${globalThis.seen} ${globalThis.seen === glue ? "reaches" : "dropped"}`);
server.close();
