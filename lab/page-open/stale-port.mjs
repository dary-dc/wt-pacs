/**
 * A dialling link whose port went stale, in headless Chromium: the page must refuse it by name once the series' transport file
 * lands, whatever its dial did, and its downloader stops; a link to the served port, or a page from the list, with nothing listening dials on and says so. No series server:
 * an HTTPS host of this tree's client, one AV1 view's metadata and its transport file. docs/client/evidence/open-dial-first.md §1
 *
 *   NODE_PATH=$(npm root -g) node lab/page-open/stale-port.mjs [CLIENT_ROOT]
 *
 * CLIENT_ROOT (default this tree) holds the `client/` served, so another commit's can be checked: git worktree add.
 */
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import https from "node:https";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";

const { chromium } = createRequire(import.meta.url)("playwright");
const root = path.resolve(process.argv[2] ?? new URL("../..", import.meta.url).pathname);
const T = fs.mkdtempSync(path.join(os.tmpdir(), "stale-port-"));
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-days", "1", "-subj", "/CN=127.0.0.1",
  "-addext", "subjectAltName=IP:127.0.0.1", "-keyout", `${T}/key.pem`, "-out", `${T}/cert.pem`], { stdio: "ignore" });

const id = "s1-q8";
const meta = { frameCount: 24, width: 512, height: 512, bitsStored: 12, signed: false, codec: "av1", lossy: { q: 8, g: 8, depth: 10, bitsStored: 12 },
  sourceFingerprint: "0123456789abcdef", window: { center: 2048, width: 4096 } };
const SERVED = 4433;
const transport = { wt_url: `https://127.0.0.1:${SERVED}/id/${Buffer.from(id).toString("hex")}`, cert_sha256: "" };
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

const isDownloader = (w) => w.url().endsWith("/client/transport/downloader.js");

/** The page's status line once it says error, opened by a dialling link to `port` or from the list (no port), and how many downloaders still run a second later. */
async function opened(port) {
  const page = await browser.newPage({ ignoreHTTPSErrors: true });
  let downloaders = 0;
  page.on("worker", (w) => isDownloader(w) && (downloaders++, w.on("close", () => downloaders--)));
  const q = new URLSearchParams(port ? { series: id, port, n: 24, size: "512x512", bits: 12, lossy: "8.8.10.12", fp: meta.sourceFingerprint } : { series: id });
  await page.goto(`https://127.0.0.1:${host.address().port}/?${q}`);
  await page.waitForFunction(() => /error|dialling again/.test(document.getElementById("status").textContent), null, { timeout: 30000 }).catch(() => {});
  const status = await page.textContent("#status");
  await page.waitForTimeout(1000);
  const left = downloaders;
  await page.close();
  return { status, downloaders: left };
}

let failed = 0;
for (const [port, want, stopped] of [[4999, /error: refused: the link dials https:\/\/127\.0\.0\.1:4999\/.*open the series from the list again/, true], [SERVED, /server full or out of reach, dialling again: /, false], [null, /server full or out of reach, dialling again: /, false]]) {
  const { status, downloaders } = await opened(port);
  const ok = want.test(status) && (!stopped || downloaders === 0);
  failed += !ok;
  console.log(`${ok ? "ok" : "FAILED"}: ${port ? `link port ${port}` : "from the list"}, served ${SERVED}: ${status.slice(status.search(/error|server full/))}; downloaders left ${downloaders}`);
}
await browser.close();
host.close();
fs.rmSync(T, { recursive: true, force: true });
process.exit(failed ? 1 : 0);
