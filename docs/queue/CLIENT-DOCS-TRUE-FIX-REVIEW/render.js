const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const dir = process.argv[2];
const files = fs.readdirSync(dir).filter(f => f.endsWith('.md'));
(async () => {
  const b = await chromium.launch();
  for (const v of ['10.9.1', '11.4.1']) {
    const p = await b.newPage();
    await p.setContent('<html><body></body></html>');
    await p.addScriptTag({ path: path.join(dir, `mermaid-${v}.js`) });
    await p.evaluate(() => mermaid.initialize({ startOnLoad: false }));
    for (const f of files) {
      const md = fs.readFileSync(path.join(dir, f), 'utf8');
      const blocks = [...md.matchAll(/^```mermaid\n([\s\S]*?)^```/gm)].map(m => [m[1], md.slice(0, m.index).split('\n').length]);
      let ok = 0; const bad = [];
      for (const [i, [src, line]] of blocks.entries()) {
        const r = await p.evaluate(async ([s, i]) => { try { const { svg } = await mermaid.render('m' + i + Math.random().toString(36).slice(2), s); return svg.includes('Syntax error') ? 'syntax-error svg' : 'ok'; } catch (e) { return String(e.message || e).split('\n').slice(0, 3).join(' '); } }, [src, i]);
        if (r === 'ok') ok++; else bad.push(`line ${line}: ${r}`);
      }
      console.log(`mermaid ${v} ${f}: ${ok}/${blocks.length} render` + (bad.length ? '\n  ' + bad.join('\n  ') : ''));
    }
    await p.close();
  }
  await b.close();
})();
