// The page's checks in desktop Chromium, served by serve.py with its echo: exits 0 when both pages are isolated
// and every WebSocket size comes back exact. Usage: node smoke.mjs [OUT.json]
import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");

const PORT = 8461, ECHO = 8462;
const server = spawn("python3", [new URL("serve.py", import.meta.url).pathname, "--port", PORT, "--echo-port", ECHO], { stdio: ["ignore", "pipe", "inherit"] });
await new Promise((resolve) => server.stdout.once("data", resolve));
const browser = await chromium.launch();
const rows = [];
try {
  for (const prefix of ["coop", "dip"]) {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${PORT}/${prefix}/index.html?ws=ws://127.0.0.1:${ECHO}/`);
    rows.push(await page.waitForFunction(() => globalThis.probeRow, null, { timeout: 180_000 }).then((h) => h.jsonValue()));
    await page.close();
  }
} finally {
  await browser.close();
  server.kill();
}
if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify(rows, null, 1));
let ok = true;
for (const row of rows) {
  const ws = Array.isArray(row.webSocket) ? row.webSocket : [];
  const exact = ws.length === 4 && ws.every((r) => r.exact);
  ok &&= row.capabilities.crossOriginIsolated && exact;
  console.log(new URL(row.location).pathname, JSON.stringify(row.capabilities));
  for (const r of ws) console.log(`  ws ${r.size} B exact=${r.exact} rtt=${r.roundTripMedianMs?.toFixed(2)} ms burst=${r.burst?.mbPerS.toFixed(0)} MB/s`);
  if (!ws.length) console.log("  ws", JSON.stringify(row.webSocket));
  console.log("  messagePort", JSON.stringify(row.messagePort));
}
process.exit(ok ? 0 : 1);
