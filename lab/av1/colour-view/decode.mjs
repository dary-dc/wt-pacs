// Decode time a frame of forms a and b in headless Chromium and Firefox, WebCodecs, software, interleaved:
// each round runs every (browser, form, set) cell once, the order rotated by one a round. lab/av1/colour-view/protocol.md.
//
//   PLAYWRIGHT_BROWSERS_PATH=... NODE_PATH=/opt/node-tools/node_modules node decode.mjs WORK ROWS.jsonl ROUNDS SET...
//   WORK holds forms.py's SET-FORM-q8-g1.ivf
import { createRequire } from "node:module";
import { readFileSync, appendFileSync } from "node:fs";
import { createServer } from "node:http";

const { chromium, firefox } = createRequire(import.meta.url)("playwright");

const [work, rows, rounds, ...sets] = process.argv.slice(2);
const WARM = 5;
const CODEC = { a: "av01.0.08M.08", b: "av01.1.08H.08" };

function temporalUnits(path) {
  const data = readFileSync(path);
  const units = [];
  for (let at = 32; at < data.length; ) {
    const n = data.readUInt32LE(at);
    units.push(data.subarray(at + 12, at + 12 + n).toString("base64"));
    at += 12 + n;
  }
  return { width: data.readUInt16LE(12), height: data.readUInt16LE(14), units };
}

async function cell(page, form, clip, passes) {
  return page.evaluate(async ({ codec, clip, passes }) => {
    const bytes = (b64) => Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
    const config = { codec, codedWidth: clip.width, codedHeight: clip.height, hardwareAcceleration: "prefer-software" };
    const support = await VideoDecoder.isConfigSupported(config).catch((e) => ({ supported: false, error: String(e) }));
    const claimed = Boolean(support.supported);  // tried even when false: an engine's claim and its decoder can differ
    let failed, format, outAt;
    const decoder = new VideoDecoder({
      output: (f) => { outAt = performance.now(); format = f.format; f.close(); },
      error: (e) => { failed = String(e); },
    });
    try { decoder.configure(config); } catch (e) { return { refused: String(e), claimed }; }
    const times = [];
    for (let p = 0; p < passes; p++) {
      for (const unit of clip.units) {
        const chunk = new EncodedVideoChunk({ type: "key", timestamp: 0, data: bytes(unit) });
        outAt = undefined;
        const t0 = performance.now();
        decoder.decode(chunk);
        await decoder.flush().catch((e) => (failed ??= String(e)));
        if (failed || outAt === undefined) return { refused: failed ?? "no frame out", claimed };
        times.push(outAt - t0);
      }
    }
    decoder.close();
    return { times, format, claimed };
  }, { codec: CODEC[form], clip, passes });
}

const server = createServer((_, res) => res.end("<!doctype html><title>decode</title>")).listen(0, "localhost");
await new Promise((r) => server.once("listening", r));
const page_url = `http://localhost:${server.address().port}/`;  // WebCodecs needs a secure context
const browsers = { chromium: await chromium.launch(), firefox: await firefox.launch() };
const pages = {};
for (const [name, b] of Object.entries(browsers)) {
  pages[name] = await b.newPage();
  await pages[name].goto(page_url);
}
const cells = [];
for (const browser of Object.keys(browsers))
  for (const form of ["a", "b"]) for (const set of sets) cells.push({ browser, form, set });
const clips = Object.fromEntries(cells.map(({ form, set }) => [`${set}-${form}`, temporalUnits(`${work}/${set}-${form}-q8-g1.ivf`)]));

for (let r = 0; r < Number(rounds); r++) {
  const order = cells.map((_, i) => cells[(i + r) % cells.length]);
  for (const { browser, form, set } of order) {
    const clip = clips[`${set}-${form}`];
    const passes = Math.ceil((WARM + clip.units.length) / clip.units.length);
    const res = await cell(pages[browser], form, clip, passes);
    const row = { round: r, browser, version: browsers[browser].version(), form, set, w: clip.width, h: clip.height };
    if (res.refused) appendFileSync(rows, JSON.stringify({ ...row, claimed: res.claimed, refused: res.refused }) + "\n");
    else res.times.slice(WARM).forEach((ms, i) => appendFileSync(rows, JSON.stringify({ ...row, claimed: res.claimed, i, ms, format: res.format }) + "\n"));
    console.error(r, browser, form, set, res.refused ?? res.times.length);
  }
}
for (const b of Object.values(browsers)) await b.close();
server.close();
