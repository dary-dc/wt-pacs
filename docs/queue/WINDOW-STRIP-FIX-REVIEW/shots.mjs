// Pictures of ?strip=1 folded and unfolded, on an emulated Pixel 7 and at 1280x720: node shots.mjs <repo> <frames> <out> [extra query]
import { spawn, execFileSync } from "node:child_process";
import { mkdtempSync, writeFileSync, readFileSync, mkdirSync, copyFileSync } from "node:fs";
import { createSocket } from "node:dgram";
import { createRequire } from "node:module";
const [ROOT, N, OUT, EXTRA = "&fill=0"] = [process.argv[2], Number(process.argv[3]), process.argv[4], process.argv[5]];
const T = mkdtempSync(`${OUT}/.t-`);
const kids = [];
process.on("exit", () => kids.forEach((c) => c.kill("SIGKILL")));
mkdirSync(`${T}/frames`);
const d = readFileSync(`${ROOT}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
for (let i = 0; i < N; i++) copyFileSync(`${ROOT}/client/contract/frames/grey-16.j2c`, `${T}/frames/${String(i).padStart(3, "0")}.htj2k`);
writeFileSync(`${T}/metadata.json`, JSON.stringify({ frameCount: N, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT",
  window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: Array(N).fill(d) } }));
execFileSync(`${ROOT}/target/release/pack-series`, ["--metadata", `${T}/metadata.json`, "--frames", `${T}/frames`, "--output", `${T}/s.sbnd`]);
const started = (c, re) => new Promise((ok, no) => { let o = ""; c.stdout.on("data", (x) => { o += x; const m = re.exec(o); if (m) ok(m); }); c.once("exit", () => no(new Error(o))); });
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/k.pem`, "-out", `${T}/c.pem`, "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${T}/c.pem`, "-outform", "DER"]) }).toString().split(" ")[0];
const s = createSocket("udp4"); await new Promise((r) => s.bind(0, "127.0.0.1", r)); const port = s.address().port; await new Promise((r) => s.close(r));
const srv = spawn(`${ROOT}/target/release/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--series", `${T}/s.sbnd`, "--cert-pem", `${T}/c.pem`, "--key-pem", `${T}/k.pem`], { stdio: ["ignore", "pipe", "inherit"] });
kids.push(srv); await started(srv, /transport=/);
const b = readFileSync(`${T}/s.sbnd`);
writeFileSync(`${T}/m.json`, b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)));
writeFileSync(`${T}/t.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
const http = spawn("python3", [`${ROOT}/server/dev-server.py`, "--port", "0", "--metadata", `${T}/m.json`, "--transport", `${T}/t.json`], { stdio: ["ignore", "pipe", "inherit"], cwd: ROOT });
kids.push(http); const [, p] = await started(http, /port=(\d+)/);
const pw = createRequire(import.meta.url)("playwright");
const browser = await pw.chromium.launch();
for (const [name, ctxOpts, tap] of [["phone", pw.devices["Pixel 7"], "tap"], ["desktop-1280", { viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 }, "click"]]) {
  const page = await (await browser.newContext(ctxOpts)).newPage();
  await page.goto(`http://127.0.0.1:${p}/?strip=1${EXTRA}`);
  await page.waitForFunction(() => / of \d+$/.test(document.getElementById("strip").title));
  await page.waitForTimeout(1500);
  const boxes = () => page.evaluate(() => Object.fromEntries(["strip", "view", "bar", "counts"].map((id) => { const r = document.getElementById(id).getBoundingClientRect(); return [id, [Math.round(r.top), Math.round(r.bottom), Math.round(r.right)]]; })));
  await page.screenshot({ path: `${OUT}/${name}-folded.png` });
  console.log(name, "folded", JSON.stringify(await boxes()));
  await page[tap]("#strip");
  await page.waitForTimeout(500);
  await page.screenshot({ path: `${OUT}/${name}-unfolded.png` });
  console.log(name, "unfolded", JSON.stringify(await boxes()), "innerWidth", await page.evaluate(() => innerWidth), JSON.stringify(await page.evaluate(() => document.getElementById("counts").textContent)));
}
await browser.close(); process.exit(0);
