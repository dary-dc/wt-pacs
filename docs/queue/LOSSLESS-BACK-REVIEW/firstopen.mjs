// LOSSLESS-BACK-REVIEW: the first open against an address that never answers (UDP dropped, no ICMP): how long until the page is told.
// Usage: NODE_PATH=$(npm root -g) node firstopen.mjs <client checkout> HTTP_PORT ADDR
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";
const { chromium } = createRequire(process.env.NODE_PATH + "/")("playwright");
const [www, HP, ADDR] = process.argv.slice(2);
const hash = JSON.parse(readFileSync(`${www}/client/dev-transport.json`, "utf8")).cert_sha256;
const http = spawn("python3", ["-m", "http.server", HP, "--bind", "127.0.0.1", "--directory", www], { stdio: "ignore" });
await new Promise((r) => setTimeout(r, 1000));
const b = await chromium.launch();
const p = await b.newPage();
await p.goto(`http://127.0.0.1:${HP}/client/transport/`);
const out = await p.evaluate(async ([hash, ADDR]) => {
  const wire = []; const t0 = performance.now();
  new BroadcastChannel("probe").onmessage = (m) => wire.push(`${Math.round(performance.now() - t0)} ${m.data}`);
  const { DownloaderClient } = await import("/client/transport/consumer.js");
  try { await DownloaderClient.connect(`https://${ADDR}/`, hash, { decode: false, decoders: 0, transport: "/client/transport/ts/dist/probe-wrap.js" }); return `opened?? ${wire}`; }
  catch (e) { return `told after ${Math.round(performance.now() - t0)} ms: ${String(e?.message ?? e).slice(0, 80)}; dials ${wire.join(", ")}`; }
}, [hash, ADDR]);
console.log(out);
http.kill(); await b.close(); process.exit(0);
