// One reading session on the product's viewer, every target counted: docs/queue/WASTE-DECODE/page.md §Method on claude/work-ledger.
//   node lab/waste-decode/count.mjs --series X.sbnd [--exact Y.sbnd] --label NAME [--out rows.jsonl]
//   --exact: X an optimal-quality view, Y its exact series, served as scripts/demo-pair.sh serves them
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { createServer } from "node:http";
import { appendFileSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "../..");
const arg = (k, d) => (process.argv.includes(k) ? process.argv[process.argv.indexOf(k) + 1] : d);
const SBND = path.resolve(arg("--series"));
const EXACT = arg("--exact") && path.resolve(arg("--exact"));
const LABEL = arg("--label", path.basename(SBND));
const OUT = arg("--out");
const CHROME = process.env.CHROME_PATH || "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome";
const COUNTERS = readFileSync(path.join(import.meta.dirname, "counters.js"), "utf8");
const T = mkdtempSync(path.join(tmpdir(), "waste-decode-"));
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
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", meta, "--transport", transport,
    ...(exact ? ["--exact-metadata", exact[0], "--exact-transport", exact[1]] : [])],
    { stdio: ["ignore", "pipe", "inherit"], cwd: ROOT });
  children.push(http);
  const [, p] = await started(http, /port=(\d+)/);
  return counting(Number(p));
}

/** A worker's own script, the counters first: a paused worker evaluates nothing sent over the protocol. */
const ENTRIES = ["/client/view/view-worker.js", "/client/transport/downloader.js", "/client/decode/decoder.js"];

async function counting(upstream) {
  const server = createServer(async (req, res) => {
    const r = await fetch(`http://127.0.0.1:${upstream}${req.url}`, { headers: { accept: req.headers.accept ?? "*/*" } });
    const headers = Object.fromEntries([...r.headers].filter(([k]) => !["content-length", "content-encoding", "transfer-encoding"].includes(k)));
    let body = Buffer.from(await r.arrayBuffer());
    if (!process.env.NO_COUNTERS && ENTRIES.includes(new URL(req.url, "http://x").pathname)) body = Buffer.concat([Buffer.from(COUNTERS + "\n"), body]);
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

const url = await host();
const log = (...a) => process.env.DEBUG && console.error(...a);
log("host", url);
const cdp = await devtools();
log("devtools");
const targets = new Map();
let page = null;
/** The tab this session drives: the browser's own first tab is counted but never driven. */
const made = Promise.withResolvers();
cdp.on(async (m) => {
  if (m.method !== "Target.attachedToTarget") return;
  const { sessionId, targetInfo } = m.params;
  targets.set(sessionId, targetInfo);
  log("attached", targetInfo.type, targetInfo.url);
  if (targetInfo.type === "page") {
    await cdp.send("Page.enable", {}, sessionId);
    await cdp.send("Page.addScriptToEvaluateOnNewDocument", { source: COUNTERS }, sessionId);
    if (targetInfo.targetId === (await made.promise).targetId) page = sessionId;
  }
  await cdp.send("Target.setAutoAttach", AUTO, sessionId);
  await cdp.send("Runtime.runIfWaitingForDebugger", {}, sessionId);
  log("counted", targetInfo.url);
});
await cdp.send("Target.setAutoAttach", AUTO);
made.resolve(await cdp.send("Target.createTarget", { url: "about:blank" }));
while (!page) await sleep(20);
await cdp.send("Page.navigate", { url }, page);
log("navigated");

const value = async (expression, sessionId = page) => (await cdp.send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true }, sessionId)).result.value;
const until = async (expression, ms) => {
  const end = Date.now() + ms;
  while (Date.now() < end) { if (await value(expression).catch(() => false)) return true; await sleep(20); }
  return false;
};
const CODES = { ArrowDown: 40, ArrowUp: 38, End: 35, Home: 36 };
const press = async (key) => {
  for (const type of ["keyDown", "keyUp"]) await cdp.send("Input.dispatchKeyEvent", { type, key, code: key, windowsVirtualKeyCode: CODES[key] }, page);
};
const steps = [];
const step = async (key, n, everyMs) => {
  for (let k = 0; k < n; k++) { await press(key); steps.push(key); await sleep(everyMs); }
};

/** The window as the view worker holds it now: its `have` of `total`, and each frame's state (`controller.js` `strip`). */
const viewWindow = async () => {
  const [t, s] = await Promise.all([value("globalThis.__waste.ask('telemetry')"), value("globalThis.__waste.ask('strip')")]);
  return { at: Date.now(), have: t?.have, total: t?.total, current: s?.current, states: s?.states?.join("") };
};
const filled = "globalThis.__waste.ask('telemetry').then((t) => t.have >= t.total)";
const shownAt = (i) => `globalThis.__waste.shown.at(-1) === ${i}`;

const first = await until("globalThis.__waste?.shown.length > 0", 60000);
const n = (await viewWindow()).states.length;
await step("ArrowDown", 20, 40);
await step("End", 1, 0);
const jump = { shown: await until(shownAt(n - 1), 60000), filled: await until(filled, 60000) };
await step("ArrowUp", 20, 40);
const back = Date.now();
const windows = [];
for (const after of [5000, 30000]) {
  await sleep(back + after - Date.now());
  windows.push({ after, shown: await value(shownAt(n - 21)), ...(await viewWindow()) });
}

const rows = [];
for (const [sessionId, info] of targets) {
  await cdp.send("Runtime.enable", {}, sessionId).catch(() => {});
  await cdp.send("HeapProfiler.collectGarbage", {}, sessionId).catch(() => {});
  const snap = await value("globalThis.__waste?.snap()", sessionId).catch((e) => JSON.stringify({ error: e.message }));
  const heap = ["page", "worker"].includes(info.type) ? await cdp.send("Runtime.getHeapUsage", {}, sessionId).catch((e) => ({ error: e.message })) : null;
  rows.push({ label: LABEL, type: info.type, url: info.url.replace(url, "/"), heap, ...JSON.parse(snap ?? "{}") });
}
const result = { label: LABEL, series: path.basename(SBND), exact: EXACT && path.basename(EXACT), at: new Date().toISOString(), firstPicture: first, steps: steps.length, jump, windows, targets: rows };
const line = JSON.stringify(result);
if (OUT) appendFileSync(OUT, line + "\n");
console.log(line.slice(0, 400));
process.exit(0);
