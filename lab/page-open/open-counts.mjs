/**
 * What the product's page fetches and runs from the link to its first picture and to the fill's end, counted, not timed:
 * every request in every realm (page and workers) with its bytes and whether it came off the wire, the JavaScript each
 * realm ran before the first picture (V8's precise coverage), and the series server's datagrams (strace). The page is the
 * product's, unmodified and with no lab parameter; the first picture and the fill's end are read off its own status line.
 * The page: claude/work-ledger:docs/queue/WASTE-OPEN/page.md; rows: lab/page-open/rows/open-counts-2026-12-22.json
 *
 *   NODE_PATH=$(npm root -g) node lab/page-open/open-counts.mjs OUT_DIR [ROUNDS]
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import fs from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import zlib from "node:zlib";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const OUT = path.resolve(process.argv[2] ?? "open-counts");
const ROUNDS = Number(process.argv[3] ?? 3);
const N = 24;
const T = fs.mkdtempSync(path.join(os.tmpdir(), "open-counts-"));
const kids = [];
const hostLog = [];
process.on("exit", () => { for (const k of kids) k.kill("SIGKILL"); fs.rmSync(T, { recursive: true, force: true }); });
fs.mkdirSync(OUT, { recursive: true });

function series() {
  fs.mkdirSync(`${T}/frames`);
  const d = fs.readFileSync(`${ROOT}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
  for (let i = 0; i < N; i++) fs.copyFileSync(`${ROOT}/client/contract/frames/grey-16.j2c`, `${T}/frames/${String(i).padStart(3, "0")}.htj2k`);
  fs.writeFileSync(`${T}/metadata.json`, JSON.stringify({ frameCount: N, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT",
    window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: Array(N).fill(d) } }));
  execFileSync(`${ROOT}/target/release/pack-series`, ["--metadata", `${T}/metadata.json`, "--frames", `${T}/frames`, "--output", `${T}/s.sbnd`], { stdio: "ignore" });
  return `${T}/s.sbnd`;
}

const lines = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

async function serve(sbnd, straceOut) {
  const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  const server = spawn("strace", ["-f", "-qq", "-e", "trace=sendmsg,sendmmsg,sendto,recvmsg,recvmmsg,recvfrom", "-e", "signal=none", "-o", straceOut,
    `${ROOT}/target/release/series-server`, "--port", String(port), "--bind", "127.0.0.1", "--series", sbnd, "--cert-pem", cert, "--key-pem", key,
    "--max-sessions-per-address", "64"], { stdio: ["ignore", "pipe", "inherit"] });
  kids.push(server);
  await lines(server, /transport=/);
  fs.writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
  const http = spawn("python3", [`${ROOT}/server/dev-server.py`, "--port", "0", "--metadata", `${T}/metadata.json`, "--transport", `${T}/transport.json`, "--log-requests"], { stdio: ["ignore", "pipe", "inherit"], cwd: ROOT });
  kids.push(http);
  const [, p] = await lines(http, /port=(\d+)/);
  let partial = "";
  http.stdout.on("data", (d) => { const l = (partial + d).split("\n"); partial = l.pop(); hostLog.push(...l.filter((x) => /^(GET|POST|HEAD) /.test(x))); });
  return `http://127.0.0.1:${p}/`;
}

/** A browser on its own profile, driven over raw CDP so every worker is attached, paused, and covered from its first line. */
async function browser(profile) {
  const chrome = createRequire(import.meta.url)("playwright").chromium.executablePath();
  const b = spawn(chrome, ["--headless=new", "--no-sandbox", "--no-first-run", "--remote-debugging-port=0", `--user-data-dir=${profile}`,
    "--window-size=1024,768", "--enable-unsafe-swiftshader", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  kids.push(b);
  const exited = new Promise((r) => b.once("exit", r));
  const [, ws] = await new Promise((resolve) => { let e = ""; b.stderr.on("data", (d) => { e += d; const m = /DevTools listening on (\S+)/.exec(e); if (m) resolve(m); }); });
  const sock = new WebSocket(ws);
  await new Promise((r) => sock.addEventListener("open", r));
  let id = 0;
  const pending = new Map();
  const handlers = [];
  sock.addEventListener("message", (e) => {
    const m = JSON.parse(e.data);
    if (m.id && pending.has(m.id)) { const [res, rej] = pending.get(m.id); pending.delete(m.id); m.error ? rej(new Error(m.error.message)) : res(m.result); }
    else for (const h of handlers) h(m);
  });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => {
    pending.set(++id, [res, rej]);
    sock.send(JSON.stringify({ id, method, params, ...(sessionId && { sessionId }) }));
  });
  return { send, on: (h) => handlers.push(h), close: async () => { send("Browser.close").catch(() => {}); await exited; } };
}

async function visit(url, profile, straceOut) {
  const cdp = await browser(profile);
  const requests = new Map();
  const sessions = new Map();
  const logs = [];
  const prepare = async (sessionId, type) => {
    sessions.set(sessionId, type);
    await Promise.all([cdp.send("Network.enable", {}, sessionId), cdp.send("Profiler.enable", {}, sessionId), cdp.send("Runtime.enable", {}, sessionId)]);
    await cdp.send("Profiler.startPreciseCoverage", { callCount: false, detailed: true }, sessionId);
    await cdp.send("Target.setAutoAttach", { autoAttach: true, waitForDebuggerOnStart: true, flatten: true }, sessionId);
  };
  cdp.on((m) => {
    const p = m.params ?? {};
    const key = p.requestId && `${m.sessionId}:${p.requestId}`;
    if (m.method === "Target.attachedToTarget") {
      prepare(p.sessionId, p.targetInfo.type).then(() => cdp.send("Runtime.runIfWaitingForDebugger", {}, p.sessionId)).catch(() => {});
    } else if (m.method === "Network.requestWillBeSent") {
      const r = requests.get(key);
      if (r?.redirect) return;
      requests.set(key, { url: p.request.url, realm: sessions.get(m.sessionId), type: p.type, initiator: p.initiator?.type, purpose: p.request.headers?.Purpose ?? null, wire: true, bytes: 0, status: null });
    } else if (m.method === "Network.requestServedFromCache") {
      if (requests.has(key)) requests.get(key).wire = false;
    } else if (m.method === "Network.responseReceived") {
      const r = requests.get(key);
      if (r) Object.assign(r, { status: p.response.status, at: p.timestamp, wire: r.wire && !p.response.fromDiskCache && !p.response.fromPrefetchCache && !p.response.fromServiceWorker, protocol: p.response.protocol });
    } else if (m.method === "Network.loadingFinished") {
      const r = requests.get(key);
      if (r) r.bytes = p.encodedDataLength;
    } else if (m.method === "Runtime.consoleAPICalled" || m.method === "Log.entryAdded") {
      logs.push(m.method === "Log.entryAdded" ? `${p.entry.level}: ${p.entry.text}` : `${p.type}: ${p.args.map((a) => a.value ?? a.description).join(" ")}`);
    }
  });
  const { targetId } = await cdp.send("Target.createTarget", { url: "about:blank" });
  const { sessionId: page } = await cdp.send("Target.attachToTarget", { targetId, flatten: true });
  await prepare(page, "page");
  await cdp.send("Log.enable", {}, page);
  const sent0 = datagrams(straceOut);
  const host0 = hostLog.length;
  await cdp.send("Page.navigate", { url }, page);
  const status = async () => (await cdp.send("Runtime.evaluate", { expression: "document.getElementById('status')?.textContent ?? ''", returnByValue: true }, page)).result.value;
  const until = async (re, ms) => { for (const end = Date.now() + ms; Date.now() < end; await new Promise((r) => setTimeout(r, 20))) { const s = await status(); if (re.test(s) || /error:/.test(s)) return s; } return status(); };
  const first = await until(/first picture \d+ ms/, 60000);
  const snapshot = async () => {
    const coverage = [];
    for (const [s, type] of sessions) {
      const c = await cdp.send("Profiler.takePreciseCoverage", {}, s).catch(() => null);
      if (c) for (const sc of c.result) if (sc.url) coverage.push({ realm: type, url: sc.url, ranges: sc.functions.flatMap((f) => f.ranges) });
    }
    return { requests: [...requests.values()].map((r) => ({ ...r })), coverage, datagrams: datagrams(straceOut).minus(sent0), host: hostLog.slice(host0) };
  };
  const atFirst = await snapshot();
  const fill = await until(/fill \d+ ms/, 60000);
  const atFill = await snapshot();
  await cdp.close();
  return { first, fill, atFirst, atFill, logs };
}

function datagrams(file) {
  const c = { sent: 0, sentBytes: 0, received: 0, receivedBytes: 0 };
  const text = fs.existsSync(file) ? fs.readFileSync(file, "utf8") : "";
  for (const l of text.split("\n")) {
    const m = /\b(send|recv)(msg|mmsg|to|from)\(.*\) = (\d+)/.exec(l);
    if (!m) continue;
    const n = Number(m[3]);
    if (m[2] === "mmsg") {
      const lens = [...l.matchAll(/msg_len=(\d+)/g)].map((x) => Number(x[1]));
      if (m[1] === "send") { c.sent += n; c.sentBytes += lens.reduce((a, b) => a + b, 0); } else { c.received += n; c.receivedBytes += lens.reduce((a, b) => a + b, 0); }
    } else if (m[1] === "send") { c.sent += 1; c.sentBytes += n; } else { c.received += 1; c.receivedBytes += n; }
  }
  return { ...c, minus: (o) => ({ sent: c.sent - o.sent, sentBytes: c.sentBytes - o.sentBytes, received: c.received - o.received, receivedBytes: c.receivedBytes - o.receivedBytes }) };
}

/** Bytes of a script that ran: V8's block ranges, count > 0 inside a function counted, its count-0 blocks taken out. */
function usedBytes(entries, size) {
  const used = new Uint8Array(size);
  for (const e of entries) for (const r of e.ranges.sort((a, b) => (a.endOffset - a.startOffset) < (b.endOffset - b.startOffset) ? 1 : -1)) used.fill(r.count > 0 ? 1 : 0, r.startOffset, Math.min(r.endOffset, size));
  return used.reduce((a, b) => a + b, 0);
}

function summary(snap, url) {
  const origin = new URL(url).origin;
  const files = new Map();
  for (const r of snap.requests) {
    const p = r.url.startsWith(origin) ? r.url.slice(origin.length).split("?")[0] : r.url;
    const f = files.get(p) ?? { path: p, asks: 0, wire: 0, cache: 0, realms: new Set(), purposes: new Set() };
    f.asks += 1; r.wire ? (f.wire += 1) : (f.cache += 1); f.realms.add(r.realm); if (r.purpose) f.purposes.add(r.purpose); if (r.type) f.purposes.add(r.type);
    files.set(p, f);
  }
  const byUrl = new Map();
  for (const c of snap.coverage) byUrl.set(c.url, [...(byUrl.get(c.url) ?? []), c]);
  const rows = [];
  for (const f of files.values()) {
    const local = path.join(ROOT, f.path);
    const raw = f.path.startsWith("/") && fs.existsSync(local) && fs.statSync(local).isFile() ? fs.readFileSync(local) : null;
    const cov = byUrl.get(`${origin}${f.path}`) ?? [];
    rows.push({ path: f.path, asks: f.asks, wire: f.wire, cache: f.cache, realms: [...f.realms].join("+"), as: [...f.purposes].join("+"),
      bytes: raw?.length ?? null, gzip: raw ? zlib.gzipSync(raw, { level: 6 }).length : null,
      ranInRealms: cov.length, usedBytes: raw && cov.length && /\.m?js$/.test(f.path) ? usedBytes(cov, raw.length) : null });
  }
  return rows.sort((a, b) => a.path.localeCompare(b.path));
}

for (const f of execFileSync("git", ["ls-files", "client", "lab"], { cwd: ROOT }).toString().split("\n").filter(Boolean)) {
  const hourAgo = new Date(Date.now() - 2 * 3600e3);
  if (fs.existsSync(`${ROOT}/${f}`) && fs.statSync(`${ROOT}/${f}`).mtime > hourAgo) fs.utimesSync(`${ROOT}/${f}`, hourAgo, hourAgo);
}
const sbnd = series();
const straceOut = `${T}/strace.txt`;
const url = await serve(sbnd, straceOut);
const results = [];
for (let round = 0; round < ROUNDS; round++) {
  const profile = fs.mkdtempSync(path.join(T, "profile-"));
  for (const variant of ["cold", "warm"]) {
    const v = await visit(url, profile, straceOut);
    const row = { round, variant, first: v.first, fill: v.fill, datagramsToFirst: v.atFirst.datagrams, datagramsToFill: v.atFill.datagrams,
      toFirst: summary(v.atFirst, url), toFill: summary(v.atFill, url), logs: v.logs, requestsToFill: v.atFill.requests, hostToFirst: v.atFirst.host, hostToFill: v.atFill.host };
    results.push(row);
    console.log(`${variant} r${round}: to first picture ${row.toFirst.reduce((a, r) => a + r.asks, 0)} requests in the browser, ${row.hostToFirst.length} at the host, ` +
      `server ${JSON.stringify(row.datagramsToFirst)}; ${/first picture \d+ ms/.exec(v.first)?.[0] ?? v.first}`);
  }
}
fs.writeFileSync(`${OUT}/rows.json`, JSON.stringify(results, null, 1));
process.exit(0);
