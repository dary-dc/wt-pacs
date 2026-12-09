// Ad-hoc: the lab's two door calls the gate does not reach (ledger, cine), through levers.js's ?post= and ?cine=.
//   NODE_PATH=$(npm root -g) node docs/client/evidence/raw/view-lab-door/lab-run.mjs "$PWD" grey.sbnd   (grey.sbnd: client/viewer/run_check.sh)
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { createServer } from "node:http";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
const [ROOT, sbnd] = process.argv.slice(2);
const T = mkdtempSync(path.join(tmpdir(), "labdoor-"));
const kids = [];
process.on("exit", () => kids.forEach((c) => c.kill("SIGKILL")));
const started = (child, re) => new Promise((res, rej) => { let o = ""; child.stdout.on("data", (d) => { o += d; const m = re.exec(o); if (m) res(m); }); child.once("exit", (c) => rej(new Error(`exit ${c}: ${o}`))); });
const key = `${T}/k.pem`, cert = `${T}/c.pem`;
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert, "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
const s = createSocket("udp4"); await new Promise((r) => s.bind(0, "127.0.0.1", r)); const port = s.address().port; await new Promise((r) => s.close(r));
const server = spawn(path.join(ROOT, "target/release/series-server"), ["--port", String(port), "--bind", "127.0.0.1", "--series", sbnd, "--cert-pem", cert, "--key-pem", key], { stdio: ["ignore", "pipe", "inherit"] });
kids.push(server); await started(server, /transport=/);
const b = readFileSync(sbnd);
writeFileSync(`${T}/m.json`, b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)));
writeFileSync(`${T}/t.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${T}/m.json`, "--transport", `${T}/t.json`], { stdio: ["ignore", "pipe", "inherit"] });
kids.push(http); const [, p] = await started(http, /port=(\d+)/);
const got = {}; const result = Promise.withResolvers();
const col = createServer((req, res) => { let body = ""; req.on("data", (d) => (body += d)); req.on("end", () => {
  const what = req.url.split("/").pop(); got[what] = body ? JSON.parse(body) : true; if (what === "result") result.resolve(got.result);
  res.writeHead(200, { "access-control-allow-origin": "*", "cross-origin-resource-policy": "cross-origin" }); res.end(); }); });
await new Promise((r) => col.listen(0, "127.0.0.1", r));
const browser = await createRequire(path.join(ROOT, "x.js"))("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const tab = await browser.newPage();
const errs = []; tab.on("pageerror", (e) => errs.push(e.message)); tab.on("console", (m) => m.type() === "error" && errs.push(m.text()));
await tab.goto(`http://127.0.0.1:${p}/?post=${encodeURIComponent(`http://127.0.0.1:${col.address().port}/`)}&cine=1&origin=navigation`);
const r = await Promise.race([result.promise, new Promise((res) => setTimeout(() => res({ error: "no result in 60 s" }), 60000))]);
console.log(JSON.stringify({ posts: Object.keys(got), error: r.error, fillMs: r.fillMs, frames: Object.keys(r.sha ?? {}).length, checked: r.checked,
  boot: r.boot && Object.keys(r.boot).sort(), cine: r.cine && { ms: r.cine.ms, period: r.cine.period, draws: r.cine.draws?.length }, pageErrors: errs }));
await browser.close(); process.exit(0);
