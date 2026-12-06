// Runs cell S and cell L of docs/video-containers/evidence/element-step.md §1 in headless Chromium and Firefox.
// node step.mjs CLIPS OUT [rounds] [browsers]; Firefox needs PLAYWRIGHT_BROWSERS_PATH holding Playwright's Firefox.
import { createServer } from "node:http";
import { readFile, appendFile, mkdir } from "node:fs/promises";
import { join, extname, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { order } from "../order.mjs";

const { chromium, firefox } = createRequire(import.meta.url)("playwright");
const [clips, out, rounds = "6", which = "chromium,firefox"] = process.argv.slice(2);
const here = dirname(fileURLToPath(import.meta.url));
const types = { ".html": "text/html", ".mp4": "video/mp4", ".mjs": "text/javascript" };

const server = createServer(async (req, res) => {
  const name = req.url.split("?")[0].slice(1);
  try {
    const body = await readFile(name.endsWith(".mp4") ? join(clips, name) : join(here, name));
    res.writeHead(200, { "content-type": types[extname(name)] ?? "application/octet-stream" }).end(body);
  } catch {
    res.writeHead(404).end();
  }
}).listen(0);
const base = `http://127.0.0.1:${server.address().port}`;

await mkdir(out, { recursive: true });
const engines = { chromium, firefox };
for (const name of which.split(",")) {
  const browser = await engines[name].launch();
  for (let round = 0; round < Number(rounds); round++) {
    for (const g of order([1, 8, 16], round)) {
      const page = await browser.newPage();
      await page.goto(`${base}/step.html`);
      await page.waitForFunction(() => window.ready);
      const first = round % 2 ? "TM" : "T0";
      const result = await page.evaluate(([clip, f]) => window.runOpen(clip, f), [`g${g}.mp4`, first]);
      const row = { browser: name, version: browser.version(), round, g, first, ...result };
      await appendFile(join(out, `${name}.jsonl`), JSON.stringify(row) + "\n");
      const wrong = result.moves.filter((m) => m.read !== m.asked).length;
      console.log(name, round, `G${g}`, first, `wrong or unread ${wrong}/${result.moves.length}`,
                  `loop frames ${result.loop.frames.length} dropped ${result.loop.dropped}/${result.loop.total}`);
      await page.close();
    }
  }
  await browser.close();
}
server.close();
