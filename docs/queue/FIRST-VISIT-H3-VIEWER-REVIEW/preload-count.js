const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const p of ['fix', 'mutant', 'fix', 'mutant']) {
    const ctx = await b.newContext(); const page = await ctx.newPage(); let n = 0;
    page.on('request', (r) => { if (r.url().endsWith(process.env.U || '/wt/dev-transport.json')) n++; });
    const before = require('fs').readFileSync(process.argv[2], 'utf8').split('dev-transport.json').length - 1;
    await page.goto(`http://127.0.0.1:8765/${p}.html`); await page.waitForTimeout(1500);
    const after = require('fs').readFileSync(process.argv[2], 'utf8').split('dev-transport.json').length - 1;
    console.log(p, 'server requests', after - before, 'page requests', n); await ctx.close();
  }
  await b.close();
})();
