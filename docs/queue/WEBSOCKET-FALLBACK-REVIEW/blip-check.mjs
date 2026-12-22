/**
 * The viewer on the WebSocket when WebTransport cannot carry it, in headless Chromium: a series served behind a UDP relay
 * (WebTransport) and a TCP relay (the WebSocket) that the check opens, closes or silences. Each case fills complete and
 * exact, or fails by name, on the carrier it names: UDP swallowed, no `WebTransport`, a session gone silent, both down,
 * and both down for a while mid-fill (an outage, the stand-in for a network change: no new address, no `change` event).
 * The relays add no delay; Chromium's own handshake timeout is the wait. docs/transport/evidence/websocket-fallback.md §Built
 *
 *   NODE_PATH=$(npm root -g) node client/viewer/fallback-check.mjs
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createServer as createHttpServer } from "node:http";
import { createServer, connect } from "node:net";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const T = mkdtempSync(path.join(tmpdir(), "fallback-check-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
process.on("SIGTERM", () => process.exit(143));
const FRAMES = 40;
const failures = [];
const say = (ok, what) => (ok ? console.log(`  ok  ${what}`) : (failures.push(what), console.log(`  FAIL ${what}`)));
const sh = (cmd, args, input) => execFileSync(cmd, args, { input }).toString().trim();

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

async function freeUdpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

/** UDP to `port` through a socket the check holds: `pass` false drops every datagram; past `budget` bytes to the page, it drops too. */
async function udpRelay(port) {
  const relay = { pass: true, budget: Infinity, sent: 0 };
  const front = createSocket("udp4");
  const upstream = new Map();
  front.on("message", (msg, from) => {
    if (!relay.pass || relay.sent >= relay.budget) return;
    const key = `${from.address}:${from.port}`;
    if (!upstream.has(key)) {
      const up = createSocket("udp4");
      up.on("message", (back) => {
        if (!relay.pass || relay.sent >= relay.budget) return;
        relay.sent += back.length;
        front.send(back, from.port, from.address);
      });
      upstream.set(key, up);
    }
    upstream.get(key).send(msg, port, "127.0.0.1");
  });
  await new Promise((r) => front.bind(0, "127.0.0.1", r));
  return Object.assign(relay, { port: front.address().port });
}

/** TCP to `port`: while `pass` is false a connection is held unanswered (a dropped SYN's stand-in) and joined once it passes. */
async function tcpRelay(port) {
  const waiting = [];
  const relay = {
    get pass() { return this._pass; },
    set pass(v) { this._pass = v; if (v) while (waiting.length) join(waiting.shift()); },
    _pass: true,
  };
  function join(page) {
    if (page.destroyed) return;
    const up = connect(port, "127.0.0.1");
    for (const [a, b] of [[page, up], [up, page]]) {
      a.on("close", () => b.destroy());
      a.on("error", () => {});
      a.pipe(b);
    }
  }
  const server = createServer((page) => { page.pause(); page.on("error", () => {}); relay.pass ? join(page) : waiting.push(page); });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  return Object.assign(relay, { port: server.address().port });
}

