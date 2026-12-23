// The view's bundle with its exact series' frames appended as entries N..2N−1; the page keeps the view's metadata.
// docs/client/evidence/one-downloader-design.md §2, *One bundle*; lab/one-bundle/README.md
//
//   node lab/one-bundle/one-bundle.mjs DIR VIEW_ID OUT_ID [--pack target/release/pack-series]
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { readBundle } from "../devices/sbnd.js";

const argv = process.argv.slice(2);
const [DIR, VIEW, OUT] = argv;
const pack = argv.includes("--pack") ? argv[argv.indexOf("--pack") + 1] : "target/release/pack-series";
if (!OUT) throw new Error("usage: one-bundle.mjs DIR VIEW_ID OUT_ID [--pack PATH]");

const bundle = (id) => {
  const b = readFileSync(path.join(DIR, `${id}.sbnd`));
  return readBundle(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
};
const page = JSON.parse(readFileSync(path.join(DIR, `${VIEW}.metadata.json`), "utf8"));
const view = bundle(VIEW), exact = bundle(page.exactSeries);
const N = page.frameCount;
if (view.frames.length !== N || exact.frames.length !== N) throw new Error(`${VIEW}: ${view.frames.length} view and ${exact.frames.length} exact entries, not ${N} each`);

const dir = mkdtempSync(path.join(tmpdir(), "one-bundle-"));
[...view.frames, ...exact.frames].forEach((f, i) => writeFileSync(path.join(dir, `${String(i).padStart(3, "0")}.av1`), f));
// The bundle's own metadata is never read by the server; frameCount is its entry count, for pack-series.
writeFileSync(path.join(dir, "metadata.json"), JSON.stringify({ ...view.meta, frameCount: 2 * N, exactFrom: N }));
execFileSync(pack, ["--metadata", path.join(dir, "metadata.json"), "--frames", dir, "--output", path.join(DIR, `${OUT}.sbnd`)], { stdio: "ignore" });
rmSync(dir, { recursive: true });
console.log(`${OUT}: ${N} view entries, ${N} exact from ${N}; ${view.frames.reduce((a, f) => a + f.length, 0)} + ${exact.frames.reduce((a, f) => a + f.length, 0)} B`);
