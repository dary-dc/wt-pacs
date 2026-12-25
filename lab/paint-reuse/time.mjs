// The painter's time a switch (a new frame, the same size, format and window), before and after the kept table and
// textures, arms interleaved in one browser: docs/client/evidence/paint-reuse.md.
//   NODE_PATH=$(npm root -g) node lab/paint-reuse/time.mjs [--before REV] [--rounds 15] [--switches 10] [--out rows.jsonl]
import fs from "node:fs";
import path from "node:path";
import { execFileSync, spawn } from "node:child_process";
import { createRequire } from "node:module";
import { order } from "../order.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = path.resolve(import.meta.dirname, "../..");
const arg = (k, d) => (process.argv.includes(k) ? process.argv[process.argv.indexOf(k) + 1] : d);
const BEFORE = arg("--before", "55da266aa");
const ROUNDS = Number(arg("--rounds", 15));
const SWITCHES = Number(arg("--switches", 10));
const OUT = arg("--out");
const ISOLATED = { "Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "require-corp", "Cross-Origin-Resource-Policy": "same-origin" };
const SHAPES = [
  { shape: "1142x1785 12-bit", width: 1142, height: 1785, bits: 12, center: 1600, span: 3200 },
  { shape: "2560x3328 10-bit", width: 2560, height: 3328, bits: 10, center: 512, span: 1024 },
];

const server = spawn("python3", ["server/dev-server.py", "--port", "0"], { cwd: ROOT, stdio: ["ignore", "pipe", "ignore"] });
process.on("exit", () => server.kill());
const port = await new Promise((resolve) => {
  let out = "";
  server.stdout.on("data", (d) => { out += d; const m = /port=(\d+)/.exec(out); if (m) resolve(m[1]); });
});
const browser = await chromium.launch({
  headless: true, executablePath: process.env.CHROME_PATH,
  args: ["--no-sandbox", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
});

async function arm(name, worker) {
  const context = await browser.newContext({ deviceScaleFactor: 1, viewport: { width: 1024, height: 768 } });
  if (worker) await context.route("**/client/paint/paint-worker.js", (r) => r.fulfill({ body: worker, contentType: "text/javascript", headers: ISOLATED }));
  const page = await context.newPage();
  page.on("pageerror", (e) => console.error(`${name}: ${e.message}`));
  await page.goto(`http://127.0.0.1:${port}/client/paint/check.html`);
  await page.waitForFunction(() => globalThis.ready);
  await page.evaluate(async (shapes) => {
    const { Painter } = await import(new URL("/lab/painter/painter.js", location.href));
    const canvas = document.createElement("canvas");
    canvas.style.width = "1024px";
    canvas.style.height = "768px";
    document.body.append(canvas);
    const painter = new Painter(canvas, { settle: "read" });
    await painter.renderer;
    // Two frames a shape, a gradient each and the second shifted, so every switch uploads other samples.
    const frames = Object.fromEntries(shapes.map((s) => [s.shape, [0, 1].map((k) => {
      const pixels = new SharedArrayBuffer(s.width * s.height * 2);
      const v = new Uint16Array(pixels);
      for (let i = 0; i < v.length; i++) v[i] = (i + k * 97) % (1 << s.bits);
      return { pixels, width: s.width, height: s.height, bits: s.bits, components: 1, signed: false };
    })]));
    let k = 0;
    globalThis.switches = async (shape, n) => {
      const s = shapes.find((x) => x.shape === shape);
      const display = { photometric: "MONOCHROME2", voi: { center: s.center, width: s.span, function: "LINEAR" }, view: { fit: true } };
      const ms = [];
      for (let i = 0; i < n; i++) ms.push((await painter.paint(frames[shape][k++ % 2], display)).ms);
      return ms;
    };
  }, SHAPES);
  return { name, page, context };
}

const arms = [
  await arm("before", execFileSync("git", ["show", `${BEFORE}:client/paint/paint-worker.js`], { cwd: ROOT, encoding: "utf8" })),
  await arm("after", null),
];
const cells = arms.flatMap((a) => SHAPES.map((s) => ({ a, s })));
for (const c of cells) await c.a.page.evaluate(([sh, n]) => globalThis.switches(sh, n), [c.s.shape, 3]);
const med = (xs) => { const s = [...xs].sort((x, y) => x - y); return s.length % 2 ? s[s.length >> 1] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2; };
const rows = [];
for (let round = 0; round < ROUNDS; round++) {
  for (const { a, s } of order(cells, round)) {
    // The first paint after the other shape makes new textures in both arms: a size change, not a switch.
    await a.page.evaluate(([sh]) => globalThis.switches(sh, 1), [s.shape]);
    const ms = await a.page.evaluate(([sh, n]) => globalThis.switches(sh, n), [s.shape, SWITCHES]);
    const row = { round, arm: a.name, shape: s.shape, before: BEFORE, ms };
    rows.push(row);
    if (OUT) fs.appendFileSync(OUT, `${JSON.stringify(row)}\n`);
  }
}
const renderer = await arms[0].page.evaluate(async () => (await globalThis.check([], { w: 1, h: 1 })).renderer);
console.log(`renderer ${renderer}; ms a switch, median [min–max] over ${ROUNDS} rounds of each round's median of ${SWITCHES}`);
for (const s of SHAPES) {
  const per = Object.fromEntries(arms.map((a) => [a.name, rows.filter((r) => r.arm === a.name && r.shape === s.shape).map((r) => med(r.ms))]));
  const span = (xs) => `${med(xs).toFixed(2)} [${Math.min(...xs).toFixed(2)}–${Math.max(...xs).toFixed(2)}]`;
  const diff = per.after.map((x, i) => x - per.before[i]);
  console.log(`${s.shape.padEnd(18)} before ${span(per.before)}  after ${span(per.after)}  after − before, paired by round ${span(diff)}`);
}
await browser.close();
process.exit(0);
