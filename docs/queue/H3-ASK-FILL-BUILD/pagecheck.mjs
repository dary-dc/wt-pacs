// A function check of h3/index.html's S arms (sAsk Sa and Sb, sFill K1 K4 Sf g4) in real Chromium against a local paced
// HTTP/2 server: not h3, not the host, no number. Usage: node pagecheck.mjs <repo> <certdir>
import http2 from "node:http2";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import path from "node:path";
import { createRequire } from "node:module";
const [repo, certs] = process.argv.slice(2);
const require = createRequire(path.join(repo, "package.json"));
const { chromium } = require("playwright");
const { rangeParts, fillRequests, IN_FLIGHT, askVoid, framesVoid } = await import(path.join(repo, "lab/net-client/h3-cells.mjs"));

const FRAME = 200_000;
const frames = [...Array(16).keys()].map((i) => Buffer.from(Uint8Array.from({ length: FRAME + 97 * i }, (_, k) => (i * 31 + k * 7) % 251)));
const all = Buffer.concat(frames);
const f40 = Buffer.from(Uint8Array.from({ length: 150_000 }, (_, k) => (k * 13) % 251));
const sha = (b) => createHash("sha256").update(b).digest("hex");
const manifest = { frames: [] };
for (let i = 0, at = 0; i < 16; at += frames[i].length, i++) manifest.frames.push({ offset: at, length: frames[i].length, sha256: sha(frames[i]) });
const files = { "/h3/data/x/all": all, "/h3/data/x/f/040": f40, ...Object.fromEntries(frames.map((f, i) => [`/h3/data/x/f/${String(i).padStart(3, "0")}`, f])) };
const log = [];

const server = http2.createSecureServer({ key: readFileSync(`${certs}/key.pem`), cert: readFileSync(`${certs}/cert.pem`) });
server.on("stream", (stream, headers) => {
  const p = headers[":path"].split("?")[0];
  if (p === "/h3/" || p === "/h3/ask.js" || p === "/h3/session.js") {
    const file = p === "/h3/" ? "lab/net-client/h3/index.html" : p === "/h3/ask.js" ? "lab/net-client/h3/ask.js" : "client/transport/ts/dist/session.js";
    stream.respond({ ":status": 200, "content-type": p === "/h3/" ? "text/html" : "text/javascript" });
    return stream.end(readFileSync(path.join(repo, file)));
  }
  const whole = files[p];
  if (!whole) return stream.respond({ ":status": 404 }), stream.end();
  const m = headers.range?.match(/^bytes=(\d+)-(\d+)$/);
  const body = m ? whole.subarray(Number(m[1]), Number(m[2]) + 1) : whole;
  stream.respond({ ":status": m ? 206 : 200, ...(m ? { "content-range": `bytes ${m[1]}-${m[2]}/${whole.length}` } : {}), "cache-control": "no-store" });
  const entry = { p, range: headers.range ?? null, sent: 0, closedEarly: false };
  log.push(entry);
  let at = 0;
  const timer = setInterval(() => {
    if (stream.destroyed || stream.closed) return clearInterval(timer), (entry.closedEarly = at < body.length);
    const chunk = body.subarray(at, at + 16_384);
    at += chunk.length;
    entry.sent = at;
    stream.write(chunk);
    if (at >= body.length) clearInterval(timer), stream.end();
  }, 20);
  stream.on("close", () => (entry.closedEarly = at < body.length));
});
await new Promise((ok) => server.listen(0, "127.0.0.1", ok));
const origin = `https://127.0.0.1:${server.address().port}`;

const browser = await chromium.launch({ args: ["--ignore-certificate-errors"] });
const page = await browser.newPage();
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
await page.goto(`${origin}/h3/`);
await page.waitForFunction(() => globalThis.__ready, null, { timeout: 30_000 });
const parts = rangeParts(manifest, 0, 15);
const fill = { url: `${origin}/h3/data/x/all`, from: 0, ends: parts.map((p) => p.end) };
const hashes = Object.fromEntries(manifest.frames.map((f, i) => [i, f.sha256]));
const out = { errors };
for (const arm of ["Sa", "Sb"]) {
  log.length = 0;
  const r = await page.evaluate(([a, f, p, q]) => sAsk(a, f, p, q, 2000), [arm, fill, parts, { url: `${origin}/h3/data/x/f/040`, i: 40 }]);
  out[arm] = {
    void: askVoid(r) ?? framesVoid(r.frames, hashes) ?? framesVoid([r.asked], { 40: sha(f40) }),
    askMs: Math.round(r.asked.at - r.ask), fillMs: Math.round(Math.max(...r.frames.map((f) => f.at)) - r.fillAsk),
    frame40BeforeFrame15: r.asked.at < r.frames[15].at, lateBytes: r.lateBytes, rest: r.rest,
    server: log.map((e) => ({ ...e })),
  };
}
for (const arm of ["K1", "K4", "Sf", "g4"]) {
  log.length = 0;
  const reqs = fillRequests(arm, manifest, (i) => `${origin}/h3/data/x/f/${String(i).padStart(3, "0")}`, `${origin}/h3/data/x/all`);
  const r = await page.evaluate(([q, k]) => sFill(q, k), [reqs, IN_FLIGHT[arm]]);
  out[arm] = { void: framesVoid(r.frames, hashes), fillMs: Math.round(Math.max(...r.frames.map((f) => f.at)) - r.ask),
    frame0Ms: Math.round(r.frames[0].at - r.ask), mostInFlight: r.mostInFlight, statuses: [...new Set(r.statuses)], requests: log.length };
}
out.protocol = await page.evaluate(() => performance.getEntriesByType("resource").map((e) => e.nextHopProtocol).at(-1));
console.log(JSON.stringify(out, null, 1));
await browser.close();
server.close();
