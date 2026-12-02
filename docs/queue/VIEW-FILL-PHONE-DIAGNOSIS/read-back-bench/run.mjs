import pw from "playwright"; const { chromium } = pw;
import http from "node:http"; import fs from "node:fs";
const html = fs.readFileSync(new URL("./bench.html", import.meta.url));
const srv = http.createServer((q, r) => { r.writeHead(200, { "content-type": "text/html", "cross-origin-opener-policy": "same-origin", "cross-origin-embedder-policy": "require-corp" }); r.end(html); }).listen(8791);
const b = await chromium.launch(); const p = await b.newPage();
const cdp = await p.context().newCDPSession(p);
await p.goto("http://127.0.0.1:8791/"); await p.waitForFunction(() => window.run && window.ready);
const names = ["today", "reused", "direct", "directNoRange"];
const out = [];
for (const rate of [1, 4]) {
  await cdp.send("Emulation.setCPUThrottlingRate", { rate });
  await p.evaluate(() => window.run(["today"], 5)); // warm
  for (let round = 0; round < 6; round++) {
    const order = names.map((_, k) => names[(k + round) % names.length]);
    for (const r of await p.evaluate(([o, n]) => window.run(o, n), [order, 20])) out.push({ rate, round, ...r });
  }
}
fs.writeFileSync(new URL("./rows.jsonl", import.meta.url), out.map((r) => JSON.stringify(r)).join("\n") + "\n");
const med = (a) => { a = [...a].sort((x, y) => x - y); return (a[(a.length - 1) >> 1] + a[a.length >> 1]) / 2; };
for (const rate of [1, 4]) for (const n of names) { const v = out.filter((r) => r.rate === rate && r.variant === n).map((r) => r.msPerFrame); console.log(rate + "x", n, "median", med(v).toFixed(1), "range", Math.min(...v).toFixed(1), Math.max(...v).toFixed(1)); }
console.log(await p.evaluate(() => navigator.userAgent), "cores", await p.evaluate(() => navigator.hardwareConcurrency));
await b.close(); srv.close();
