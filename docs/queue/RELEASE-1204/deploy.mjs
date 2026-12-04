// RELEASE-1204: the deploy image's list and one study opened, desktop and an emulated phone. Usage: NODE_PATH=$(npm root -g) node deploy.mjs <tag> <shots dir>
import { createRequire } from "node:module";
const { chromium } = createRequire(`${process.env.NODE_PATH}/`)("playwright");
const [tag, shots] = process.argv.slice(2);
const browser = await chromium.launch({ args: ["--enable-unsafe-swiftshader"] });
for (const [name, opts] of [["desktop", { viewport: { width: 1366, height: 768 } }], ["phone", { viewport: { width: 412, height: 915 }, hasTouch: true, isMobile: true }]]) {
  const page = await (await browser.newContext(opts)).newPage();
  const errors = []; page.on("pageerror", (e) => errors.push(e.message)); page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  await page.goto("http://127.0.0.1:8765/");
  await page.waitForSelector("a[href*='series=']", { timeout: 30000 });
  const rows = await page.$$eval("tr, li", (r) => r.map((e) => e.textContent.replace(/\s+/g, " ").trim()).filter(Boolean));
  console.log(`${tag} ${name} list:`, JSON.stringify(rows.slice(0, 6)));
  await page.screenshot({ path: `${shots}/${tag}-${name}-list.png` });
  const href = await page.$eval("a[href*='dbts_b1']", (a) => a.href);
  await page.goto(href);
  const ok = await page.waitForFunction(() => /fill \d+ ms/.test(document.getElementById("status").textContent), null, { timeout: 120000 }).then(() => true, () => false);
  const status = await page.$eval("#status", (e) => e.textContent);
  const ask = await page.isVisible("#ask");
  console.log(`${tag} ${name} opened ${href.replace(/^.*\//, "/")}: filled ${ok}; ask shown ${ask}; ${status.slice(0, 140)}`);
  await page.screenshot({ path: `${shots}/${tag}-${name}-study.png` });
  console.log(`${tag} ${name} errors:`, JSON.stringify(errors.slice(0, 4)));
}
await browser.close();
