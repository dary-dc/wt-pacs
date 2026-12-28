// usage: node touch-during-leave.mjs <runs>: a stand-in page with client/viewer/viewer.js's beforeunload listener as it stands
// (its view a stub), left by a link whose next page answers after 1.5 s, a tap or a key 300 ms into the wait; prints whether
// the next page was reached, per arm.
import { readFileSync } from "node:fs";
import http from "node:http";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const runs = Number(process.argv[2] ?? 10);
const viewer = readFileSync(new URL("../../client/viewer/viewer.js", import.meta.url), "utf8");
const listener = viewer.match(/addEventListener\("beforeunload"[\s\S]*?(?=\naddEventListener\("pagehide")/)[0];
const page = `<!doctype html><a id=list href="/next">list</a><script>
const view = { close() {} };
if (location.search === "?viewer") ${listener}
</script>`;
const server = http.createServer((q, r) => {
  r.setHeader("content-type", "text/html");
  if (q.url === "/next") setTimeout(() => r.end("<p>the next page</p>"), 1500);
  else r.end(page);
}).listen(0);
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch();
const p = await (await browser.newContext()).newPage();
console.log(`chromium ${browser.version()}\nthe viewer's listener: ${listener.replace(/\s+/g, " ")}`);
for (const arm of ["without", "viewer"])
  for (const how of ["tap", "key"]) {
    let reached = 0;
    for (let i = 0; i < runs; i++) {
      await p.goto(`${base}/viewer?${arm}`);
      await p.click("#list", { noWaitAfter: true });
      await p.waitForTimeout(300);
      await (how === "tap" ? p.mouse.click(300, 300) : p.keyboard.press("ArrowDown")).catch(() => {});
      await p.waitForTimeout(2500);
      if (p.url().endsWith("/next")) reached++;
    }
    console.log(`${arm}\t${how}\treached the next page\t${reached} of ${runs}`);
  }
await browser.close();
server.close();
