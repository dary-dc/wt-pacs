/**
 * Whether an AV1 view's first group and the next keyframe decode on the client's WebCodecs route in headless Chromium:
 * each of those frames through client/decode/av1.js, on `av1-webcodecs`, at the metadata's size. Exit 0 if every one
 * does, 1 naming the first that does not. scripts/demo-series.sh runs it for a view over AV1 level 5.
 *
 *   NODE_PATH=$(npm root -g) node scripts/av1-webcodecs-check.mjs DIR    DIR/NNN.av1 and DIR/metadata.json, as the ingest writes them
 */
import { createServer } from "node:http";
import { readdir, readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const DIR = path.resolve(process.argv[2] ?? "");
const isolated = { "Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "require-corp" };
const meta = JSON.parse(await readFile(path.join(DIR, "metadata.json"), "utf8"));
const g = meta.lossy?.g ?? 1;
const names = (await readdir(DIR)).filter((f) => f.endsWith(".av1")).sort().slice(0, g + 1);

const host = createServer(async (req, res) => {
  const url = new URL(req.url, "http://x").pathname;
  if (url === "/") return res.writeHead(200, { ...isolated, "Content-Type": "text/html" }).end("<!doctype html>");
  const file = url.startsWith("/client/") ? path.join(ROOT, url) : url.startsWith("/frames/") ? path.join(DIR, path.basename(url)) : null;
  const body = file && (await readFile(file).catch(() => null));
  if (!body) return res.writeHead(404, isolated).end();
  res.writeHead(200, { ...isolated, "Content-Type": url.endsWith(".js") ? "text/javascript" : "application/octet-stream" }).end(body);
});
await new Promise((r) => host.listen(0, "127.0.0.1", r));

const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
let failed = names.length ? 0 : 1;
try {
  const page = await browser.newPage();
  await page.goto(`http://127.0.0.1:${host.address().port}/`);
  const got = await page.evaluate(async ({ names, g }) => {
    const av1 = await import("/client/decode/av1.js");
    await av1.init({ groupLength: g });
    const out = [];
    for (const [i, name] of names.entries()) {
      const bytes = new Uint8Array(await (await fetch(`/frames/${name}`)).arrayBuffer());
      try {
        const r = await av1.decodeFrame(bytes, { key: i % g === 0, index: i, gen: 0 });
        out.push({ route: r.route, width: r.info.width, height: r.info.height });
      } catch (e) {
        out.push({ error: e.message });
      }
    }
    return out;
  }, { names, g });
  for (const [i, r] of got.entries()) {
    const ok = r.route === "av1-webcodecs" && r.width === meta.width && r.height === meta.height;
    if (!ok) failed++;
    console.log(`${ok ? "ok  " : "FAIL"} ${names[i]}: ${r.error ?? `${r.route}, ${r.width}×${r.height}`}`);
  }
} finally {
  await browser.close();
  host.close();
}
console.log(failed ? `${DIR}: not decoded through WebCodecs` : `${DIR}: ${names.length} frames through WebCodecs, G ${g}`);
process.exit(failed ? 1 : 0);
