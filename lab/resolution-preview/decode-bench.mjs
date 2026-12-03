/**
 * A whole frame's decode, the branch's htj2k.js and build against its parent's, interleaved (ABBA, each round every
 * frame once a side): the default path's cost of decodeLevel(0) in place of decode(). client/README.md §Deliveries
 *
 *   node lab/resolution-preview/decode-bench.mjs PARENT_DIR FRAMES_DIR [--rounds 10]
 *     PARENT_DIR holds the parent's htj2k.js (beside its frame-buffer.js and wasm-glue.js) and openjph/ build
 */
import { readdirSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

const [PARENT, FRAMES] = process.argv.slice(2);
const rounds = Number(process.argv.includes("--rounds") ? process.argv[process.argv.indexOf("--rounds") + 1] : 10);
globalThis.require = createRequire(import.meta.url);
globalThis.fetch = async (url) => new Response(readFileSync(url));
const side = async (module, dir) => {
  globalThis.__dirname = dir;
  const m = await import(module);
  await m.init({ glue: `${dir}/openjph.js`, wasm: `${dir}/openjph.wasm`, dir });
  return m;
};
const branch = await side(fileURLToPath(new URL("../../client/decode/htj2k.js", import.meta.url)), fileURLToPath(new URL("../../client/decode/wasm/built/openjph", import.meta.url)));
const parent = await side(path.resolve(PARENT, "htj2k.js"), path.resolve(PARENT, "openjph"));
const frames = readdirSync(FRAMES).filter((f) => f.endsWith(".htj2k")).sort().slice(0, 10).map((f) => new Uint8Array(readFileSync(path.join(FRAMES, f))));
const ms = { parent: [], branch: [] };
const time = (name, m) => {
  for (const f of frames) {
    const t0 = performance.now();
    m.decodeFrame(f);
    ms[name].push(performance.now() - t0);
  }
};
time("parent", parent);
time("branch", branch);
ms.parent.length = ms.branch.length = 0;
for (let r = 0; r < rounds; r++) for (const name of r % 2 ? ["branch", "parent", "parent", "branch"] : ["parent", "branch", "branch", "parent"]) time(name, name === "parent" ? parent : branch);
const median = (a) => [...a].sort((x, y) => x - y)[a.length >> 1];
const ratios = ms.branch.map((b, k) => b / ms.parent[k]);
console.log(JSON.stringify({ frames: frames.length, rounds, decodes: ms.parent.length, parentMedianMs: median(ms.parent), branchMedianMs: median(ms.branch), ratioMedian: median(ratios),
  ratioIQR: [ratios.sort((x, y) => x - y)[ratios.length >> 2], ratios[(3 * ratios.length) >> 2]] }));
