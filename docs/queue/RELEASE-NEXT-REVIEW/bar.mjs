// The bar and the picture as a visitor meets them by default: every bar control's box, on screen or not; a screenshot.
//   NODE_PATH=$(npm root -g) node bar.mjs URL VIEW_ID LABEL OUTDIR
import { createRequire } from "node:module";
const [URL0, VIEW, LABEL, OUT] = process.argv.slice(2);
const pw = createRequire(import.meta.url)("playwright");
const b = await pw.chromium.launch({ args: ["--enable-unsafe-swiftshader"] });
for (const [name, opts] of [["desktop", { viewport: { width: 1366, height: 768 } }], ["phone", pw.devices["Pixel 7"]], ["small-phone", pw.devices["iPhone SE"]]]) {
  if (name === "small-phone") opts.defaultBrowserType = undefined;
  const ctx = await b.newContext(opts);
  const t = await ctx.newPage();
  await t.goto(`${URL0}?series=${VIEW}${process.env.EXTRA ?? ""}`);
  await t.waitForFunction(() => !document.getElementById("quality").hidden, null, { timeout: 60000 });
  await t.waitForTimeout(2500);
  const boxes = await t.evaluate(() => [...document.querySelectorAll("#bar > *, #slice, #quality, #ask")].filter((e) => !e.hidden).map((e) => {
    const r = e.getBoundingClientRect();
    return `${e.id || e.tagName}:${Math.round(r.left)}-${Math.round(r.right)}x${Math.round(r.top)}-${Math.round(r.bottom)}${r.right > innerWidth + 0.5 || r.bottom > innerHeight + 0.5 ? "(OFF)" : ""}`;
  }));
  const vw = await t.evaluate(() => `${innerWidth}x${innerHeight}`);
  console.log(`${LABEL} ${name} ${vw}: ${boxes.join(" ")}`);
  await t.screenshot({ path: `${OUT}/${LABEL}-${name}.png` });
  await ctx.close();
}
await b.close();
