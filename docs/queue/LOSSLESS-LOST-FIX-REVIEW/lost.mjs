// LOSSLESS-LOST-FIX-REVIEW: LOSSLESS-STAYS-REVIEW's probe.mjs, then phase 2: the exact server killed, the slice walked away from and back to; phase 3: the server restarted.
import { spawn, execSync } from "node:child_process";
import { createRequire } from "node:module";
const ROOT = process.env.ROOT;
const [dir, id, K = "3", fast = ""] = process.argv.slice(2);
const EXACT = JSON.parse((await import("node:fs")).readFileSync(`${dir}/${id}.metadata.json`, "utf8")).exactSeries;
const k = Number(K);
const { chromium } = createRequire(`${process.env.NODE_PATH}/`)("playwright");
// demo-pair.sh stops the whole pair when one server stops, so it runs once for its certificate and transport files, then the three run here apart.
{ const once = spawn("scripts/demo-pair.sh", [dir, id], { cwd: ROOT, detached: true, stdio: ["ignore", "pipe", "pipe"] }); let o = ""; await new Promise((res, rej) => { const r = (d) => { o += d; if (/demo pair ready/.test(o)) res(); }; once.stdout.on("data", r); once.stderr.on("data", r); once.once("exit", () => rej(new Error(o))); setTimeout(() => rej(new Error("timeout " + o)), 120000); }); once.removeAllListeners("exit"); process.kill(-once.pid, "SIGTERM"); await new Promise((r) => setTimeout(r, 1500)); }
const RUN = `${ROOT}/target/demo-pair`;
const cert = ["--cert-pem", "server/dev-cert/cert.pem", "--key-pem", "server/dev-cert/key.pem"];
const kids = [];
const start = (cmd, args, log) => { const c = spawn(cmd, args, { cwd: ROOT, detached: true, stdio: ["ignore", "pipe", "pipe"] }); let o = ""; c.stdout.on("data", (d) => (o += d)); c.stderr.on("data", (d) => (o += d)); kids.push(c); return new Promise((res, rej) => { const iv = setInterval(() => { if (log.test(o)) { clearInterval(iv); res(c); } }, 100); setTimeout(() => rej(new Error(`${args[1]}: ${o}`)), 60000); }); };
const lossyServer = () => start(`${ROOT}/target/release/series-server`, ["--port", "4433", "--series", `${dir}/${id}.sbnd`, ...cert], /transport=/);
const exactServer = () => start(`${ROOT}/target/release/series-server`, ["--port", "4434", "--series", `${dir}/${EXACT}.sbnd`, ...cert], /transport=/);
await lossyServer(); let exact = await exactServer();
await start("python3", ["server/dev-server.py", "--port", "8765", "--bind", "127.0.0.1", "--metadata", `${dir}/${id}.metadata.json`, "--transport", `${RUN}/lossy-transport.json`, "--exact-metadata", `${dir}/${EXACT}.metadata.json`, "--exact-transport", `${RUN}/exact-transport.json`], /port=8765/);
const stop = () => { for (const c of kids) try { process.kill(-c.pid, "SIGKILL"); } catch {} };
process.on("exit", stop);
const browser = await chromium.launch({ args: ["--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
const errors = []; page.on("pageerror", (e) => errors.push(e.message)); page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
await page.addInitScript(() => { globalThis.__log = []; addEventListener("DOMContentLoaded", () => { for (const id of ["quality", "overlay", "status"]) { const el = document.getElementById(id); new MutationObserver(() => { const frame = Number(document.getElementById("status").textContent.match(/^frame (\d+)/)?.[1]); globalThis.__log.push({ t: performance.now(), id, text: el.hidden ? "" : el.textContent, frame }); }).observe(el, { childList: true, characterData: true, subtree: true, attributes: true }); } }); });
await page.goto("http://127.0.0.1:8765/?overlay=1");
const log = () => page.evaluate(() => globalThis.__log);
const now = () => page.evaluate(() => performance.now());
const until = async (p, ms = 30000) => { for (const e = Date.now() + ms; Date.now() < e; await page.waitForTimeout(20)) if (p(await log())) return true; return false; };
const shown = (i, after, ms) => until((l) => l.some((e) => e.id === "overlay" && e.text && e.frame === i + 1 && e.t > after), ms);
console.log("fill:", await until((l) => /fill \d+ ms/.test(l.findLast((e) => e.id === "status")?.text), 180000));
for (let i = 0; i < k; i++) { const t = await now(); await page.keyboard.press("ArrowRight"); await shown(i + 1, t); }
await page.keyboard.press("l");
console.log("lossless:", await until((l) => /^✓ Lossless/.test(l.findLast((e) => e.id === "quality")?.text), 60000));
const mark = await now();
const n = Number((await log()).findLast((e) => e.id === "status").text.match(/of (\d+)/)?.[1] ?? 24);
const walk = async (to, dir) => { let cur = (await log()).findLast((e) => e.frame)?.frame - 1; while (cur !== to) { const t = await now(); await page.keyboard.press(dir > 0 ? "ArrowRight" : "ArrowLeft"); cur += dir; if (!fast) { if (!(await shown(cur, t, 30000))) console.log("not painted", cur); } } };
await walk(n - 1, 1); await walk(0, -1); await walk(k, 1); await page.waitForTimeout(3000);
const at = (l, after) => l.filter((e) => e.id === "overlay" && e.text && e.frame === k + 1 && e.t > after).map((e) => e.text.split(" ")[0]);
const l1 = await log();
console.log(`phase 1 (${fast ? "fast" : "stepped"}): paints of slice ${k + 1} after Lossless, routes:`, JSON.stringify(at(l1, mark)), "label now:", l1.findLast((e) => e.id === "quality")?.text);
console.log("status:", l1.findLast((e) => e.id === "status")?.text);
console.log("errors:", JSON.stringify(errors.slice(0, 5)));

process.kill(-exact.pid, "SIGKILL");
const killed = await now();
await walk(n - 1, 1); await walk(k, -1); await page.waitForTimeout(4000);
const l2 = await log();
const labels2 = l2.filter((e) => e.id === "quality" && e.t > killed).map((e) => e.text);
console.log(`phase 2 (exact server killed): paints of slice ${k + 1} after the kill, routes:`, JSON.stringify(at(l2, killed)), "label now:", l2.findLast((e) => e.id === "quality")?.text);
console.log("phase 2 labels seen:", JSON.stringify([...new Set(labels2)]));
console.log("status:", l2.findLast((e) => e.id === "status")?.text);
exact = await exactServer();
const back = await now();
console.log("phase 3 (exact server restarted): lossless again at", k + 1, ":", await until((l) => l.some((e) => e.id === "quality" && e.t > back && /^✓ Lossless/.test(e.text)), 60000));
const l3 = await log();
console.log("phase 3: paints after the restart, routes:", JSON.stringify(at(l3, back)), "label now:", l3.findLast((e) => e.id === "quality")?.text);
console.log("errors:", JSON.stringify(errors.slice(0, 8)));
await browser.close(); stop(); process.exit(0);
