// Runs docs/video-containers/evidence/element-colour-match.md §1 in headless Chromium and Firefox.
// node colour.mjs FORMS OUT [rounds] [browsers]; FORMS is colour.py's OUT. Captures land in OUT/raw, rows in OUT/<browser>.jsonl.
import { createServer } from "node:http";
import { readFile, writeFile, appendFile, mkdir } from "node:fs/promises";
import { join, extname, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { order } from "../order.mjs";
import { deviceLog, wallNow } from "./device_log.mjs";

const { chromium, firefox, _android } = createRequire(import.meta.url)("playwright");
const [forms, out, rounds = "2", which = "chromium,firefox"] = process.argv.slice(2);
const root = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const sets = (process.env.SETS ?? "uscine_crc1,usrgb_crc,usrgb_apollo").split(",");
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".mp4": "video/mp4" };
const raw = join(out, "raw");

const server = createServer(async (req, res) => {
  const path = decodeURIComponent(req.url.split("?")[0]);
  // The painter's SharedArrayBuffer needs a cross-origin isolated page.
  const headers = { "cross-origin-opener-policy": "same-origin", "cross-origin-embedder-policy": "require-corp" };
  try {
    if (req.method === "POST" && path.startsWith("/put/")) {
      const chunks = [];
      for await (const c of req) chunks.push(c);
      const file = join(raw, req.headers["x-prefix"] ?? "", path.slice(5));
      await mkdir(dirname(file), { recursive: true });
      await writeFile(file, Buffer.concat(chunks));
      return res.writeHead(204, headers).end();
    }
    const file = path.startsWith("/data/") ? join(forms, path.slice(6)) : join(root, path);
    const body = await readFile(file);
    res.writeHead(200, { ...headers, "content-type": types[extname(file)] ?? "application/octet-stream" }).end(body);
  } catch (e) {
    res.writeHead(404, headers).end(String(e));
  }
}).listen(Number(process.env.PORT ?? 0));
const base = `http://127.0.0.1:${server.address().port}`;

const codecs = (form) => (form.endsWith("-444") ? "av01.1.08M.08" : "av01.0.08M.08");

async function open(browser) {
  const page = await (browser.newPage ? browser.newPage() : browser.pages()[0]);
  await page.goto(`${base}/lab/element/colour.html`);
  await page.waitForFunction(() => window.ready);
  return page;
}

await mkdir(out, { recursive: true });
// android: Chrome on the one phone adb sees, through Playwright's experimental Android driver; colour.sh phone sets PORT and adb reverse.
const engines = { chromium, firefox, android: { launch: async () => (await _android.devices())[0].launchBrowser() } };
for (const name of which.split(",")) {
  const stopLog = name === "android" ? deviceLog(join(out, "logcat.txt")) : null;
  const browser = await engines[name].launch(name === "chromium" ? { args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] } : {});
  browser.version ??= () => "android chrome";
  for (const set of sets) {
    const meta = JSON.parse(await readFile(join(forms, set, "set.json"), "utf8"));
    if (name === "chromium") {
      const display = meta.grey
        ? { photometric: "MONOCHROME2", rescale: { slope: 1, intercept: 0 }, voi: JSON.parse(process.env[`VOI_${set}`] ?? '{"center":127,"width":256,"function":"LINEAR"}') }
        : { photometric: "RGB" };
      const page = await open(browser);
      const r = await page.evaluate(([s, m, d]) => window.painted(s, m, { ...d, invert: false, view: { fit: false, zoom: 1, panX: 0, panY: 0, rotate: 0, flipH: false, flipV: false } }), [set, meta, display]);
      await appendFile(join(out, "painted.jsonl"), JSON.stringify({ set, display, ...r }) + "\n");
      await page.close();
    }
    for (let round = 0; round < Number(rounds); round++) {
      for (const form of order(meta.forms, round)) {
        const page = await open(browser);
        const tag = `${name}/r${round}/${set}/${form}`;
        const wallStart = await wallNow(page);
        let rows, error = null;
        try {
          rows = await page.evaluate(([s, f, m, c, t]) => window.element(s, f, m, c, t), [set, form, meta, codecs(form), tag]);
        } catch (e) {
          error = e.message.split("\n")[0];
        }
        const row = { browser: name, version: browser.version(), round, set, form, wallStart, wallEnd: await wallNow(page), error, rows };
        await appendFile(join(out, `${name}.jsonl`), JSON.stringify(row) + "\n");
        console.log(name, round, set, form, error ?? `${rows.length} frames, frame capture: ${rows[0]?.frame}`);
        await page.close();
      }
    }
  }
  await browser.close();
  await stopLog?.();
}
server.close();
