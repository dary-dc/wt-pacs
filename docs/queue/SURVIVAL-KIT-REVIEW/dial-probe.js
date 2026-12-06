// Times how a WebTransport dial ends when every datagram is dropped (relay blackout) or nothing listens.
const { chromium } = require('playwright');
const { execFileSync, spawn } = require('child_process');
const hash = process.argv[2], target = process.argv[3], label = process.argv[4];
(async () => {
  const b = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] });
  const p = await b.newPage();
  await p.goto('http://127.0.0.1:8099/');
  const out = await p.evaluate(async ([url, h]) => {
    const bytes = new Uint8Array(h.match(/../g).map((x) => parseInt(x, 16)));
    const res = [];
    for (let k = 0; k < 3; k++) {
      const t = performance.now();
      try {
        const wt = new WebTransport(url, { serverCertificateHashes: [{ algorithm: 'sha-256', value: bytes }] });
        await wt.ready;
        res.push({ ms: Math.round(performance.now() - t), ok: true });
        wt.close();
      } catch (e) {
        res.push({ ms: Math.round(performance.now() - t), name: e.name, msg: String(e.message).slice(0, 160), source: e.source, code: e.streamErrorCode });
      }
    }
    return res;
  }, [target, hash]);
  console.log(label, JSON.stringify(out));
  await b.close();
})();
