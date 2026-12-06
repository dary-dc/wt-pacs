const { chromium } = require('playwright');
(async () => { for (const w of ['fmp4.js','mut-tfdt.js','mut-sync.js','mut-tfdt-shift.js']) {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] }); const p = await b.newPage();
  p.on('pageerror', e => console.log('pageerror', e.message));
  await p.goto(`http://127.0.0.1:8791/lab/element/fmp4/_mut.html?w=${w}`);
  const h = await p.waitForFunction(() => globalThis.__r, null, { timeout: 30000 }); console.log(JSON.stringify(await h.jsonValue()));
  await b.close(); } })();
