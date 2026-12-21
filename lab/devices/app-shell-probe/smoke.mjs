// The page's checks in desktop Chromium, served by serve.py with its echo, the app's two message carriers stood in
// for by page-side echoes. Exits 0 when both pages are isolated, the stream arrives in chunks before its end, every
// size comes back exact, and a run whose echoes change one byte reads exact: false for every size.
// Usage: node smoke.mjs [OUT.json]
import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");

const PORT = 8461, ECHO = 8462;
const STREAM_BYTES = 16 * (64 << 10);

function standInEchoes(corrupt) {
  const echo = (buffer) => {
    const copy = buffer.slice(0);
    if (corrupt) new Uint8Array(copy)[copy.byteLength >> 1] ^= 1;
    return copy;
  };
  const channel = new MessageChannel();
  channel.port2.onmessage = (e) => e.data instanceof ArrayBuffer && channel.port2.postMessage(echo(e.data));
  addEventListener("DOMContentLoaded", () => postMessage("echo-port", "*", [channel.port1]));
  globalThis.probeEcho = { postMessage(buffer) {
    if (buffer instanceof ArrayBuffer) setTimeout(() => this.onmessage?.({ data: echo(buffer) }));
  } };
}

const server = spawn("python3", [new URL("serve.py", import.meta.url).pathname, "--port", PORT, "--echo-port", ECHO], { stdio: ["ignore", "pipe", "inherit"] });
await new Promise((resolve) => server.stdout.once("data", resolve));
const browser = await chromium.launch();
const loads = [
  { path: "coop/index.html", ws: true, corrupt: false },
  { path: "dip/index.html", ws: true, corrupt: false },
  { path: "dip/index.html", ws: false, corrupt: true },
];
const rows = [];
try {
  for (const load of loads) {
    const page = await browser.newPage();
    await page.addInitScript(standInEchoes, load.corrupt);
    await page.goto(`http://127.0.0.1:${PORT}/${load.path}${load.ws ? `?ws=ws://127.0.0.1:${ECHO}/` : ""}`);
    rows.push(await page.waitForFunction(() => globalThis.probeRow, null, { timeout: 180_000 }).then((h) => h.jsonValue()));
    await page.close();
  }
} finally {
  await browser.close();
  server.kill();
}
if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify(rows, null, 1));
const carriers = (row) => (row.webSocket === "no echo URL" ? [] : ["webSocket"]).concat("messagePort", "replyProxy");
let ok = true;
rows.forEach((row, i) => {
  const s = row.stream;
  const streamed = s.bytes === STREAM_BYTES && s.chunks.length > 1 && s.chunks[0].atMs < s.endMs / 2;
  ok &&= row.capabilities.crossOriginIsolated && streamed;
  console.log(new URL(row.location).pathname, loads[i].corrupt ? "(one byte changed)" : "", JSON.stringify(row.capabilities));
  console.log(`  stream ${s.bytes} B in ${s.chunks?.length} reads, first at ${s.chunks?.[0]?.atMs.toFixed(0)} ms, end at ${s.endMs?.toFixed(0)} ms`);
  for (const name of carriers(row)) {
    const sizes = Array.isArray(row[name]) ? row[name] : [];
    ok &&= sizes.length === 4 && sizes.every((r) => r.exact === !loads[i].corrupt);
    for (const r of sizes) console.log(`  ${name} ${r.size} B exact=${r.exact} rtt=${r.roundTripMedianMs?.toFixed(2)} ms burst=${r.burst?.mbPerS.toFixed(0)} MB/s`);
    if (!sizes.length) console.log(`  ${name}`, JSON.stringify(row[name]));
  }
});
process.exit(ok ? 0 : 1);
