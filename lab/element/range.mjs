// Runs docs/video-containers/evidence/element-colour-match.md §5 in headless browsers.
// node range.mjs FORMS OUT [rounds] [browsers]; FORMS is range.py's OUT/uscine_crc1. Rows land in OUT/<browser>.jsonl.
// ACCEL=prefer-hardware,prefer-software runs each WebCodecs cell under each hint (the phone); unset, the browser's default.
// The phone: adb reverse tcp:8723 tcp:8723, then PORT=8723 ACCEL=prefer-hardware,prefer-software node range.mjs FORMS OUT 2 android;
// it writes OUT/logcat.txt, and load_decoders.py OUT names each load's decoder.
import { createServer } from "node:http";
import { readFile, appendFile, mkdir } from "node:fs/promises";
import { join, extname, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { order } from "../order.mjs";
import { deviceLog, wallNow } from "./device_log.mjs";

const { chromium, firefox, webkit, _android } = createRequire(import.meta.url)("playwright");
const [forms, out, rounds = "2", which = "chromium,firefox"] = process.argv.slice(2);
const root = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".mp4": "video/mp4", ".json": "application/json" };

const server = createServer(async (req, res) => {
  const path = decodeURIComponent(req.url.split("?")[0]);
  try {
    const file = path.startsWith("/data/") ? join(forms, path.slice(6)) : join(root, path);
    const body = await readFile(file);
    res.writeHead(200, { "content-type": types[extname(file)] ?? "application/octet-stream" }).end(body);
  } catch (e) {
    res.writeHead(404).end(String(e));
  }
}).listen(Number(process.env.PORT ?? 0));
const base = `http://127.0.0.1:${server.address().port}`;

const meta = JSON.parse(await readFile(join(forms, "set.json"), "utf8"));
// The WebCodecs cells: the stream alone where the form has no colr box, the config's colorSpace standing for it where it has one.
// The screen cell: what the compositor shows, which a read back through a canvas may not (Firefox before 157, bug 2057759).
async function screen(page, form) {
  await page.evaluate(([f]) => window.show(f, 5), [form]);
  const png = await page.locator("#v").screenshot();
  return { form, path: "screen", ...(await page.evaluate(([b]) => window.scoreShot(b, 5), [[...png]])) };
}

const accels = (process.env.ACCEL ?? "").split(",");
const cells = Object.keys(meta.forms).flatMap((form) => [`${form} element`,
  `${form} screen`, ...accels.map((accel) => `${form} ${meta.forms[form].colr === null ? "webcodecs" : "webcodecs-colorspace"} ${accel}`)]);

await mkdir(out, { recursive: true });
const engines = { chromium, firefox, webkit, android: { launch: async () => (await _android.devices())[0].launchBrowser() } };
for (const name of which.split(",")) {
  const stopLog = name === "android" ? deviceLog(join(out, "logcat.txt")) : null;
  const browser = await engines[name].launch();
  browser.version ??= () => "android chrome";
  for (let round = 0; round < Number(rounds); round++) {
    for (const cell of order(cells, round)) {
      const [form, path, accel = ""] = cell.split(" ");
      const page = await (browser.newPage ? browser.newPage() : browser.pages()[0]);
      await page.goto(`${base}/lab/element/range.html`);
      await page.waitForFunction(() => window.ready);
      const wallStart = await wallNow(page);
      const row = path === "screen" ? await screen(page, form) : await page.evaluate(([f, p, a]) => window.run(f, p, a || undefined), [form, path, accel]);
      await appendFile(join(out, `${name}.jsonl`), JSON.stringify({ browser: name, version: browser.version(), round, wallStart, wallEnd: await wallNow(page), ...row }) + "\n");
      console.log(name, round, form, path, accel, row.error ?? `max ${row.max} mean ${row.mean} medians ${JSON.stringify(row.medians)}`);
      await page.close();
    }
  }
  await browser.close();
  await stopLog?.();
}
server.close();
