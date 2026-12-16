const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch();
  const sizes = [[320, 760], [360, 740], [390, 760], [412, 915], [430, 760], [740, 360], [915, 412], [1280, 800]];
  let bad = 0;
  for (const [w, h] of sizes) {
    const touch = w < 1000;
    const p = await (await b.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch })).newPage();
    await p.goto("http://127.0.0.1:8799/client/viewer/index.html?series=x");
    await p.waitForTimeout(800);
    await p.evaluate((t) => { if (t) document.body.classList.add("tap"); document.getElementById("bar").classList.add("shown"); }, touch);
    await p.addStyleTag({ content: "#list, #lossless, #finger, #sending, #full { display: inline-flex !important; }" });
    const r = await p.evaluate(() => {
      const bar = document.getElementById("bar").getBoundingClientRect();
      const e = document.getElementById("credit"), c = e.getBoundingClientRect();
      const kids = [...document.getElementById("bar").children].filter((k) => getComputedStyle(k).display !== "none");
      const off = kids.filter((k) => { const q = k.getBoundingClientRect(); return q.left < 0 || q.right > innerWidth + 0.5 || q.top < bar.top - 0.5 || q.bottom > innerHeight + 0.5; }).map((k) => k.id);
      const hit = document.elementFromPoint(c.left + c.width / 2, c.top + c.height / 2);
      return { off, w: Math.round(c.width), h: Math.round(c.height), visible: c.width > 0 && e.contains(hit), text: e.textContent };
    });
    const ok = !r.off.length && r.visible && (!touch || (r.w >= 40 && r.h >= 40));
    if (!ok) bad++;
    console.log(`${w}x${h} ${ok ? "ok" : "BAD"} credit ${r.w}x${r.h} visible=${r.visible} off=[${r.off}]`);
    await p.screenshot({ path: `/tmp/claude-0/chk/${w}x${h}.png` });
  }
  const l = await (await b.newContext()).newPage();
  await l.goto("http://127.0.0.1:8799/client/viewer/list.html");
  console.log("list:", await l.$eval("#credit a", (a) => a.href));
  await b.close(); process.exit(bad ? 1 : 0);
})();
