// Stand-in for telemetry-check.mjs line 99: a list page without #status links to a viewer; the link's
// navigation starts `late` ms after the click (argv[3], 0 or more), so the predicate can run before it. Arm `click`: the old wait (click, then pictured); arm `url`: wait for the viewer's URL first.
import http from "node:http";
import { createRequire } from "node:module";
const [arm, late = "0"] = process.argv.slice(2);
const server = http.createServer((req, res) => {
  const viewer = req.url.includes("series=");
  setTimeout(() => res.end(viewer
    ? '<p id="status">first picture</p>'
    : `<a href="/?series=grey" onclick="event.preventDefault(); setTimeout(() => location = this.href, ${late})">grey</a>`), 0);
}).listen(0);
const url = `http://127.0.0.1:${server.address().port}/`;
const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
const tab = await browser.newPage();
await tab.goto(url);
const link = tab.getByRole("link", { name: "grey", exact: true });
const pictured = () => tab.waitForFunction(() => /first picture/.test(document.getElementById("status").textContent), null, { timeout: 10_000 });
let result = "pass";
try {
  if (arm === "click") await link.click();
  else await Promise.all([tab.waitForURL(/[?&]series=/), link.click()]);
  await pictured();
} catch (e) { result = `fail: ${e.message.split("\n")[0]}`; }
console.log(`${arm} late=${late} ${result}`);
await browser.close();
server.close();
