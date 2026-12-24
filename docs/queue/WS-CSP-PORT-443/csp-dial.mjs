// The product page under the CSP deploy/nginx/entrypoint.sh writes, its ?client=ws dial watched.
// usage: node csp-dial.mjs <repo> <label> <WT_URL> <ws_url or ""> [WS_URL for web]
// nginx stands in as: the real entrypoint.sh run with its paths moved, envsubst done by perl over the same variables,
// and a Node HTTPS server on 443 answering the template's locations with its headers. The server is a TCP listener on
// 4433 that counts connections; the harness adds report-uri to the policy (NO_CSP=1 drops the header): the page's dial either reaches it or is refused by the CSP first.
import { execFileSync } from "node:child_process";
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync, copyFileSync, chmodSync, existsSync, statSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, extname } from "node:path";
import https from "node:https";
import net from "node:net";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");

const [repo, label, wtUrl, wsUrl, webWsUrl = ""] = process.argv.slice(2);
const T = mkdtempSync(join(tmpdir(), "csp-"));
for (const d of ["templates", "conf.d", "bin", "root"]) mkdirSync(join(T, d));
const ep = readFileSync(join(repo, "deploy/nginx/entrypoint.sh"), "utf8")
  .replaceAll("/etc/nginx/templates/", `${T}/templates/`).replaceAll("/etc/nginx/conf.d/", `${T}/conf.d/`);
writeFileSync(join(T, "entrypoint.sh"), ep);
for (const f of ["wt-pacs.conf.template", "visit-report.conf", "websocket.conf"]) copyFileSync(join(repo, "deploy/nginx", f), join(T, "templates", f));
writeFileSync(join(T, "bin/envsubst"), "#!/bin/sh\nexec perl -pe 'BEGIN { %k = map { s/[\\$\\{\\}]//gr => 1 } split / /, shift } s/\\$\\{(\\w+)\\}/exists $k{$1} ? $ENV{$1} : $&/ge' \"$1\"\n");
writeFileSync(join(T, "bin/nginx"), "#!/bin/sh\nexit 0\n");
chmodSync(join(T, "bin/envsubst"), 0o755); chmodSync(join(T, "bin/nginx"), 0o755);
const env = { PATH: `${T}/bin:${process.env.PATH}`, SERIES: "us_cine_smoke", WT_URL: wtUrl };
if (webWsUrl) env.WS_URL = webWsUrl;
execFileSync("sh", [join(T, "entrypoint.sh")], { env, stdio: ["ignore", "inherit", "inherit"] });
const conf = readFileSync(join(T, "conf.d/default.conf"), "utf8");
const csp = conf.match(/add_header Content-Security-Policy "([^"]+)"/)[1];

execFileSync("bash", [join(repo, "deploy/web-files.sh"), join(T, "root")], { stdio: "ignore" });
mkdirSync(join(T, "root/client/transport/ts/dist"), { recursive: true });
for (const f of ["session.js", "ws-session.js"]) copyFileSync(join(repo, "client/transport/ts/dist", f), join(T, "root/client/transport/ts/dist", f));
const transport = JSON.stringify({ wt_url: wtUrl, ...(wsUrl ? { ws_url: wsUrl } : {}), cert_sha256: "0".repeat(64), client: "ts" });
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-days", "1",
  "-subj", "/CN=pacs.example", "-keyout", join(T, "key.pem"), "-out", join(T, "cert.pem")], { stdio: "ignore" });

const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".wasm": "application/wasm" };
const headers = { "Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "require-corp",
  "Cross-Origin-Resource-Policy": "same-origin", ...(process.env.NO_CSP ? {} : { "Content-Security-Policy": `${csp}; report-uri /csp-report` }) };
const reports = [];
const web = https.createServer({ key: readFileSync(join(T, "key.pem")), cert: readFileSync(join(T, "cert.pem")) }, (req, res) => {
  const path = new URL(req.url, "https://x").pathname;
  let file = null, body = null;
  if (path === "/csp-report") { let b = ""; req.on("data", (c) => (b += c)); req.on("end", () => { const r = JSON.parse(b)["csp-report"]; reports.push(`${r["violated-directive"]} blocked ${r["blocked-uri"]} from ${r["source-file"]}`); res.writeHead(204).end(); }); return; }
  if (path === "/") file = join(T, "root/client/viewer/index.html");
  else if (path.startsWith("/client/")) file = join(T, "root", path);
  else if (path === "/series/metadata") file = join(repo, "fixtures/us_cine_smoke/us_cine_smoke.metadata.json");
  else if (path === "/wt/dev-transport.json") body = transport;
  if (file && (!existsSync(file) || !statSync(file).isFile())) file = null;
  if (!file && body === null) { res.writeHead(404, headers).end(); return; }
  res.writeHead(200, { ...headers, "Content-Type": body !== null ? "application/json" : (types[extname(file)] ?? "application/octet-stream") });
  res.end(body ?? readFileSync(file));
});
await new Promise((r) => web.listen(443, "127.0.0.1", r));
let reached = 0;
const server = net.createServer((s) => { reached++; s.destroy(); });
await new Promise((r) => server.listen(4433, "127.0.0.1", r));

const proxy = process.env.HTTPS_PROXY ? { proxy: { server: process.env.HTTPS_PROXY, bypass: "pacs.example" } } : {};
const browser = await chromium.launch({ ...proxy, args: ["--host-resolver-rules=MAP pacs.example 127.0.0.1", "--ignore-certificate-errors"] });
const page = await (await browser.newContext({ ignoreHTTPSErrors: true })).newPage();
const refused = [];
const all = [];
page.on("console", (m) => { all.push(m.text()); if (/Content Security Policy/.test(m.text())) refused.push(m.text()); });
page.on("worker", (w) => { all.push("worker " + w.url()); w.on("console", (m) => { all.push("w: " + m.text()); if (/Content Security Policy/.test(m.text())) refused.push(m.text()); }); });
page.on("pageerror", (e) => all.push("pageerror " + e.message));
page.on("request", (r) => all.push("req " + r.url()));
page.on("websocket", (w) => all.push("ws " + w.url()));
await page.goto("https://pacs.example/?client=ws", { waitUntil: "load" });
await page.waitForTimeout(4000);
const shown = (await page.locator("body").innerText()).slice(0, 400);
await browser.close(); web.close(); server.close();
console.log(JSON.stringify({ label, wt_url: wtUrl, ws_url: wsUrl || null, web_ws_url: webWsUrl || null,
  connect_src: csp.match(/connect-src ([^;]+)/)[1], csp: !process.env.NO_CSP, refused: [...refused, ...reports], reached_4433: reached, shown, ...(process.env.ALL ? { all } : {}) }));
