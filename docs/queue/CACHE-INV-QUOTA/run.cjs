const { chromium } = require("playwright");
const fs = require("fs"); const http = require("http"); const path = require("path");
const ROOT = process.argv[2]; const PAGE = path.join(__dirname, "page.html"); const OUT = process.argv[3];
const types = { ".js": "text/javascript", ".wasm": "application/wasm", ".html": "text/html" };
const srv = http.createServer((q, r) => { const p = q.url.split("?")[0]; const f = p === "/page.html" ? PAGE : path.join(ROOT, p);
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": types[path.extname(f)] || "text/plain" }); r.end(d); }); });
const log = (o) => { const line = JSON.stringify({ at: new Date().toISOString(), ...o }); console.log(line); fs.appendFileSync(OUT, line + "\n"); };
(async () => {
  await new Promise((ok) => srv.listen(8799, "127.0.0.1", ok));
  const origin = "http://127.0.0.1:8799"; const dir = fs.mkdtempSync("/tmp/claude-0/-home-user-wt-pacs/b59a5e1c-8818-5dfc-9046-a2aabaeba33e/scratchpad/quota/profile-");
  const QUOTA = Number(process.env.QUOTA ?? 40e6); const N = 50, SIZE = 460000;
  async function visit(label, quota, steps) {
    const ctx = await chromium.launchPersistentContext(dir, { headless: true });
    const page = ctx.pages()[0] ?? await ctx.newPage();
    const cdp = await ctx.newCDPSession(page);
    if (quota) await cdp.send("Storage.overrideQuotaForOrigin", { origin, quotaSize: quota });
    await page.goto(origin + "/page.html"); await page.waitForFunction("window.ready === true");
    log({ visit: label, quota, browser: ctx.browser()?.version?.() ?? "persistent", estimate: await page.evaluate("estimate()") });
    for (const [fn, ...args] of steps) log({ visit: label, step: fn, args: args.slice(0, 2), result: await page.evaluate(([fn, args]) => window[fn](...args), [fn, args]), estimate: await page.evaluate("estimate()") });
    log({ visit: label, listing: await page.evaluate("listing()") });
    await ctx.close();
  }
  await visit("0 no override", 0, []);
  await visit("1 first day", QUOTA, [["fill", "https://box:4433/", "A", 1, N, SIZE], ["fill", "https://box:4434/", "B", 2, N, SIZE]]);
  await visit("2 next visit", QUOTA, [["revisit", "https://box:4433/", "A", 1, N, SIZE], ["revisit", "https://box:4434/", "B", 2, N, SIZE], ["fill", "https://box:4435/", "C", 3, N, SIZE]]);
  await visit("3 address reused by another series", QUOTA, [["fill", "https://box:4433/", "D", 4, N, SIZE], ["fill", "https://box:4435/", "C", 3, N, SIZE]]);
  srv.close();
})().catch((e) => { console.error(e); process.exit(1); });
