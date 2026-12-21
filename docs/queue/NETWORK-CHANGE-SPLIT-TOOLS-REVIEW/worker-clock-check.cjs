const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('about:blank');
  const r = await p.evaluate(async () => {
    await new Promise(r => setTimeout(r, 1500)); // worker created later than the page's origin
    const src = `onmessage=()=>postMessage(performance.timeOrigin+performance.now())`;
    const w = new Worker(URL.createObjectURL(new Blob([src], {type:'text/javascript'})));
    const at = () => performance.timeOrigin + performance.now();
    const out = [];
    for (let i = 0; i < 20; i++) {
      const t0 = at(); const wt = await new Promise(res => { w.onmessage = e => res(e.data); w.postMessage(0); }); const t1 = at();
      out.push({ skew: wt - (t0 + t1) / 2, half: (t1 - t0) / 2, wall: Date.now() - at() });
    }
    return out;
  });
  const s = r.map(x => x.skew).sort((a,b)=>a-b), h = r.map(x=>x.half).sort((a,b)=>a-b), w = r.map(x=>x.wall).sort((a,b)=>a-b);
  console.log('worker-page skew ms min/med/max', s[0].toFixed(3), s[10].toFixed(3), s[19].toFixed(3), 'half-rtt med', h[10].toFixed(3), 'Date.now-at min/max', w[0].toFixed(3), w[19].toFixed(3));
  console.log(await b.version());
  await b.close();
})();
