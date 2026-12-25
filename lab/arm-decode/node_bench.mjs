// node node_bench.mjs PASSES DUMP FILE... — bench.cpp's contract over the product's WebAssembly: client/decode/htj2k.js's decodeFrame.
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const OJPH = fileURLToPath(new URL("../../client/decode/wasm/built/openjph", import.meta.url));
// The glue is evaluated as a classic script, which in node reaches for require, __dirname and fetch on paths.
globalThis.require = createRequire(import.meta.url);
globalThis.__dirname = OJPH;
globalThis.fetch = async (url) => new Response(readFileSync(url));

const htj2k = await import("../../client/decode/htj2k.js");
await htj2k.init({ glue: `${OJPH}/openjph.js`, wasm: `${OJPH}/openjph.wasm`, dir: OJPH });

const [passes, dump, ...files] = process.argv.slice(2);
const frames = files.map((f) => new Uint8Array(readFileSync(f)));
const lines = [];
for (let p = 0; p < Number(passes); p++) {
  for (let i = 0; i < frames.length; i++) {
    const t0 = performance.now();
    const got = htj2k.decodeFrame(frames[i]);
    const us = (performance.now() - t0) * 1000;
    lines.push(`${p}\t${i}\t${us.toFixed(1)}`);
    if (p === Number(passes) - 1) writeFileSync(`${dump}/${i}.raw`, new Uint8Array(got.pixels));
  }
}
console.log(lines.join("\n"));
