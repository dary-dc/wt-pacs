// RELEASE-1204: the parts tried together on an emulated phone. A slice asked lossless, the exact server killed (the
// connection lost), walked away and back; full screen entered and left; the phone rotated and back; the visit report
// saved and its two times read; the exact server started again. From LOSSLESS-LOST-FIX-REVIEW/lost.mjs.
// Usage: ROOT=<checkout> NODE_PATH=$(npm root -g) node together.mjs <series dir> <view id> [K] [reports log]
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
const ROOT = process.env.ROOT;
const [dir, id, K = "3", reports = "/tmp/visit-reports.log"] = process.argv.slice(2);
const EXACT = JSON.parse(readFileSync(`${dir}/${id}.metadata.json`, "utf8")).exactSeries;
const k = Number(K);
const { chromium } = createRequire(`${process.env.NODE_PATH}/`)("playwright");
{ const once = spawn("scripts/demo-pair.sh", [dir, id], { cwd: ROOT, detached: true, stdio: ["ignore", "pipe", "pipe"] }); let o = ""; await new Promise((res, rej) => { const r = (d) => { o += d; if (/demo pair ready/.test(o)) res(); }; once.stdout.on("data", r); once.stderr.on("data", r); once.once("exit", () => rej(new Error(o))); setTimeout(() => rej(new Error("timeout " + o)), 180000); }); once.removeAllListeners("exit"); process.kill(-once.pid, "SIGTERM"); await new Promise((r) => setTimeout(r, 1500)); }
const RUN = `${ROOT}/target/demo-pair`;
const cert = ["--cert-pem", "server/dev-cert/cert.pem", "--key-pem", "server/dev-cert/key.pem"];
const kids = [];
const start = (cmd, args, log) => { const c = spawn(cmd, args, { cwd: ROOT, detached: true, stdio: ["ignore", "pipe", "pipe"] }); let o = ""; c.stdout.on("data", (d) => (o += d)); c.stderr.on("data", (d) => (o += d)); kids.push(c); return new Promise((res, rej) => { const iv = setInterval(() => { if (log.test(o)) { clearInterval(iv); res(c); } }, 100); setTimeout(() => rej(new Error(`${args[1]}: ${o}`)), 60000); }); };
await start(`${ROOT}/target/release/series-server`, ["--port", "4433", "--series", `${dir}/${id}.sbnd`, ...cert], /transport=/);
let exact = await start(`${ROOT}/target/release/series-server`, ["--port", "4434", "--series", `${dir}/${EXACT}.sbnd`, ...cert], /transport=/);
await start("python3", ["server/dev-server.py", "--port", "8765", "--bind", "127.0.0.1", "--metadata", `${dir}/${id}.metadata.json`, "--transport", `${RUN}/lossy-transport.json`, "--exact-metadata", `${dir}/${EXACT}.metadata.json`, "--exact-transport", `${RUN}/exact-transport.json`, "--visit-reports", reports], /port=8765/);
const stop = () => { for (const c of kids) try { process.kill(-c.pid, "SIGKILL"); } catch {} };
process.on("exit", stop);
const say = (ok, what) => console.log(`${ok ? "ok  " : "FAIL"} ${what}`);
const browser = await chromium.launch({ args: ["--enable-unsafe-swiftshader"] });
const context = await browser.newContext({ viewport: { width: 412, height: 915 }, hasTouch: true, isMobile: true, deviceScaleFactor: 1, acceptDownloads: true });
const page = await context.newPage();
const errors = []; page.on("pageerror", (e) => errors.push(e.message)); page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); if (process.env.TRACE) console.log("console", Date.now() % 1e6, m.type(), m.text().slice(0, 160)); });
await page.addInitScript(() => { globalThis.__log = []; addEventListener("DOMContentLoaded", () => { for (const id of ["quality", "overlay", "status"]) { const el = document.getElementById(id); new MutationObserver(() => { const frame = Number(document.getElementById("status").textContent.match(/^frame (\d+)/)?.[1]); globalThis.__log.push({ t: performance.now(), id, text: el.hidden ? "" : el.textContent, frame }); }).observe(el, { childList: true, characterData: true, subtree: true, attributes: true }); } }); });
await page.goto("http://127.0.0.1:8765/?overlay=1");
const log = () => page.evaluate(() => globalThis.__log);
const now = () => page.evaluate(() => performance.now());
const until = async (p, ms = 30000) => { for (const e = Date.now() + ms; Date.now() < e; await page.waitForTimeout(20)) if (p(await log())) return true; return false; };
const shown = (i, after, ms) => until((l) => l.some((e) => e.id === "overlay" && e.text && e.frame === i + 1 && e.t > after), ms);
const label = async () => (await log()).findLast((e) => e.id === "quality")?.text;
const routesAt = (l, after) => l.filter((e) => e.id === "overlay" && e.text && e.frame === k + 1 && e.t > after).map((e) => e.text.split(" ")[0]);
say(await until((l) => /fill \d+ ms/.test(l.findLast((e) => e.id === "status")?.text), 180000), "filled");
if (await page.isVisible("#ask")) await page.tap("#ask-keep");
for (let i = 0; i < k; i++) { const t = await now(); await page.keyboard.press("ArrowRight"); await shown(i + 1, t); }
await page.keyboard.press("l");
say(await until((l) => /^✓ Lossless/.test(l.findLast((e) => e.id === "quality")?.text), 60000), `slice ${k + 1} asked lossless: ${await label()}`);
const n = Number((await log()).findLast((e) => e.id === "status").text.match(/of (\d+)/)?.[1]);
const walk = async (to, dir) => { let cur = (await log()).findLast((e) => e.frame)?.frame - 1; while (cur !== to) { const t = await now(); await page.keyboard.press(dir > 0 ? "ArrowRight" : "ArrowLeft"); cur += dir; await shown(cur, t, 30000); } };
process.kill(-exact.pid, "SIGKILL"); if (process.env.TRACE) console.log("killed at", Date.now() % 1e6);
const killed = await now();
await walk(n - 1, 1); await walk(k, -1); await page.waitForTimeout(3000);
let l = await log();
say(!routesAt(l, killed).includes("av1"), `exact server killed, walked to ${n} and back: paints of slice ${k + 1} ${JSON.stringify(routesAt(l, killed))}, label ${await label()}`);
if (process.env.NO_FULL) { await page.waitForTimeout(2000); exact = await start(`${ROOT}/target/release/series-server`, ["--port", "4434", "--series", `${dir}/${EXACT}.sbnd`, ...cert], /transport=/); const b = await now(); console.log("restarted at", Date.now() % 1e6); say(await until((l) => l.some((e) => e.id === "quality" && e.t > b && /^✓ Lossless/.test(e.text)), 60000), `NO_FULL: exact server back: slice ${k + 1} ${await label()}`); await browser.close(); stop(); process.exit(0); }
const pic = () => page.evaluate(() => [document.getElementById("view").clientWidth, document.getElementById("view").clientHeight]);
const before = await pic();
const fullAt = await now();
await page.tap("#full");
await page.waitForFunction(() => document.getElementById("full").getAttribute("aria-pressed") === "true", null, { timeout: 5000 }).catch(() => {});
await page.waitForTimeout(1500);
say(await page.evaluate(() => !!document.fullscreenElement), `full screen entered by its control, label ${await label()}`);
await page.setViewportSize({ width: 915, height: 412 }); await page.waitForTimeout(1500);
const rotated = await pic();
say(await page.evaluate(() => !!document.fullscreenElement), `rotated in full screen: picture ${rotated}, label ${await label()}`);
await page.setViewportSize({ width: 412, height: 915 }); await page.waitForTimeout(1500);
await page.evaluate(() => document.exitFullscreen()); await page.waitForTimeout(1500);
l = await log();
const after = await pic();
say(!(await page.evaluate(() => !!document.fullscreenElement)) && (await page.getAttribute("#full", "aria-pressed")) === "false", "full screen left by the browser, the control follows");
say(JSON.stringify(after) === JSON.stringify(before), `the picture's box ${before} before, ${after} after`);
say(/^(✓ Lossless|Not ready)/.test(await label()) && !routesAt(l, fullAt).includes("av1"), `slice ${k + 1} through full screen and the rotation, the exact server down: never its view; paints ${JSON.stringify(routesAt(l, fullAt))}, label ${await label()}`);
exact = await start(`${ROOT}/target/release/series-server`, ["--port", "4434", "--series", `${dir}/${EXACT}.sbnd`, ...cert], /transport=/);
const back = await now();
say(await until((l) => l.some((e) => e.id === "quality" && e.t > back && /^✓ Lossless/.test(e.text)), 60000), `exact server back: slice ${k + 1} ${await label()}, paints ${JSON.stringify(routesAt(await log(), back))}`);
say(Number((await log()).findLast((e) => e.id === "status").text.match(/^frame (\d+)/)[1]) === k + 1, "the slice kept");
const [dl] = await Promise.all([page.waitForEvent("download"), page.tap("#report")]);
const report = JSON.parse(readFileSync(await dl.path(), "utf8"));
const v = report;
console.log("report:", JSON.stringify({ schema: v.schema, firstPictureMs: v.firstPictureMs, firstExactMs: v.firstExactMs, fillMs: v.fillMs, losslessPresses: v.losslessPresses ?? v.counts?.losslessPresses }));
say(v.schema === 2 && v.firstPictureMs > 0 && v.firstExactMs > v.firstPictureMs, "the report's two times: the first picture painted, then the first exact one later");
console.log("errors:", JSON.stringify(errors.slice(0, 8)));
await browser.close(); stop(); process.exit(0);
