// node wt.cjs HASH DIALHOST : pages at 127.0.0.1:8765, localhost:8765 (demo-pair's host) and 127.0.0.3:8799 dial WT at DIALHOST:4433 and :4434
const http = require("http");
const [hash, dial] = process.argv.slice(2);
const other = http.createServer((_, r) => r.end("<!doctype html><title>other</title>")).listen(8799, "127.0.0.3");
(async () => {
  const browser = await require("playwright").chromium.launch();
  const tab = await browser.newPage();
  const rows = [];
  for (const url of ["http://127.0.0.1:8765/series/metadata", "http://localhost:8765/series/metadata", "http://127.0.0.3:8799/"]) {
    await tab.goto(url);
    for (const port of [4433, 4434]) {
      const r = await tab.evaluate(async ({ hash, dial, port }) => {
        const value = new Uint8Array(hash.match(/../g).map((h) => parseInt(h, 16)));
        const wt = new WebTransport(`https://${dial}:${port}/`, { serverCertificateHashes: [{ algorithm: "sha-256", value }] });
        const t = setTimeout(() => {}, 0);
        const res = await Promise.race([wt.ready.then(() => "open", (e) => `refused: ${e.message}`), new Promise((r) => setTimeout(() => r("timeout 8s"), 8000))]);
        try { wt.close(); } catch {}
        return { origin: location.origin, port, res };
      }, { hash, dial, port });
      rows.push(r);
    }
  }
  console.log(JSON.stringify({ chromium: browser.version(), dial, rows }));
  await browser.close(); other.close();
})();
