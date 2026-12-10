// sStreams on loopback: sixteen bodies over HTTP/1.1 from a local server, each frame's hash and every chunk's arrival.
import { createServer } from "node:http";
import { readFileSync } from "node:fs";
import { createHash, randomBytes } from "node:crypto";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const page = readFileSync("/home/user/wt-pacs/lab/net-client/h3/index.html");
const bodies = [...Array(16).keys()].map(() => randomBytes(77_600));
const server = createServer((req, res) => {
  const m = /^\/f\/(\d+)/.exec(req.url);
  if (req.url === "/session.js") { res.setHeader("content-type", "text/javascript"); return res.end(readFileSync("/home/user/wt-pacs/client/transport/ts/dist/session.js")); }
  if (req.url === "/ask.js") { res.setHeader("content-type", "text/javascript"); return res.end(readFileSync("/home/user/wt-pacs/lab/net-client/h3/ask.js")); }
  if (!m) { res.setHeader("content-type", "text/html"); return res.end(page); }
  const b = bodies[Number(m[1])];
  res.write(b.subarray(0, 40_000));
  setTimeout(() => res.end(b.subarray(40_000)), 20);
});
await new Promise((ok) => server.listen(0, "127.0.0.1", ok));
const base = `http://localhost:${server.address().port}`;
const browser = await chromium.launch();
const p = await browser.newPage();
await p.goto(`${base}/`);
await p.waitForFunction(() => globalThis.__ready);
const r = await p.evaluate(([u]) => sStreams(u), [[...Array(16).keys()].map((i) => `${base}/f/${i}`)]);
const ok = r.frames.every((f, i) => f.at && f.sha256 === createHash("sha256").update(bodies[i]).digest("hex"));
const chunks = r.streams.map((s) => s.chunks.length);
console.log(JSON.stringify({ hashesRight: ok, chunksPerStream: chunks, lastMs: Math.max(...r.frames.map((f) => f.at)) - r.ask }));
await browser.close();
server.close();
process.exit(ok && chunks.every((n) => n >= 2) ? 0 : 1);
