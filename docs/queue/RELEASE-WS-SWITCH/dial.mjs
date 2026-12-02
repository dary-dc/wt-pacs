// Interleaved ABBA: the default page's navigation to its first QUIC datagram, parent (A) against the branch (B).
import { createSocket } from "node:dgram";
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
const [A, B, ROUNDS] = [process.argv[2], process.argv[3], Number(process.argv[4] ?? 20)];
const udp = createSocket("udp4"); let hit = null;
udp.on("message", () => (hit ??= performance.now()));
await new Promise((r) => udp.bind(0, "127.0.0.1", r));
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".wasm": "application/wasm" };
function host(root) {
  const s = createServer(async (req, res) => {
    const url = new URL(req.url, "http://x").pathname;
    const headers = { "Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "require-corp", "Cross-Origin-Resource-Policy": "same-origin" };
    let body = null;
    if (url === "/series/metadata") body = JSON.stringify({ frameCount: 2, codec: "htj2k" });
    else if (url === "/wt/dev-transport.json") body = JSON.stringify({ wt_url: `https://127.0.0.1:${udp.address().port}/`, cert_sha256: "0".repeat(64) });
    else if (url.startsWith("/client/") || url === "/") body = await readFile(path.join(root, url === "/" ? "client/viewer/index.html" : url)).catch(() => null);
    if (body === null) return res.writeHead(404, headers).end();
    res.writeHead(200, { ...headers, "Content-Type": TYPES[path.extname(url)] ?? "text/html" }).end(body);
  });
  return new Promise((r) => s.listen(0, "127.0.0.1", () => r(s)));
}
const hosts = { A: await host(A), B: await host(B) };
const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch();
const rows = [];
for (let i = 0; i < ROUNDS; i++) for (const arm of i % 2 ? ["B", "A", "A", "B"] : ["A", "B", "B", "A"]) {
  const ctx = await browser.newContext(); const tab = await ctx.newPage();
  hit = null; const t0 = performance.now();
  await tab.goto(`http://127.0.0.1:${hosts[arm].address().port}/`);
  while (hit === null && performance.now() - t0 < 10000) await new Promise((r) => setTimeout(r, 2));
  rows.push({ round: i, arm, dialMs: hit === null ? null : +(hit - t0).toFixed(1) });
  console.log(JSON.stringify(rows.at(-1)));
  await ctx.close();
}
await browser.close(); udp.close(); for (const h of Object.values(hosts)) h.close();
