// One session on the product's viewer: the fill, an idle, the decoders and their heaps, a jump: docs/client/evidence/idle-decoders.md §Protocol.
//   node lab/idle-decoders/session.mjs --series X.sbnd --arm today|idle --label NAME [--out rows.jsonl]
// With --exact, the series is a view, the jump is the lossless ask of the slice shown: §Option 1, its protocol.
//   node lab/idle-decoders/session.mjs --series VIEW.sbnd --exact EXACT.sbnd --arm today|on-ask --label NAME [--out rows.jsonl]
// Its host and DevTools plumbing are lab/waste-decode/count.mjs's (claude/waste-decode), the counters left out.
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { createServer } from "node:http";
import { appendFileSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "../..");
const arg = (k, d) => (process.argv.includes(k) ? process.argv[process.argv.indexOf(k) + 1] : d);
const SBND = path.resolve(arg("--series"));
const ARM = arg("--arm");
const EXACT = arg("--exact") && path.resolve(arg("--exact"));
if (!(EXACT ? ["today", "on-ask"] : ["today", "idle"]).includes(ARM)) throw new Error("--arm today|idle, or with --exact today|on-ask");
const LABEL = arg("--label", path.basename(SBND));
/** ms: the setting's, the idle after the fill (past it), and the silence that ends the fill. */
const IDLE_DECODER_MS = 5000;
const IDLE_MS = 8000;
const QUIET_MS = 2000;
const OUT = arg("--out");
const CHROME = process.env.CHROME_PATH || "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome";
const COUNTERS = readFileSync(path.join(import.meta.dirname, "probe.js"), "utf8");
const T = mkdtempSync(path.join(tmpdir(), "idle-decoders-"));
const children = [];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
process.on("exit", () => children.forEach((c) => c.kill("SIGKILL")));

const started = (child, re, stream = "stdout") => new Promise((resolve, reject) => {
  let text = "";
  child[stream].on("data", (d) => { text += d; const m = text.match(re); if (m) resolve(m); });
  child.on("exit", (c) => reject(new Error(`exited ${c}: ${text}`)));
});

async function freeUdpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

/** client/viewer/check.mjs `host`, without the request log. */
async function host() {
  const key = `${T}/key.pem`;
  const cert = `${T}/cert.pem`;
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
  const serve = async (sbnd, name) => {
    const port = await freeUdpPort();
    const server = spawn(path.join(ROOT, "target/release/series-server"), ["--port", String(port), "--bind", "127.0.0.1", "--series", sbnd,
      "--cert-pem", cert, "--key-pem", key, "--max-sessions-per-address", "64"], { stdio: ["ignore", "pipe", "inherit"] });
    children.push(server);
    await started(server, /transport=/);
    const b = readFileSync(sbnd);
    const at = 16 + 12 * b.readUInt32LE(12);
    writeFileSync(`${T}/${name}-meta.json`, b.subarray(at, at + b.readUInt32LE(8)));
    writeFileSync(`${T}/${name}-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
    return [`${T}/${name}-meta.json`, `${T}/${name}-transport.json`];
  };
  const [meta, transport] = await serve(SBND, "view");
  const exact = EXACT ? await serve(EXACT, "exact") : null;
  const pair = exact ? ["--exact-metadata", exact[0], "--exact-transport", exact[1]] : [];
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", meta, "--transport", transport, ...pair],
    { stdio: ["ignore", "pipe", "inherit"], cwd: ROOT });
  children.push(http);
  const [, p] = await started(http, /port=(\d+)/);
  return counting(Number(p));
}

/** A worker's own script, the probe first: a paused worker evaluates nothing sent over the protocol. */
const ENTRIES = ["/client/view/view-worker.js", "/client/transport/downloader.js", "/client/decode/decoder.js"];

async function counting(upstream) {
  const server = createServer(async (req, res) => {
    const r = await fetch(`http://127.0.0.1:${upstream}${req.url}`, { headers: { accept: req.headers.accept ?? "*/*" } });
    const headers = Object.fromEntries([...r.headers].filter(([k]) => !["content-length", "content-encoding", "transfer-encoding"].includes(k)));
    let body = Buffer.from(await r.arrayBuffer());
    if (ENTRIES.includes(new URL(req.url, "http://x").pathname)) body = Buffer.concat([Buffer.from(COUNTERS + "\n"), body]);
    res.writeHead(r.status, headers).end(body);
  });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  return `http://127.0.0.1:${server.address().port}/`;
}

