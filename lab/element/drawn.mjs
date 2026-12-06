// Runs drawn.html on drawn_clips.py's ramps in headless Chromium, software decode, WebGPU on SwiftShader.
// node drawn.mjs CLIPS OUT [--mutate]: one JSON row a path and frame in OUT/drawn.jsonl, a summary on stdout.
// --mutate shifts every read level by one, so each path must read no frame exact.
import { createServer } from "node:http";
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { join, extname, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");
const [clips, out, flag] = process.argv.slice(2);
const here = dirname(fileURLToPath(import.meta.url));
const types = { ".html": "text/html", ".mp4": "video/mp4", ".ivf": "application/octet-stream" };
const PATHS = ["planes", "canvas8", "canvas16f", "webgl8", "webgl16f", "webgl32f", "webgpuExternal", "webgpuCopy"];

const server = createServer(async (req, res) => {
  const name = req.url.split("?")[0].slice(1);
  try {
    const body = await readFile(name.endsWith(".html") ? join(here, name) : join(clips, name));
    res.writeHead(200, { "content-type": types[extname(name)] ?? "application/octet-stream" }).end(body);
  } catch {
    res.writeHead(404).end();
  }
}).listen(0);

const browser = await chromium.launch({ args: ["--enable-unsafe-webgpu", "--use-webgpu-adapter=swiftshader", "--enable-features=Vulkan"] });
const page = await browser.newPage();
if (process.env.VERBOSE) page.on("console", (m) => console.error("page:", m.text()));
await page.goto(`http://127.0.0.1:${server.address().port}/drawn.html`);
await page.waitForFunction(() => window.ready);
if (flag === "--mutate") await page.evaluate(() => { const s = window.Math.round; window.Math.round = (v) => s(v) + 1; });
const rows = [];
for (const [stem, depth] of [["r8_420", 8], ["r8_400", 8], ["r10_420", 10], ["r10_400", 10]]) {
  const got = await page.evaluate(([s, d, p]) => window.runClip(s, d, p), [stem, depth, PATHS]);
  rows.push(...got.map((r) => ({ clip: stem, ...r })));
  rows.push({ clip: stem, hold: await page.evaluate(([s, d]) => window.runHold(s, d, 32), [stem, depth]) });
}
await mkdir(out, { recursive: true });
await writeFile(join(out, flag === "--mutate" ? "drawn-mutated.jsonl" : "drawn.jsonl"), rows.map((r) => JSON.stringify({ browser: browser.version(), ...r })).join("\n") + "\n");
for (const r of rows) {
  if (r.hold) { console.log(r.clip, "held", JSON.stringify(r.hold)); continue; }
  if (r.k !== 0) continue;
  console.log([r.clip, r.source, r.path, r.format ?? "", r.error ?? r.skipped ?? `distinct ${r.distinct}/${r.of} exact ${r.exact} exact@8 ${r.exactAt8} worst@8 ${r.worstAt8}`].join("  "));
}
const summary = {};
for (const r of rows.filter((r) => r.of)) {
  const key = `${r.clip} ${r.source} ${r.path}`;
  const s = (summary[key] ??= { frames: 0, exactFrames: 0, exactAt8Frames: 0, minDistinct: Infinity });
  s.frames++;
  s.exactFrames += r.exact === r.of;
  s.exactAt8Frames += r.exactAt8 === r.of;
  s.minDistinct = Math.min(s.minDistinct, r.distinct);
}
for (const [k, s] of Object.entries(summary)) console.log("summary", k, JSON.stringify(s));
await browser.close();
server.close();
