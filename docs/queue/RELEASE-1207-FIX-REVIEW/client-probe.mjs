/**
 * Which transport client a page loads when the host's transport file names `client: "wasm"`, as `CLIENT=wasm` writes it
 * (deploy/server-start.sh), opened by today's link and by a dialling link; and, as every deploy writes it, `client: "ts"`.
 * No series server: the page fails its connect; what is read is which client module it requested first and the status.
 *
 * RELEASE-1207-FIX-REVIEW adds an optional third argument, a `?client=` on both links (docs/CLIENTS.md §Choosing the client).
 *
 *   NODE_PATH=$(npm root -g) node client-probe.mjs CLIENT_ROOT [wasm|ts] [ts|wasm|ws]
 */
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import https from "node:https";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";

const { chromium } = createRequire(import.meta.url)("playwright");
const root = path.resolve(process.argv[2]);
const T = fs.mkdtempSync(path.join(os.tmpdir(), "client-probe-"));
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-days", "1", "-subj", "/CN=127.0.0.1",
  "-addext", "subjectAltName=IP:127.0.0.1", "-keyout", `${T}/key.pem`, "-out", `${T}/cert.pem`], { stdio: "ignore" });
const id = "s1-q8";
const meta = { frameCount: 24, width: 512, height: 512, bitsStored: 12, signed: false, codec: "av1", lossy: { q: 8, g: 8, depth: 10, bitsStored: 12 },
  sourceFingerprint: "0123456789abcdef", window: { center: 2048, width: 4096 } };
const transport = { wt_url: `https://127.0.0.1:4433/id/${Buffer.from(id).toString("hex")}`, cert_sha256: "", client: process.argv[3] ?? "wasm" };
const types = { ".js": "text/javascript", ".wasm": "application/wasm", ".html": "text/html" };
const isolated = { "cross-origin-opener-policy": "same-origin", "cross-origin-embedder-policy": "require-corp", "cross-origin-resource-policy": "same-origin" };
const host = https.createServer({ key: fs.readFileSync(`${T}/key.pem`), cert: fs.readFileSync(`${T}/cert.pem`) }, (req, res) => {
  const p = new URL(req.url, "https://h").pathname;
  const file = p === "/" ? "client/viewer/index.html" : p.startsWith("/client/") ? p.slice(1) : null;
  const body = p === `/series/${id}/metadata` ? JSON.stringify(meta) : p === `/wt/${id}/dev-transport.json` ? JSON.stringify(transport)
    : file && fs.existsSync(path.join(root, file)) ? fs.readFileSync(path.join(root, file)) : null;
  res.writeHead(body === null ? 404 : 200, { "content-type": types[path.extname(file ?? "")] ?? "application/json", ...isolated });
  res.end(body ?? undefined);
});
await new Promise((r) => host.listen(0, "127.0.0.1", r));
const browser = await chromium.launch({ args: ["--ignore-certificate-errors"] });
const asks = process.argv[4] ? { client: process.argv[4] } : {};
for (const [name, extra] of [["today's link", asks], ["dialling link", { port: 4433, n: 24, size: "512x512", bits: 12, lossy: "8.8.10.12", fp: meta.sourceFingerprint, ...asks }]]) {
  const page = await browser.newPage({ ignoreHTTPSErrors: true });
  const asked = [];
  page.on("request", (r) => /transport\/(ts\/dist\/(ws-)?session|wasm\/)/.test(r.url()) && asked.push(new URL(r.url()).pathname));
  await page.goto(`https://127.0.0.1:${host.address().port}/?${new URLSearchParams({ series: id, ...extra })}`);
  await page.waitForFunction(() => document.getElementById("status").textContent.includes("error"), null, { timeout: 20000 }).catch(() => {});
  const status = await page.textContent("#status");
  console.log(`file names ${transport.client}${asks.client ? `, ?client=${asks.client}` : ""}, ${name}: client files asked ${JSON.stringify([...new Set(asked)])}; status ${JSON.stringify(status.slice(status.indexOf("error")))}`);
  await page.close();
}
await browser.close();
host.close();
fs.rmSync(T, { recursive: true, force: true });
