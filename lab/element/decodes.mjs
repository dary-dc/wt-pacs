// Counts decodes a move (docs/video-containers/evidence/element-step.md §3) in headless Chromium and Firefox.
// node decodes.mjs CLIPS OUT [rounds] [browsers] [--mutate] [--played] [--cdp URL]; --mutate serves the G 8 clip as G 1;
// --played plays 0.2 s before the moves (§4.2);
// --cdp drives a running Chromium (a phone's, over adb's DevTools socket) and serves on PORT for its adb reverse.
import { createServer } from "node:http";
import { readFile, appendFile, mkdir } from "node:fs/promises";
import { join, extname, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { order } from "../order.mjs";

const { chromium, firefox } = createRequire(import.meta.url)("playwright");
const argv = process.argv.slice(2);
const cdp = argv.includes("--cdp") ? argv.splice(argv.indexOf("--cdp"), 2)[1] : null;
const args = argv.filter((a) => !["--mutate", "--played"].includes(a));
const mutate = argv.includes("--mutate");
const played = argv.includes("--played");
const [clips, out, rounds = "2", which = cdp ? "chromium" : "chromium,firefox"] = args;
const here = dirname(fileURLToPath(import.meta.url));
const types = { ".html": "text/html", ".mp4": "video/mp4", ".mjs": "text/javascript" };

const server = createServer(async (req, res) => {
  let name = req.url.split("?")[0].slice(1);
  if (mutate && name === "g1.mp4") name = "g8.mp4";
  try {
    const body = await readFile(name.endsWith(".mp4") ? join(clips, name) : join(here, name));
    res.writeHead(200, { "content-type": types[extname(name)] ?? "application/octet-stream" }).end(body);
  } catch {
    res.writeHead(404).end();
  }
}).listen(Number(process.env.PORT ?? 0));
const base = `http://${cdp ? "localhost" : "127.0.0.1"}:${server.address().port}`;

// The decode events between two page marks; a trace's timestamps share one clock across processes.
function decodesPerMove(trace) {
  const events = JSON.parse(trace).traceEvents;
  const marks = events.filter((e) => e.cat.includes("blink.user_timing") && /^move \d+$/.test(e.name))
    .map((e) => ({ i: Number(e.name.slice(5)), ts: e.ts })).sort((a, b) => a.ts - b.ts);
  const decodes = events.filter((e) => e.name === "VideoDecoderStream::Decode" && (e.ph === "b" || e.ph === "B"))
    .map((e) => ({ ts: e.ts, us: Number(/timestamp=(-?\d+)/.exec(e.args?.decoder_buffer ?? "")?.[1] ?? NaN) }));
  return marks.slice(0, -1).map((m, j) => decodes.filter((d) => d.ts >= m.ts && d.ts < marks[j + 1].ts).map((d) => d.us));
}

await mkdir(out, { recursive: true });
const engines = { chromium, firefox };
for (const name of which.split(",")) {
  const browser = cdp ? await chromium.connectOverCDP(cdp) : await engines[name].launch();
  const open = () => (cdp ? browser.contexts()[0].newPage() : browser.newPage());
  for (let round = 0; round < Number(rounds); round++) {
    for (const g of order([1, 8, 16], round)) {
      const page = await open();
      await page.goto(`${base}/decodes.html${played ? "?played" : ""}`);
      await page.waitForFunction(() => window.ready);
      if (name === "chromium") await browser.startTracing(page, { categories: ["media", "blink.user_timing"] });
      const result = await page.evaluate((clip) => window.runOpen(clip), `g${g}.mp4`);
      if (name === "chromium") {
        const per = decodesPerMove((await browser.stopTracing()).toString());
        result.moves.forEach((m, j) => { m.traced = per[j] ?? null; });
      }
      const row = { browser: name, version: browser.version(), round, g, mutate, cdp: Boolean(cdp), ...result };
      await appendFile(join(out, `${name}${mutate ? "-mutant" : ""}.jsonl`), JSON.stringify(row) + "\n");
      const sum = result.moves.reduce((s, m) => s + m.decoded, 0);
      console.log(name, round, `G${g}`, `moves ${result.moves.length}`, `decoded ${sum}`,
                  name === "chromium" ? `traced ${result.moves.reduce((s, m) => s + (m.traced?.length ?? 0), 0)}` : "");
      await page.close();
    }
  }
  await browser.close(); // over --cdp this disconnects: the browser and its other tabs stay
}
server.closeAllConnections(); // a browser left running keeps its sockets open
server.close();
