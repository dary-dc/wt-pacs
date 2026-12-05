// node metrics.mjs URL label : the live numbers' box beside the slider, the quality badge and the overlay, real and with a long line
import { createRequire } from "node:module";
const pw = createRequire("/opt/node22/lib/node_modules/")("playwright");
const [url, label] = process.argv.slice(2);
const LONG = "mean download 123.4 ms · decode 56.7 ms · paint 8.9 ms · and a line made long on purpose to see where it wraps";
const b = await pw.chromium.launch();
const out = [];
for (const [w, h, tap] of [[800, 600], [1024, 768], [1600, 900], [320, 760, 1], [360, 740, 1], [412, 915, 1], [760, 320, 1], [915, 412, 1]]) for (const long of [false, true]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, ...(tap ? { hasTouch: true, isMobile: true } : {}) });
  const p = await ctx.newPage();
  if (long) await p.addInitScript((L) => { const d = Object.getOwnPropertyDescriptor(Node.prototype, "textContent");
    Object.defineProperty(Node.prototype, "textContent", { ...d, set(v) { d.set.call(this, this.id === "metrics" ? `${v}\n${L}` : v); } }); }, LONG);
  await p.goto(url + "?metrics=1&overlay=1");
  await p.waitForFunction(() => /^frame \d+ of \d+/.test(document.getElementById("status").textContent));
  await p.waitForTimeout(1500);
  const r = await p.evaluate(() => Object.fromEntries(["metrics", "slice", "quality", "overlay", "view"].map((id) => { const e = document.getElementById(id); const b = e.getBoundingClientRect();
    return [id, e.hidden || getComputedStyle(e).display === "none" ? null : [b.left, b.top, b.right, b.bottom].map(Math.round)]; })));
  r.lines = await p.evaluate(() => { const m = document.getElementById("metrics"); return Math.round(m.clientHeight / parseFloat(getComputedStyle(m).lineHeight)); });
  const ov = (a, b) => a && b && a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
  r.over = ["slice", "quality", "overlay"].filter((k) => ov(r.metrics, r[k]));
  r.offscreen = r.metrics && (r.metrics[2] > w || r.metrics[0] < 0);
  await p.screenshot({ path: `${process.env.SHOTS}/m-${label}-${w}x${h}${long ? "-long" : ""}.png`, clip: { x: 0, y: 0, width: w, height: Math.min(h, 200) } });
  out.push({ name: `${w}x${h}${tap ? " touch" : ""}${long ? " long" : ""}`, metrics: r.metrics, lines: r.lines, over: r.over, offscreen: r.offscreen });
  await ctx.close();
}
for (const r of out) console.log(label, r.name.padEnd(22), JSON.stringify(r.metrics), "lines", r.lines, "over", r.over.join(",") || "none", r.offscreen ? "OFF SCREEN" : "");
await b.close();
