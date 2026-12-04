const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  const errs = []; p.on('pageerror', e => errs.push('pageerror: ' + e.message)); p.on('console', m => m.type()==='error' && errs.push('console: '+m.text()));
  await p.setContent(`<script type="module">
    const pairing = (async () => { await new Promise(r => setTimeout(r, 10)); throw new Error("refused: exact series s has 65 frames"); })();
    await new Promise(r => setTimeout(r, 200)); // the dial
    const pair = await pairing.catch(e => null);
    document.title = "done " + pair;
  </script>`);
  await p.waitForFunction(() => document.title.startsWith('done'));
  console.log(JSON.stringify(errs)); await b.close();
})();
