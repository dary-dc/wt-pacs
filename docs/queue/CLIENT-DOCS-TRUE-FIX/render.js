const { chromium } = require('playwright'); const fs = require('fs');
const files = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(); let bad = 0;
  for (const v of ['10.9.1', '11.4.1']) {
    const p = await b.newPage(); await p.setContent('<html><body></body></html>');
    await p.addScriptTag({ path: `/tmp/claude-0/mm/mermaid-${v}.js` });
    await p.evaluate(() => mermaid.initialize({ startOnLoad: false }));
    for (const f of files) {
      const blocks = [...fs.readFileSync(f, 'utf8').matchAll(/```mermaid\n([\s\S]*?)```/g)].map(m => m[1]);
      let n = 0;
      for (const [i, src] of blocks.entries()) {
        const r = await p.evaluate(async ([s, i]) => { try { await mermaid.render('m' + i + Math.random().toString(36).slice(2), s); return 'ok'; } catch (e) { return String(e.message || e).slice(0, 150); } }, [src, i]);
        if (r === 'ok') n++; else { bad++; console.log(`FAIL ${v} ${f} block ${i + 1}: ${r}`); }
      }
      console.log(`mermaid ${v} ${f}: ${n}/${blocks.length} render`);
    }
  }
  await b.close(); process.exit(bad ? 1 : 0);
})();
