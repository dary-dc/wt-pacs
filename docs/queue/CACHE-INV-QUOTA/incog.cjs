const { chromium } = require("playwright"); const fs = require("fs"), http = require("http"), path = require("path");
const ROOT = process.argv[2], PAGE = path.join(__dirname, "page.html"), OUT = process.argv[3];
const types = { ".js": "text/javascript", ".wasm": "application/wasm", ".html": "text/html" };
const srv = http.createServer((q, r) => { const p = q.url.split("?")[0]; const f = p === "/page.html" ? PAGE : path.join(ROOT, p);
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": types[path.extname(f)] || "text/plain" }); r.end(d); }); });
(async () => { await new Promise((ok) => srv.listen(8799, "127.0.0.1", ok));
  const b = await chromium.launch(); const ctx = await b.newContext(); const page = await ctx.newPage();
  await page.goto("http://127.0.0.1:8799/page.html"); await page.waitForFunction("window.ready === true");
  const o = { visit: "incognito context (Playwright newContext), no override", browser: b.version(), estimate: await page.evaluate("estimate()"),
    fill: await page.evaluate(() => window.fill("https://box:4433/", "A", 1, 50, 460000)), after: await page.evaluate("estimate()") };
  fs.appendFileSync(OUT, JSON.stringify({ at: new Date().toISOString(), ...o }) + "\n"); console.log(JSON.stringify(o));
  await b.close(); srv.close(); })();
