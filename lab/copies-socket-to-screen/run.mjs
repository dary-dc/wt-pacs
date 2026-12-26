// The bench on a fresh headless Chromium, the repository served cross-origin isolated on loopback; rows to stdout.
//   node run.mjs SERIES.sbnd [METADATA.json]      ROUNDS=5 SEED=1 MUTANT=upload-offset|copy-shifted
import { createServer } from "node:http";
import { readFileSync, statSync } from "node:fs";
import { extname, join, resolve } from "node:path";
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");

const ROOT = resolve(import.meta.dirname, "../..");
const [sbnd, metadata] = process.argv.slice(2).map((p) => resolve(p));
const TYPES = { ".js": "text/javascript", ".mjs": "text/javascript", ".html": "text/html", ".wasm": "application/wasm", ".json": "application/json" };
const served = { "/series.sbnd": sbnd, "/series.json": metadata };

const server = createServer((req, res) => {
  const path = new URL(req.url, "http://x").pathname;
  const file = served[path] ?? join(ROOT, path);
  if (!file || !file.startsWith(ROOT) && !Object.values(served).includes(file) || !statSync(file, { throwIfNoEntry: false })?.isFile()) {
    res.writeHead(404).end();
    return;
  }
  res.writeHead(200, {
    "content-type": TYPES[extname(file)] ?? "application/octet-stream",
    "cross-origin-opener-policy": "same-origin",
    "cross-origin-embedder-policy": "require-corp",
  });
  res.end(readFileSync(file));
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));

const browser = await chromium.launch({ args: ["--enable-unsafe-swiftshader", "--use-angle=swiftshader"] });
const page = await browser.newPage();
const q = new URLSearchParams({ bundle: "/series.sbnd", rounds: process.env.ROUNDS ?? "5", seed: process.env.SEED ?? "1" });
if (metadata) q.set("metadata", "/series.json");
if (process.env.MUTANT) q.set("mutant", process.env.MUTANT);
await page.goto(`http://127.0.0.1:${server.address().port}/lab/copies-socket-to-screen/index.html?${q}`);
let done = false;
let seen = 0;
while (!done) {
  await page.waitForTimeout(500);
  const rows = await page.evaluate((from) => globalThis.__rows.slice(from), seen);
  seen += rows.length;
  for (const r of rows) {
    process.stdout.write(JSON.stringify({ ...r, browser: browser.version() }) + "\n");
    if (r.kind === "end" || r.kind === "error") done = true;
  }
}
await browser.close();
server.close();
