// RELEASE-1204-REVIEW: the report sent by the user's choice lands on the host. node send.mjs URL [--phone]
import { createRequire } from "node:module";
const pw = createRequire(import.meta.url)("playwright");
const phone = process.argv.includes("--phone");
const b = await pw.chromium.launch({ args: ["--enable-unsafe-swiftshader"] });
const ctx = await b.newContext(phone ? pw.devices["Pixel 7"] : { viewport: { width: 1366, height: 768 } });
const t = await ctx.newPage();
await t.goto(process.argv[2]);
await t.waitForFunction(() => /fill \d+ ms/.test(document.getElementById("status").textContent), null, { timeout: 120000 });
await t.waitForSelector("#ask-send", { state: "visible" });
await t.click("#ask-send");
await t.waitForTimeout(500);
await t.goto("about:blank");
await t.waitForTimeout(1500);
await b.close();