/** The DevTools protocol over one socket, sessions flattened. */
async function devtools() {
  const chrome = spawn(CHROME, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${T}/profile`, "--no-first-run", "--no-sandbox",
    "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--window-size=1024,768", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  children.push(chrome);
  const [, ws] = await started(chrome, /DevTools listening on (ws:\S+)/, "stderr");
  const sock = new WebSocket(ws);
  await new Promise((r) => sock.addEventListener("open", r));
  let id = 0;
  const pending = new Map();
  const handlers = [];
  sock.addEventListener("message", ({ data }) => {
    const m = JSON.parse(data);
    if (m.id && pending.has(m.id)) {
      const { resolve, reject } = pending.get(m.id);
      pending.delete(m.id);
      m.error ? reject(new Error(`${m.error.message} ${m.error.data ?? ""}`)) : resolve(m.result);
    } else handlers.forEach((h) => h(m));
  });
  const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
    const n = ++id;
    pending.set(n, { resolve, reject });
    sock.send(JSON.stringify({ id: n, method, params, ...(sessionId && { sessionId }) }));
  });
  return { send, on: (h) => handlers.push(h) };
}


const AUTO = { autoAttach: true, waitForDebuggerOnStart: false, flatten: true, filter: [{ type: "browser", exclude: true }, { type: "tab", exclude: true }, {}] };
const OPTS = ARM === "idle" ? { idleDecoderMs: IDLE_DECODER_MS } : {};
const EXACT_OPTS = ARM === "on-ask" ? { decodersAtStart: false } : {};

const url = await host();
const total = JSON.parse(readFileSync(`${T}/view-meta.json`, "utf8")).frameCount;
const cdp = await devtools();
const targets = new Map();
let page = null;
/** The tab this session drives: the browser's own first tab is never driven. */
const made = Promise.withResolvers();
cdp.on(async (m) => {
  if (m.method === "Target.detachedFromTarget") return void targets.delete(m.params.sessionId);
  if (m.method !== "Target.attachedToTarget") return;
  const { sessionId, targetInfo } = m.params;
  targets.set(sessionId, targetInfo);
  if (targetInfo.type === "page") {
    await cdp.send("Page.enable", {}, sessionId);
    await cdp.send("Page.addScriptToEvaluateOnNewDocument", { source: COUNTERS }, sessionId);
    if (targetInfo.targetId === (await made.promise).targetId) page = sessionId;
  }
  await cdp.send("Target.setAutoAttach", AUTO, sessionId);
  await cdp.send("Runtime.runIfWaitingForDebugger", {}, sessionId);
});
await cdp.send("Target.setAutoAttach", AUTO);
made.resolve(await cdp.send("Target.createTarget", { url: "about:blank" }));
while (!page) await sleep(20);
await cdp.send("Page.navigate", { url: `${url}?opts=${encodeURIComponent(JSON.stringify(OPTS))}&exactOpts=${encodeURIComponent(JSON.stringify(EXACT_OPTS))}` }, page);

const value = async (expression, sessionId = page) => (await cdp.send("Runtime.evaluate", { expression, returnByValue: true }, sessionId)).result.value;
const until = async (expression, ms) => {
  const end = Date.now() + ms;
  while (Date.now() < end) { if (await value(expression).catch(() => false)) return true; await sleep(20); }
  return false;
};
const decoderTargets = () => [...targets].filter(([, t]) => t.type === "worker" && t.url.includes("/client/decode/decoder.js")).map(([s]) => s);
const snaps = async (sessions) => Promise.all(sessions.map(async (s) => JSON.parse((await value("globalThis.__idle?.snap()", s).catch(() => null)) ?? "{}")));
/** The decoders alive and the bytes of their WASM memories; with `codec`, only those of that codec (the exact series' HTJ2K beside an AV1 view's). */
const decoders = async (codec) => {
  const s = (await snaps(decoderTargets())).filter((x) => !codec || x.codec === codec);
  return { alive: s.length, wasmBytes: s.reduce((n, x) => n + (x.wasm ?? []).reduce((a, b) => a + b, 0), 0), lastDecode: Math.max(0, ...s.flatMap((x) => (x.decodes ?? []).map((d) => d[1]))) };
};
/** No decode began for QUIET_MS, or the limit passed. */
const settled = async (limitMs) => {
  const end = Date.now() + limitMs;
  for (;;) {
    const d = await decoders();
    const [{ now }] = [{ now: await value("performance.timeOrigin + performance.now()") }];
    if (d.lastDecode && now - d.lastDecode >= QUIET_MS) return true;
    if (Date.now() > end) return false;
    await sleep(200);
  }
};
const CODES = { End: 35 };
const press = async (key) => {
  for (const type of ["keyDown", "keyUp"]) await cdp.send("Input.dispatchKeyEvent", { type, key, code: key, windowsVirtualKeyCode: CODES[key] }, page);
};

if (EXACT) await exactAsk();
const first = await until("globalThis.__idle?.shown.length > 0", 60_000);
const filled = await settled(90_000);
await sleep(IDLE_MS);
const afterIdle = await decoders();
await press("End");
const last = total - 1;
const jumped = await until(`globalThis.__idle.shown.some(([i, t]) => i === ${last} && t >= globalThis.__idle.keys.findLast(([k]) => k === "End")[1])`, 30_000);
const jumpMs = jumped ? await value(`(() => { const P = globalThis.__idle; const k = P.keys.findLast(([k]) => k === "End")[1]; return P.shown.find(([i, t]) => i === ${last} && t >= k)[1] - k; })()`) : null;
await settled(30_000);
const afterJump = await decoders();
const errors = await value("document.querySelector('#error, .error')?.textContent ?? null").catch(() => null);

const row = { label: LABEL, arm: ARM, opts: OPTS, series: path.basename(SBND), at: new Date().toISOString(), firstPicture: first, filled, idleMs: IDLE_MS, afterIdle, total, jumpMs, afterJump, errors };
if (OUT) appendFileSync(OUT, JSON.stringify(row) + "\n");
console.log(JSON.stringify(row));
process.exit(0);

/** The view's fill, the idle, the exact downloader's decoders, the lossless ask of the slice shown and its wait to the exact frame. */
async function exactAsk() {
  const first = await until("globalThis.__idle?.shown.length > 0", 60_000);
  const filled = await until(`globalThis.__idle.progress?.have === ${total}`, 90_000);
  await sleep(IDLE_MS);
  const beforeAsk = await decoders("htj2k");
  const askable = await until("!document.getElementById('lossless').hidden", 30_000);
  const slice = await value("globalThis.__idle.shown.at(-1)[0]");
  await value("document.getElementById('lossless').click()");
  const lossless = `globalThis.__idle.shown.find(([i, t, q]) => i === ${slice} && q === "lossless" && t >= globalThis.__idle.clicks.at(-1)[1])`;
  const exact = askable && (await until(lossless, 30_000));
  const askMs = exact ? await value(`${lossless}[1] - globalThis.__idle.clicks.at(-1)[1]`) : null;
  const afterAsk = await decoders("htj2k");
  const errors = await value("document.querySelector('#error, .error')?.textContent ?? null").catch(() => null);
  const row = { label: LABEL, arm: ARM, exactOpts: EXACT_OPTS, series: path.basename(SBND), exact: path.basename(EXACT), at: new Date().toISOString(),
    firstPicture: first, filled, idleMs: IDLE_MS, beforeAsk, askable, slice, total, askMs, afterAsk, errors };
  if (OUT) appendFileSync(OUT, JSON.stringify(row) + "\n");
  console.log(JSON.stringify(row));
  process.exit(0);
}
