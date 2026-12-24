import { createRequire } from "node:module";
const { chromium } = createRequire("/home/user/wt-pacs/")("playwright");
const browser = await chromium.launch({ executablePath: process.env.FULL ? chromium.executablePath() : undefined, args: (process.env.ARGS ?? "").split(" ").filter(Boolean) }); console.log("routed version", browser.version());
for (const routed of ["/?telemetry=1", "/client/viewer/list.html", "/?view=worker"]) {
  const ctx = await browser.newContext();
  
  const tab = await ctx.newPage();
  await tab.goto(new URL(routed, process.argv[2]).href);
  await tab.waitForTimeout(2000);
  console.log("routed", routed, await tab.evaluate(() => crossOriginIsolated + " " + isSecureContext), JSON.stringify(await tab.evaluate(async () => { try { return (await performance.measureUserAgentSpecificMemory()).bytes; } catch (e) { return String(e); } })));
  await ctx.close();
}
await browser.close();
