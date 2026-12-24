import { spawn } from "node:child_process";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = process.argv[2];
const server = spawn("python3", ["server/dev-server.py", "--port", "0"], { cwd: ROOT, stdio: ["ignore", "pipe", "ignore"] });
process.on("exit", () => server.kill());
const port = await new Promise((res) => { let o = ""; server.stdout.on("data", (d) => { o += d; const m = /port=(\d+)/.exec(o); if (m) res(m[1]); }); });
const browser = await chromium.launch({ args: ["--no-sandbox", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage();
await page.goto(`http://127.0.0.1:${port}/client/paint/check.html`);
await page.waitForFunction(() => globalThis.ready);
for (const h of [false, true]) {
  const r = await page.evaluate(async (handOff) => {
    const { start, paint } = await import(`./paint-worker.js?${handOff}`);
    const canvas = new OffscreenCanvas(4, 4);
    start(canvas, () => {}, undefined, handOff);
    const display = { photometric: "MONOCHROME2", voi: { center: 128, width: 256, function: "LINEAR" }, view: { fit: true } };
    const px = new SharedArrayBuffer(16); new Uint8Array(px).fill(255);
    const frame = { pixels: px, width: 4, height: 4, bits: 8, components: 1, signed: false };
    await paint({ frame, same: false, display, width: 4, height: 4, dpr: 1 });
    await paint({ frame, same: true, display, width: 16, height: 8, dpr: 1 });
    const b = await createImageBitmap(canvas);
    const c = new OffscreenCanvas(b.width, b.height).getContext("2d"); c.drawImage(b, 0, 0);
    return { canvas: [canvas.width, canvas.height], bitmap: [b.width, b.height], centre: c.getImageData(b.width >> 1, b.height >> 1, 1, 1).data[0] };
  }, h);
  console.log(h ? "hand-off" : "transferred", JSON.stringify(r));
}
await browser.close(); process.exit(0);