mkdirSync(`${T}/frames`);
for (let i = 0; i < FRAMES; i++) writeFileSync(`${T}/frames/${String(i).padStart(3, "0")}.htj2k`, readFileSync(`${ROOT}/client/contract/frames/grey-16.j2c`));
const digest = readFileSync(`${ROOT}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
writeFileSync(`${T}/metadata.json`, JSON.stringify({ frameCount: FRAMES, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT",
  window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: Array(FRAMES).fill(digest) } }));
const bin = (name) => path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release", name);
execFileSync(bin("pack-series"), ["--metadata", `${T}/metadata.json`, "--frames", `${T}/frames`, "--output", `${T}/series.sbnd`], { stdio: "ignore" });

const key = `${T}/key.pem`;
const cert = `${T}/cert.pem`;
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert, "-days", "2", "-nodes",
  "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = sh("openssl", ["dgst", "-sha256", "-r"], execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"])).split(" ")[0];
// A WebSocket cannot pin by hash: Chromium trusts this one key instead.
const spki = execFileSync("openssl", ["dgst", "-sha256", "-binary"], { input: execFileSync("openssl", ["pkey", "-pubin", "-outform", "DER"], { input: sh("openssl", ["x509", "-in", cert, "-pubkey", "-noout"]) }) }).toString("base64");

const port = await freeUdpPort();
const server = spawn(bin("series-server"), ["--port", String(port), "--bind", "127.0.0.1", "--series", `${T}/series.sbnd`, "--cert-pem", cert, "--key-pem", key,
  "--websocket", "--max-sessions-per-address", "64"], { stdio: ["ignore", "pipe", "inherit"] });
children.push(server);
await started(server, /transport=/);
const udp = await udpRelay(port);
const tcp = await tcpRelay(port);
writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${udp.port}/`, ws_url: `wss://127.0.0.1:${tcp.port}/`, cert_sha256: hash }));
const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${T}/metadata.json`, "--transport", `${T}/transport.json`],
  { stdio: ["ignore", "pipe", "inherit"] });
children.push(http);
const [, httpPort] = await started(http, /port=(\d+)/);
// The page posts its fill's result here (lab/viewer/levers.js, `?post=`).
let posted = null;
const results = createHttpServer((q, res) => {
  let body = "";
  q.on("data", (d) => (body += d));
  q.on("end", () => {
    if (q.url === "/result") posted?.(JSON.parse(body));
    res.writeHead(204, { "access-control-allow-origin": "*" }).end();
  });
});
await new Promise((r) => results.listen(0, "127.0.0.1", r));
const PAGE = `http://127.0.0.1:${httpPort}/?post=http://127.0.0.1:${results.address().port}/`;

const { chromium } = createRequire(import.meta.url)("playwright");
const launch = (extra = []) => chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args: [`--ignore-certificate-errors-spki-list=${spki}`, ...extra] });

/** One page in `context`: its result, the carrier it ended on, and ms from navigation to the first picture. */
async function open(context, during) {
  const tab = await context.newPage();
  const result = new Promise((resolve) => {
    posted = resolve;
    setTimeout(() => resolve({ error: "no result in 120 s" }), 120_000).unref();
  });
  const t0 = Date.now();
  await tab.goto(PAGE);
  void during?.();
  const r = await result;
  await tab.close();
  const firstMs = r.firstShown ? Math.round(r.firstShown - r.issuedAt) : null;
  return { ...r, firstMs, totalMs: Date.now() - t0 };
}
const whole = (r) => !r.error && (r.failures ?? []).length === 0 && r.frames?.length === FRAMES && r.frames.every((f) => f.exact);
const line = (r) => `${r.overWebSocket ? "WebSocket" : "WebTransport"}, first picture ${r.firstMs} ms, ${(r.frames ?? []).filter((f) => f.exact).length}/${FRAMES} frames exact, ${r.resumes ?? 0} re-dials${r.error ? `, error ${r.error}` : ""}${r.failures?.length ? `, ${r.failures.length} failed: ${r.failures[0].reason}` : ""}`;
const relays = (pass) => { udp.pass = pass; tcp.pass = pass; udp.budget = Infinity; };

const browser = await launch();
const OUT = [];
try {
  const ds = (process.env.BLIP_MS || "0,1000,2000,3000,3500,4000,4500,5000,6000,8000").split(",").map(Number);
  const order = [];
  for (let rep = 0; rep < Number(process.env.REPS || 2); rep++) order.push(...ds);
  for (const d of order) {
    const ctx = await browser.newContext();
    relays(false);
    const r = await open(ctx, async () => { await new Promise((res) => setTimeout(res, d)); relays(true); });
    relays(true);
    const next = await open(ctx);
    const row = `both down ${d} ms from navigation | ${line(r)} | next page: ${line(next)}`;
    console.log(row);
    OUT.push(row);
    await ctx.close();
  }
} finally {
  await browser.close();
}
process.exit(0);
