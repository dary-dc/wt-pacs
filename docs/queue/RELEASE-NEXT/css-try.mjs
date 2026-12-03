import { createRequire } from "node:module";
const pw = createRequire(import.meta.url)("playwright");
const b = await pw.chromium.launch();
for (const [name, dev] of [["phone", pw.devices["Pixel 7"]], ["desktop", { viewport: { width: 1280, height: 800 } }]]) {
  for (const css of ["", "#counts { flex: 0 1 auto; min-width: 0; overflow: hidden; } #status { flex-shrink: 1000; }"]) {
    const ctx = await b.newContext(dev); const t = await ctx.newPage();
    await t.goto("http://127.0.0.1:8765/?series=dbts_b1-q8-g1&strip=1");
    await t.waitForFunction(() => / of \d+$/.test(document.getElementById("strip").title), null, { timeout: 30000 });
    if (css) await t.addStyleTag({ content: css });
    await t.waitForTimeout(500);
    const r = await t.evaluate(() => Object.fromEntries(["counts", "status", "report", "cine"].map((id) => { const x = document.getElementById(id).getBoundingClientRect(); return [id, [Math.round(x.left), Math.round(x.right)]]; })));
    console.log(name, css ? "fix" : "now", JSON.stringify(r));
    if (css && name === "phone") { await t.screenshot({ path: "phone-fix-folded.png" }); await t.tap("#strip"); await t.waitForTimeout(500);
      const u = await t.evaluate(() => Object.fromEntries(["counts", "status", "report"].map((id) => { const x = document.getElementById(id).getBoundingClientRect(); return [id, [Math.round(x.left), Math.round(x.right), Math.round(x.top)]]; })));
      console.log("phone fix unfolded", JSON.stringify(u)); await t.screenshot({ path: "phone-fix-unfolded.png" }); }
    await ctx.close();
  }
}
await b.close();
