// Dry check of run.mjs's renderer pick: renderers from DevTools, CPU through the adb stand-in, one tab burning CPU.
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
const { cpuByPid, visitRenderer } = await import(process.env.TREE + "/lab/window-size/renderer.mjs");
const { chromium } = createRequire(process.env.TREE + "/")("playwright");
const b = await chromium.launch({ args: ["--remote-debugging-port=9333"] });
const cdp = await chromium.connectOverCDP("http://127.0.0.1:9333");
const sys = await cdp.newBrowserCDPSession();
const adb = (...a) => execFileSync("adb", ["shell", ...a]).toString();
const renderers = async () => (await sys.send("SystemInfo.getProcessInfo")).processInfo.filter((p) => p.type === "renderer").map((p) => p.id);
const cpu = async () => cpuByPid(adb("cat", ...(await renderers()).map((pid) => `/proc/${pid}/stat`), "2>/dev/null;", "true"));
const idle = await cdp.contexts()[0].newPage(); await idle.goto("data:text/html,idle");
const before = await cpu();
const busy = await cdp.contexts()[0].newPage();
await busy.goto("data:text/html,busy"); await busy.evaluate(() => { const t = Date.now(); while (Date.now() - t < 3000); });
const after = await cpu();
console.log("renderers", [...after].map(([p, s]) => `${p}:${s}`).join(" "));
try { console.log("pick", JSON.stringify(visitRenderer(before, after)), "busy tab's pid?", (await renderers()).length); } catch (e) { console.log("error:", e.message); }
await b.close(); process.exit(0);
