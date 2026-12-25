// Screenshots of the list page and the viewer with the notice, Chromium told it is Firefox or an iPhone, at phone and desktop width.
import { execFileSync, spawn } from "node:child_process";
import { mkdirSync, writeFileSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
const [ROOT, OUT, T] = process.argv.slice(2);
const sbnd = process.argv[5];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/k.pem`, "-out", `${T}/c.pem`,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${T}/c.pem`, "-outform", "DER"]) }).toString().split(" ")[0];
const port = 4499;
const kids = [];
process.on("exit", () => kids.forEach((k) => k.kill("SIGKILL")));
const wait = (c, re) => new Promise((ok, no) => { let o = ""; c.stdout.on("data", (d) => { o += d; const m = re.exec(o); if (m) ok(m); }); c.once("exit", (x) => no(new Error(`exit ${x} ${o}`))); });
const server = spawn(`${ROOT}/target/release/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--series", sbnd, "--cert-pem", `${T}/c.pem`, "--key-pem", `${T}/k.pem`], { stdio: ["ignore", "pipe", "inherit"] });
kids.push(server);
await wait(server, /transport=/);
const b = readFileSync(sbnd);
const meta = b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)).toString();
mkdirSync(`${T}/root/grey`, { recursive: true });
writeFileSync(`${T}/root/index.json`, JSON.stringify(["grey"]));
writeFileSync(`${T}/root/grey/metadata.json`, meta);
writeFileSync(`${T}/root/grey/dev-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
const http = spawn("python3", [`${ROOT}/server/dev-server.py`, "--port", "0", "--series-dir", `${T}/root`], { stdio: ["ignore", "pipe", "inherit"] });
kids.push(http);
const [, p] = await wait(http, /port=(\d+)/);
const base = `http://127.0.0.1:${p}/`;
const UA = {
  firefox: "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
  iphone: "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/131.0.6778.73 Mobile/15E148 Safari/604.1",
  chrome: null,
};
const SIZES = { phone: { width: 390, height: 844, isMobile: true, hasTouch: true }, desktop: { width: 1280, height: 800, isMobile: false, hasTouch: false } };
const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
const shots = [["list", "", "firefox", "desktop"], ["list", "", "iphone", "phone"], ["viewer", "?series=grey", "firefox", "desktop"], ["viewer", "?series=grey", "iphone", "phone"],
  ["viewer", "?series=grey", "chrome", "desktop"], ["viewer-closed", "?series=grey", "firefox", "phone"]];
for (const [page, query, ua, size] of shots) {
  const { width, height, ...rest } = SIZES[size];
  const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 2, ...rest, ...(UA[ua] ? { userAgent: UA[ua] } : {}) });
  const tab = await ctx.newPage(); tab.on("console", (m) => m.type() === "error" && console.log("console:", m.text().slice(0, 200)));
  await tab.goto(base + query);
  await tab.waitForTimeout(4000);
  if (page === "viewer-closed") { await tab.click("#notice button"); await tab.waitForTimeout(1000); }
  const notice = await tab.evaluate(() => document.getElementById("notice")?.hidden === false ? document.getElementById("notice").textContent : null);
  const status = await tab.evaluate(() => document.getElementById("status")?.textContent ?? "");
  const canvas = await tab.evaluate(() => { const c = document.getElementById("view"); if (!c) return null; const r = c.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.height)]; });
  console.log(JSON.stringify({ page, ua, size, notice, status: status.slice(0, 80), canvas }));
  await tab.screenshot({ path: `${OUT}/${page}-${ua}-${size}.png` });
  await ctx.close();
}
await browser.close();
process.exit(0);
