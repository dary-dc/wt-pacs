import { createRequire } from "node:module";
const pw = createRequire(import.meta.url)("playwright");
const [URL0, OUT] = process.argv.slice(2);
const b = await pw.chromium.launch();
for (const [name, dev] of [["320", "iPhone SE"], ["412", "Pixel 7"]]) for (const strip of [0, 1]) for (const all of [0, 1]) {
  const { defaultBrowserType, ...o } = pw.devices[dev];
  const t = await (await b.newContext({ ...o, deviceScaleFactor: 1 })).newPage();
  await t.goto(URL0 + (strip ? "?strip=1" : ""));
  await t.waitForFunction(() => /^frame/.test(document.getElementById("status").textContent));
  if (all) await t.addStyleTag({ content: "#list, #lossless, #finger, #sending { display: inline-block !important; }" });
  await t.waitForTimeout(1200);
  const boxes = await t.evaluate(() => [...document.querySelectorAll("#bar > *, #view, #strip")].filter(e => getComputedStyle(e).display !== "none").map(e => { const r = e.getBoundingClientRect(); return `${e.id}:${Math.round(r.left)}-${Math.round(r.right)}x${Math.round(r.top)}-${Math.round(r.bottom)}`; }).join(" "));
  const f = `${name}${strip ? "-strip" : ""}${all ? "-every-control" : ""}`;
  console.log(f, boxes);
  await t.screenshot({ path: `${OUT}/${f}.png` });
  if (strip && all) { await t.tap("#status"); await t.waitForTimeout(500); await t.screenshot({ path: `${OUT}/${f}-unfolded.png` }); }
}
await b.close();
