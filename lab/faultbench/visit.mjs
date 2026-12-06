// One visit of the product's viewer under one fault, read as a reader would see it: lab/faultbench/README.md
//   node lab/faultbench/visit.mjs '<viewer url, POSTURL where the decoder worker reports each decode of the faulted frame>' '<steps: keys, comma-separated>'
// Prints one JSON line: what the page showed once settled and after each step, and every decode of the faulted frame.
import http from "node:http";
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");
const [url, steps = ""] = process.argv.slice(2);
const SETTLE_MS = 1500;

const decodes = [];
const collector = http.createServer((req, res) => {
  let body = "";
  req.on("data", (c) => (body += c));
  req.on("end", () => {
    decodes.push({ ...JSON.parse(body), at: Date.now() - opened });
    res.writeHead(200, { "Access-Control-Allow-Origin": "*" }).end();
  });
});
await new Promise((r) => collector.listen(0, "127.0.0.1", r));
const post = `http://127.0.0.1:${collector.address().port}/`;

const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH, args: ["--enable-unsafe-swiftshader"] });
const page = await (await browser.newContext({ viewport: { width: 400, height: 400 } })).newPage();
const opened = Date.now();
// One canvas size from the first layout, whatever the bar's text, so that two pictures compare by their digest.
await page.addInitScript(() => document.addEventListener("DOMContentLoaded", () => {
  const style = document.createElement("style");
  style.textContent = "#view { position: fixed !important; inset: 0 auto auto 0 !important; width: 320px !important; height: 320px !important; }";
  document.head.append(style);
}));
await page.goto(url.replace("POSTURL", encodeURIComponent(encodeURIComponent(post))));

/** The canvas as the reader sees it: lit pixels and a digest of the grey levels, from a screenshot. */
async function read(step) {
  await page.waitForTimeout(SETTLE_MS);
  // The page's own text lies over the canvas: hidden for the shot, so the digest is the picture's alone.
  const over = "#mark, #quality, #overlay, #bar, #ask";
  await page.$$eval(over, (es) => es.forEach((e) => (e.style.visibility = "hidden")));
  const png = await page.locator("#view").screenshot();
  await page.$$eval(over, (es) => es.forEach((e) => (e.style.visibility = "")));
  const { createHash } = await import("node:crypto");
  const shot = await page.evaluate(async (b64) => {
    const img = new Image();
    img.src = `data:image/png;base64,${b64}`;
    await img.decode();
    const c = new OffscreenCanvas(img.width, img.height);
    const g = c.getContext("2d");
    g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, img.width, img.height).data;
    let lit = 0, sum = 0;
    for (let k = 0; k < d.length; k += 4) {
      lit += d[k] > 0 ? 1 : 0;
      sum += d[k];
    }
    return { lit, mean: sum / (d.length / 4) };
  }, png.toString("base64"));
  return {
    step,
    mark: await page.locator("#mark").textContent(),
    quality: (await page.locator("#quality").isHidden()) ? null : await page.locator("#quality").textContent(),
    status: await page.locator("#status").textContent(),
    ...shot,
    picture: createHash("sha256").update(png).digest("hex").slice(0, 12),
  };
}

await page.waitForFunction(() => /first picture|error/.test(document.getElementById("status").textContent), null, { timeout: 60_000 }).catch(() => {});
const reads = [await read("open")];
for (const key of steps.split(",").filter(Boolean)) {
  await page.keyboard.press(key);
  reads.push(await read(key));
}
console.log(JSON.stringify({ reads, decodes }));
await browser.close();
collector.close();
