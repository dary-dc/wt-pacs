const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage();
for (const u of ['http://127.0.0.1:18901/', 'http://127.0.0.1:18901/?series=grey']) {
  await p.goto(u); await p.waitForTimeout(3000);
  console.log(u, '->', JSON.stringify(await p.textContent('#status'))); }
await b.close(); })();
