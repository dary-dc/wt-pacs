// A late CSS-only change of the canvas's room (the safe area resolving after the view's start), or a late window resize.
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { readFileSync, writeFileSync, mkdtempSync, cpSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
const [ROOT, mode] = process.argv.slice(2);
const T = mkdtempSync("/tmp/claude-0/late-");
const kids = [];
process.on("exit", () => kids.forEach((k) => k.kill("SIGKILL")));
const started = (c, re) => new Promise((ok, no) => { let o = ""; c.stdout.on("data", (d) => { o += d; const m = re.exec(o); if (m) ok(m); }); c.once("exit", (x) => no(new Error(`exit ${x} ${o}`))); });
const rel = path.join(ROOT, "target/release");
execFileSync("mkdir", ["-p", `${T}/frames`]);
for (const i of ["000", "001", "002"]) cpSync(`${ROOT}/client/contract/frames/grey-16.j2c`, `${T}/frames/${i}.htj2k`);
const d = readFileSync(`${ROOT}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
writeFileSync(`${T}/metadata.json`, JSON.stringify({ frameCount: 3, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT", window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: [d, d, d] } }));
execFileSync(`${rel}/pack-series`, ["--metadata", `${T}/metadata.json`, "--frames", `${T}/frames`, "--output", `${T}/g.sbnd`]);
const b = readFileSync(`${T}/g.sbnd`);
const meta = b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)).toString();
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/k.pem`, "-out", `${T}/c.pem`, "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${T}/c.pem`, "-outform", "DER"]) }).toString().split(" ")[0];
const s = createSocket("udp4"); await new Promise((r) => s.bind(0, "127.0.0.1", r)); const port = s.address().port; await new Promise((r) => s.close(r));
const srv = spawn(`${rel}/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--series", `${T}/g.sbnd`, "--cert-pem", `${T}/c.pem`, "--key-pem", `${T}/k.pem`], { stdio: ["ignore", "pipe", "inherit"] });
kids.push(srv); await started(srv, /transport=/);
writeFileSync(`${T}/m.json`, meta);
writeFileSync(`${T}/t.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
const http = spawn("python3", [`${ROOT}/server/dev-server.py`, "--port", "0", "--metadata", `${T}/m.json`, "--transport", `${T}/t.json`], { stdio: ["ignore", "pipe", "inherit"], cwd: ROOT });
kids.push(http); const [, p] = await started(http, /port=(\d+)/);
const browser = await createRequire(`${ROOT}/client/viewer/check.mjs`)("playwright").chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 390, height: 760 }, deviceScaleFactor: 1 });
let tab;
await ctx.exposeBinding("__late", async () => { if (mode === "window") await tab.setViewportSize({ width: 390, height: 667 }); });
await ctx.addInitScript((mode) => {
  const sent = (globalThis.__sent = []);
  const post = Worker.prototype.postMessage;
  Worker.prototype.postMessage = function (m, ...t) {
    if (m?.size) {
      sent.push(`${m.kind} ${m.size.width}x${m.size.height}`);
      if (sent.length === 1) {
        if (mode === "css") setTimeout(() => { document.documentElement.style.setProperty("--top", "59px"); document.documentElement.style.setProperty("--bottom", "34px"); }, 300);
        else globalThis.__late();
      }
    }
    return post.call(this, m, ...t);
  };
}, mode);
tab = await ctx.newPage();
tab.on("pageerror", (e) => console.log("pageerror", e.message));
await tab.goto(`http://127.0.0.1:${p}/client/viewer/index.html?check=1`);
const r = await tab.waitForFunction(() => globalThis.__viewerResult, null, { timeout: 120000 }).then((h) => h.jsonValue());
await tab.waitForTimeout(500);
const box = await tab.evaluate(() => { const c = document.getElementById("view"); return `${c.clientWidth}x${c.clientHeight}`; });
const sent = await tab.evaluate(() => globalThis.__sent);
console.log(JSON.stringify(Object.fromEntries(Object.entries(r).map(([k, v]) => [k, JSON.stringify(v).slice(0, 160)]))));
console.log(JSON.stringify({ mode, box, sent, readbacks: [...new Set((r.readbacks ?? []).map((x) => x.size))], exact: r.exact, n: r.n }));
await browser.close();
process.exit(0);
