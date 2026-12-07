/**
 * element-step's cell S on each ultrasound 4:2:0 cell, headless Chromium: each round a fresh browser, the sets in a
 * Williams row and a set's cells, with its base twice (the A/A), in that round's row; one page an open. README.md §Timed.
 *
 *   NODE_PATH=$(npm root -g) node lab/av1/qg-modality/element.mjs --streams lab/.av1-work/qg/streams --out rows.jsonl
 *     [--rounds 8] [--first-round 0]
 */
import { createServer } from "node:http";
import { appendFileSync, readFileSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { join, extname, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { order } from "../../order.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const STREAMS = arg("--streams", "lab/.av1-work/qg/streams");
const OUT = arg("--out", "element.jsonl");
const ROUNDS = Number(arg("--rounds", 8));
const FIRST = Number(arg("--first-round", 0));
const here = dirname(fileURLToPath(import.meta.url));
const types = { ".html": "text/html", ".mp4": "video/mp4" };

const index = JSON.parse(readFileSync(join(STREAMS, "streams.json"), "utf8"));
const clips = Object.entries(index).filter(([, s]) => s.layout === "420");
const sets = [...new Set(clips.map(([, s]) => s.set))];

const server = createServer(async (req, res) => {
  const name = req.url.split("?")[0].slice(1);
  try {
    const body = await readFile(name.endsWith(".mp4") ? join(STREAMS, name) : join(here, name));
    res.writeHead(200, { "content-type": types[extname(name)] ?? "application/octet-stream" }).end(body);
  } catch {
    res.writeHead(404).end();
  }
}).listen(0);
const base = `http://127.0.0.1:${server.address().port}`;

for (let round = FIRST; round < FIRST + ROUNDS; round++) {
  const browser = await chromium.launch();
  for (const set of order(sets, round)) {
    const units = clips.filter(([, s]) => s.set === set).map(([tag, s]) => ({ tag, s }));
    units.push({ tag: `${set}-q8-g8-420`, s: index[`${set}-q8-g8-420`], aa: true });
    for (const u of order(units, round)) {
      const page = await browser.newPage();
      await page.goto(`${base}/element.html`);
      await page.waitForFunction(() => window.ready);
      const first = round % 2 ? "TM" : "T0";
      const r = await page.evaluate(([c, n, f]) => window.runOpen(c, n, f), [`${u.tag}.mp4`, u.s.sizes.length, first]);
      appendFileSync(OUT, JSON.stringify({ round, set, cell: u.tag, aa: !!u.aa, q: u.s.q, g: u.s.g, first,
        version: browser.version(), ...r }) + "\n");
      await page.close();
    }
  }
  await browser.close();
  console.error(`round ${round} done`);
}
server.close();
process.exit(0);
