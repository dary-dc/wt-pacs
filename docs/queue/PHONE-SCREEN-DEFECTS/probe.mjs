// node probe.mjs URL [label] : boxes of the viewer at phone and desktop sizes, ?strip=1&metrics=1&overlay=1
import { createRequire } from "node:module";
const pw = createRequire("/opt/node22/lib/node_modules/")("playwright");
const [url, label = "x", only] = process.argv.slice(2);
const phones = [[320, 760], [360, 740], [412, 915], [760, 320], [740, 360], [915, 412]];
const desks = [[800, 600], [1024, 768], [1600, 900]];
const browser = await pw.chromium.launch();
const out = [];
const ids = ["view", "bar", "counts", "strip", "metrics", "slice", "quality", "overlay", "report", "status", "number", "mark", "list", "cine"];
async function one(w, h, tap, forced, unfold) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, ...(tap ? { hasTouch: true, isMobile: true } : {}), deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  if (forced) await p.addInitScript(() => { const rc = Element.prototype.replaceChildren; Element.prototype.replaceChildren = function (...a) {
    if (this.id === "counts") a.filter((n) => n.nodeType === 1).forEach((s, i) => { s.textContent = s.textContent.replace(/^\d+/, ["999", "888", "777", "666"][i]); });
    return rc.apply(this, a); }; });
  const u = new URL(url); for (const k of ["strip", "metrics", "overlay"]) u.searchParams.set(k, "1");
  await p.goto(u.href);
  await p.waitForFunction(() => /^frame \d+ of \d+/.test(document.getElementById("status").textContent), null, { timeout: 30000 });
  await p.waitForFunction(() => /^515 ready/.test(document.getElementById("counts").title), null, { timeout: 60000 }).catch(() => {});
  if (unfold) await p.evaluate(() => document.getElementById("counts").click());
  if (tap) await p.tap("#view", { position: { x: w / 2, y: h / 3 } });
  for (let i = 0; i < 5; i++) await p.evaluate(() => new Promise(requestAnimationFrame));
  const r = await p.evaluate((ids) => Object.fromEntries(ids.map((id) => { const e = document.getElementById(id); const b = e.getBoundingClientRect(); return [id, getComputedStyle(e).display === "none" || e.hidden ? null : [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]]; })), ids);
  r.countsText = await p.evaluate(() => document.getElementById("counts").textContent);
  r.metricsText = await p.evaluate(() => document.getElementById("metrics").textContent);
  const name = `${label}-${w}x${h}${tap ? "-tap" : ""}${forced ? "-999" : ""}${unfold ? "-unfolded" : ""}`;
  await p.screenshot({ path: `${process.env.SHOTS || "."}/${name}.png` });
  out.push({ name, ...r });
  await ctx.close();
}
if (only !== "desk") for (const [w, h] of phones) for (const forced of [false, true]) for (const unfold of [false, true]) await one(w, h, true, forced, unfold);
if (only !== "phone") for (const [w, h] of desks) await one(w, h, false, false, false);
console.log(JSON.stringify(out));
await browser.close();
