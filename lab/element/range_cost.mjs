// Runs docs/video-containers/evidence/element-colour-match.md §6 in headless browsers.
// node range_cost.mjs FORMS OUT [rounds] [browsers]; FORMS is the OUT of range.py and ramp.py. Rows land in OUT/<browser>.jsonl.
// ACCEL=prefer-hardware,prefer-software runs each WebCodecs cell under each hint (the phone); unset, the browser's default.
// The phone: adb reverse tcp:8723 tcp:8723, then PORT=8723 ACCEL=prefer-hardware,prefer-software node range_cost.mjs FORMS OUT 4 android;
// it writes OUT/logcat.txt, and load_decoders.py OUT names each load's decoder.
import { createServer } from "node:http";
import { readFile, appendFile, mkdir } from "node:fs/promises";
import { join, extname, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { order } from "../order.mjs";
import { deviceLog, wallNow } from "./device_log.mjs";

const { chromium, firefox, _android } = createRequire(import.meta.url)("playwright");
const [forms, out, rounds = "6", which = "chromium,firefox"] = process.argv.slice(2);
const root = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const types = { ".html": "text/html", ".mjs": "text/javascript", ".json": "application/json" };
const REPS = 4;

// Cross-origin isolated, so both engines' timers are fine-grained.
const server = createServer(async (req, res) => {
  const path = decodeURIComponent(req.url.split("?")[0]);
  const headers = { "cross-origin-opener-policy": "same-origin", "cross-origin-embedder-policy": "require-corp" };
  try {
    const file = path.startsWith("/data/") ? join(forms, path.slice(6)) : join(root, path);
    const body = await readFile(file);
    res.writeHead(200, { ...headers, "content-type": types[extname(file)] ?? "application/octet-stream" }).end(body);
  } catch (e) {
    res.writeHead(404, headers).end(String(e));
  }
}).listen(Number(process.env.PORT ?? 0));
const base = `http://127.0.0.1:${server.address().port}`;

// The A/A pair: 8-bit full twice under two names, each cell a fresh page.
const UNITS = { "y8-full": "y8-full-desc-nocolr", "y8-full-again": "y8-full-desc-nocolr", "y8-limited": "y8-limited-desc-nocolr",
  "y10-limited": "y10-limited-desc-nocolr" };
const accels = (process.env.ACCEL ?? "").split(",");
const costCells = Object.keys(UNITS).flatMap((unit) => accels.map((accel) => `${unit} ${accel}`));
const rampCells = ["y8-full-desc", "y8-limited-desc", "y10-limited-desc"].flatMap((form) =>
  [`${form} element`, ...["planes", "draw", "rgba"].flatMap((path) => accels.map((accel) => `${form} ${path} ${accel}`))]);

await mkdir(out, { recursive: true });
const engines = { chromium, firefox, android: { launch: async () => (await _android.devices())[0].launchBrowser() } };
for (const name of which.split(",")) {
  const stopLog = name === "android" ? deviceLog(join(out, "logcat.txt")) : null;
  const browser = await engines[name].launch();
  browser.version ??= () => "android chrome";
  const open = async () => {
    const page = await (browser.newPage ? browser.newPage() : browser.pages()[0]);
    await page.goto(`${base}/lab/element/range_cost.html`);
    await page.waitForFunction(() => window.ready);
    return page;
  };
  const write = (row) => appendFile(join(out, `${name}.jsonl`), JSON.stringify({ browser: name, version: browser.version(), ...row }) + "\n");
  let prev = null;
  for (let round = 0; round < Number(rounds); round++) {
    for (const cell of order(costCells, round)) {
      const [unit, accel = ""] = cell.split(" ");
      const page = await open();
      const wallStart = await wallNow(page);
      await page.evaluate(([f, a]) => window.cost(f, 1, a || undefined), [UNITS[unit], accel]);
      const row = await page.evaluate(([f, r, a]) => window.cost(f, r, a || undefined).catch((e) => ({ error: String(e) })),
        [UNITS[unit], REPS, accel]);
      await write({ kind: "cost", round, unit, accel, prev, wallStart, wallEnd: await wallNow(page), ...row });
      console.log(name, round, unit, accel, row.error ?? JSON.stringify(row.rows?.[0]));
      prev = unit;
      await page.close();
    }
  }
  for (let round = 0; round < 2; round++) {
    for (const cell of order(rampCells, round)) {
      const [form, path, accel = ""] = cell.split(" ");
      const page = await open();
      const wallStart = await wallNow(page);
      const row = await page.evaluate(([f, p, a]) => window.ramp(f, p, a || undefined), [form, path, accel]);
      await write({ kind: "ramp", round, wallStart, wallEnd: await wallNow(page), ...row });
      console.log(name, "ramp", round, form, path, accel, row.error ?? `off ${row.off.length} distinct ${row.distinct}`);
      await page.close();
    }
  }
  await browser.close();
  await stopLog?.();
}
server.close();
