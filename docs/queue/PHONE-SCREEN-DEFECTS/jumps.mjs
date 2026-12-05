// node jumps.mjs URL : the picture's height changes and the counts' texts from load to a full fill, at touch widths
import { createRequire } from "node:module";
const pw = createRequire("/opt/node22/lib/node_modules/")("playwright");
const url = process.argv[2];
const b = await pw.chromium.launch();
for (const [w, h] of [[320, 760], [360, 740], [412, 915]]) for (const extra of ["", "&fill=0"]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, hasTouch: true, isMobile: true });
  const p = await ctx.newPage();
  await p.addInitScript(() => {
    self.__log = [];
    const tick = () => { const v = document.getElementById("view"); const c = document.getElementById("counts");
      if (v && c) { const e = [v.clientHeight, c.textContent]; const l = self.__log.at(-1); if (!l || l[0] !== e[0] || l[1] !== e[1]) self.__log.push(e); }
      requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  });
  await p.goto(url + "?strip=1" + extra);
  await p.waitForFunction(() => /^frame \d+ of \d+/.test(document.getElementById("status").textContent));
  if (extra) { // on demand: walk the slider across the series in 60 steps
    for (let i = 1; i <= 60; i++) { await p.evaluate((v) => { const s = document.getElementById("slice"); s.value = v; s.dispatchEvent(new Event("input", { bubbles: true })); }, Math.round(i * 514 / 60)); await p.waitForTimeout(50); }
    await p.waitForTimeout(1000);
  } else await p.waitForFunction(() => /^515 ready/.test(document.getElementById("counts").title), null, { timeout: 60000 });
  const log = await p.evaluate(() => self.__log);
  const heights = log.map((e) => e[0]).filter((x, i, a) => i === 0 || x !== a[i - 1]);
  console.log(`${w}x${h}${extra}: ${log.length} states, picture heights in order ${heights.join(" → ")}; widest counts: ${log.map((e) => e[1]).sort((a, b) => b.length - a.length)[0]}`);
  await ctx.close();
}
await b.close();
