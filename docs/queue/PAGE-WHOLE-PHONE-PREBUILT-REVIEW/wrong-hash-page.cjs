// Arm (b)'s two dials in Chromium against one server: WebTransport pinned to a wrong hash and to the right one, and the
// WebSocket fallback's wss, which only the browser's trust decides.
const { chromium } = require("playwright");
const http = require("http");
const [right, wrong] = process.argv.slice(2);
(async () => {
  const srv = http.createServer((_, r) => r.end("<!doctype html>ok")).listen(47211);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto("http://127.0.0.1:47211/");
  const out = await p.evaluate(async ([right, wrong]) => {
    const hex = (h) => new Uint8Array(h.match(/../g).map((x) => parseInt(x, 16)));
    const wt = async (h) => { try { const t = new WebTransport("https://127.0.0.1:4433/", { serverCertificateHashes: [{ algorithm: "sha-256", value: hex(h) }] });
      await t.ready; t.close(); return "ready"; } catch (e) { return "rejected: " + e.message; } };
    const ws = () => new Promise((res) => { const s = new WebSocket("wss://127.0.0.1:4433/"); s.onopen = () => { s.close(); res("open"); };
      s.onerror = () => res("error"); setTimeout(() => res("timeout"), 8000); });
    return { wrong: await wt(wrong), right: await wt(right), wss: await ws() };
  }, [right, wrong]);
  console.log(JSON.stringify(out));
  await b.close(); srv.close();
})();
