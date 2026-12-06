// node lab/devices/static_bench_dry.mjs DIR — make_static_bench.sh's DIR served as a static host would serve it, the page
// run in headless Chromium, once as built and once with ?mutate=1. Exits 0 when every claim holds. lab/devices/README.md §Cell 1 from static HTTPS
import { readFileSync, statSync } from "node:fs";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { extname, join, normalize } from "node:path";
import { together } from "./static-bench-plan.mjs";

const dir = process.argv[2];
if (!dir) throw new Error("usage: node lab/devices/static_bench_dry.mjs DIR");
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".wasm": "application/wasm", ".json": "application/json" };

const server = createServer((req, res) => {
  const path = join(dir, normalize(decodeURIComponent(new URL(req.url, "http://x").pathname)));
  if (!path.startsWith(dir) || !statSync(path, { throwIfNoEntry: false })?.isFile()) return res.writeHead(404).end();
  res.writeHead(200, {
    "Content-Type": TYPES[extname(path)] ?? "application/octet-stream",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Embedder-Policy": "require-corp",
  }).end(readFileSync(path));
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const base = `http://127.0.0.1:${server.address().port}/lab/devices/static-bench.html?run=1&reps=1`;

const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
async function page(extra) {
  const p = await browser.newPage();
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  await p.goto(base + extra);
  await p.waitForFunction(() => globalThis.staticBench, null, { timeout: 600_000, polling: 500 });
  const r = await p.evaluate(() => globalThis.staticBench);
  await p.close();
  return { ...r, errors };
}

let failed = 0;
const check = (ok, claim) => {
  console.log(`${ok ? "PASS" : "FAIL"} ${claim}`);
  failed += ok ? 0 : 1;
};

const r = await page("");
const results = r.rows.flatMap((row) => row.results);
check(r.warmup.map((row) => row.arm).join() === "htj2k-1,view-1" && r.warmup.every((row) => row.results.every((x) => !x.failure)) && Math.max(...r.warmup.map((row) => row.at)) < Math.min(...r.rows.map((row) => row.at)), "the warm-up decodes each codec once before the first timed arm, outside the rows");
check(!r.failure && r.errors.length === 0 && r.rows.length === 14, `14 arms run, nothing stopped (${r.failure ?? r.errors[0] ?? `${r.rows.length} arms`})`);
check(results.every((x) => !x.failure && x.effectiveMs > 0), `every set decoded and timed (${results.find((x) => x.failure)?.failure ?? "all"})`);
const exact = (codec, want) => results.filter((x) => x.codec === codec).every((x) => x.frames.length === r.bundles[codec].frames && x.frames.every((f) => f.exact === want && f.ms > 0));
// The synthetic view carries no reconstruction digests, so its frames are unchecked, in the product as here.
check(exact("htj2k", true) && exact("view", "unchecked"), "every HTJ2K frame exact by its digest, every view frame unchecked, each timed");
const groups = (x) => Math.ceil(x.frames.length / (x.codec === "view" ? r.bundles.view.groupLength : 1));
const spread = results.filter((x) => new Set(x.frames.map((f) => f.decoder)).size !== Math.min(x.decoders, groups(x)));
check(spread.length === 0, `each set's frames spread over its decoders, as many as it has groups (${spread.map((x) => `${x.codec}-${x.decoders}`).join(", ") || "all"})`);
const splits = r.rows.filter((row) => row.arm.startsWith("split-"));
check(splits.length === 2 && splits.every((row) => row.results.map((x) => x.codec).join() === "view,htj2k"
  && Math.max(...row.results.map((x) => x.t0)) < Math.min(...row.results.map((x) => x.t0 + x.spanMs))), "each split arm's two sets decode at once");
check(r.device.hardwareConcurrency > 0 && Object.keys(r.device).join() === "userAgent,model,platformVersion,browsers,hardwareConcurrency,deviceMemory", "the device line holds the model and versions, nothing more");
// A synthetic set decodes in milliseconds, so one can end before the other's first frame: a rate it lacks is named, never guessed.
const lacks = (k, name) => splits.filter((row) => row.arm === `split-${k}`).every((row) => together(row)[name.startsWith("view") ? "view" : "htj2k"].frames === 0);
const read = Object.entries(r.reading.splits).filter(([k, s]) => s.verdict || s.missing.every((n) => n.endsWith("together") && lacks(k, n)));
check(Object.values(r.reading.codecs).every((c) => [1, 2, 3, 4].every((d) => c.effectiveMs[d] > 0)) && read.length === 2 && r.reading.failed === 0,
  `the reading has every count, and each split a verdict or the together rate its rows lack (${JSON.stringify(r.reading.splits)})`);

const m = await page("&mutate=1");
const htj2k = m.rows.flatMap((row) => row.results).filter((x) => x.codec === "htj2k");
check(!m.failure && htj2k.length === 8 && htj2k.every((x) => x.failure), `?mutate=1: every HTJ2K set fails (${htj2k.filter((x) => !x.failure).length} did not)`);

await browser.close();
server.close();
console.log(failed ? `${failed} claim(s) failed` : "every claim holds");
process.exit(failed ? 1 : 0);
