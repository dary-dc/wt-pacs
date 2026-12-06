const { chromium } = require("playwright");
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
  const page = await browser.newPage();
  await page.goto(process.argv[2]);
  await page.waitForFunction(() => globalThis.__wtpacsDone, null, { timeout: 120000 });
  const t0 = Date.now();
  const cdp = await browser.newBrowserCDPSession();
  for (let k = 0; k < 10; k++) {
    const pongs = await page.evaluate(async () => {
      const bc = new BroadcastChannel("wtpacs-dispatch-1-alive"); const got = [];
      bc.onmessage = (e) => got.push(e.data.who); bc.postMessage({ ping: 999 });
      await new Promise((r) => setTimeout(r, 250)); bc.close(); return got;
    });
    const { targetInfos } = await cdp.send("Target.getTargets");
    const w = page.workers()[0];
    const runs = w ? await Promise.race([w.evaluate(() => "ran").catch((e) => "threw: " + e.message.split("\n")[0]), new Promise((r) => setTimeout(() => r("no answer in 1 s"), 1000))]) : "-";
    console.log(`+${Date.now() - t0} ms: listed ${page.workers().length}, pongs ${JSON.stringify(pongs)}, browser targets ${JSON.stringify(targetInfos.filter((t) => /worker/.test(t.type)).map((t) => t.type))}, evaluate in it: ${runs}`);
    await new Promise((r) => setTimeout(r, 1500));
  }
  await browser.close();
})();
