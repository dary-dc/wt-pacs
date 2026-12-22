// The client's work over one reading session, counted from outside the product over CDP: every page and worker paused at
// its start, wrapped by probe.js, precise coverage on; open, scroll, jump, fill, stop; then a reopen on the same profile.
// docs/queue/WASTE-CLIENT/page.md (on claude/work-ledger) is the protocol.
//
//   NODE_PATH=$(npm root -g) node lab/waste-client/count.mjs --series ct.sbnd --rounds 3 --out rows.jsonl
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { parseArgs } from "node:util";

const ROOT = new URL("../..", import.meta.url).pathname;
const { values: a } = parseArgs({ options: { series: { type: "string" }, rounds: { type: "string", default: "3" }, out: { type: "string" },
  steps: { type: "string", default: "30" }, stepMs: { type: "string", default: "40" }, idleMs: { type: "string", default: "5000" } } });
const PROBE = readFileSync(new URL("./probe.js", import.meta.url), "utf8");
const T = mkdtempSync(path.join(tmpdir(), "waste-client-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
/** µs between CPU samples: the profile is a count of samples, read as shares between functions on one machine. */
const SAMPLE_US = 200;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const started = (child, stream, re) => new Promise((resolve, reject) => {
  let out = "";
  child[stream].on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

async function freeUdpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

function metadataOf(sbnd) {
  const b = readFileSync(sbnd);
  return JSON.parse(b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)).toString());
}

/** The series served as client/viewer/check.mjs serves it: the server on a fresh cert, the static host told its metadata and transport. */
async function host(sbnd) {
  const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
  const port = await freeUdpPort();
  const server = spawn(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server"), ["--port", String(port), "--bind", "127.0.0.1",
    "--series", sbnd, "--cert-pem", cert, "--key-pem", key, "--max-sessions-per-address", "64"], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, "stdout", /transport=/);
  writeFileSync(`${T}/meta.json`, JSON.stringify(metadataOf(sbnd)));
  writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${T}/meta.json`, "--transport", `${T}/transport.json`],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, p] = await started(http, "stdout", /port=(\d+)/);
  return `http://127.0.0.1:${p}/`;
}

/** A CDP client over the browser's socket, flattened sessions: `send(method, params, sessionId)`, `on(method, fn)`. */
async function browser(profile) {
  const exe = process.env.CHROME_PATH || createRequire(import.meta.url)("playwright").chromium.executablePath();
  const chrome = spawn(exe, ["--headless=new", "--no-sandbox", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run",
    "--enable-features=SharedArrayBuffer", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  children.push(chrome);
  const [, ws] = await started(chrome, "stderr", /DevTools listening on (ws:\S+)/);
  const sock = new WebSocket(ws);
  await new Promise((r) => sock.addEventListener("open", r, { once: true }));
  let id = 0;
  const pending = new Map();
  const handlers = new Map();
  sock.addEventListener("message", ({ data }) => {
    const m = JSON.parse(data);
    if (m.id !== undefined) {
      const p = pending.get(m.id);
      pending.delete(m.id);
      return m.error ? p.reject(new Error(`${p.method}: ${m.error.message}`)) : p.resolve(m.result);
    }
    for (const fn of handlers.get(m.method) ?? []) fn(m.params, m.sessionId);
  });
  const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
    pending.set(++id, { resolve, reject, method });
    sock.send(JSON.stringify({ id, method, params, ...(sessionId && { sessionId }) }));
  });
  const on = (method, fn) => handlers.set(method, [...(handlers.get(method) ?? []), fn]);
  const close = () => { sock.close(); chrome.kill("SIGKILL"); };
  const cdp = { send, close, onAttached: () => {} };
  on("Target.attachedToTarget", (p) => cdp.onAttached(p));
  return cdp;
}

/** One visit on a fresh tab: every target probed from its first instruction; returns the visit's rows. */
async function visit(cdp, url, label) {
  const targets = new Map();
  const attach = async ({ sessionId, targetInfo }) => {
    targets.set(sessionId, targetInfo);
    await cdp.send("Target.setAutoAttach", { autoAttach: true, waitForDebuggerOnStart: true, flatten: true }, sessionId);
    await cdp.send("Profiler.enable", {}, sessionId);
    await cdp.send("Profiler.startPreciseCoverage", { callCount: true, detailed: false }, sessionId);
    await cdp.send("Profiler.setSamplingInterval", { interval: SAMPLE_US }, sessionId);
    await cdp.send("Profiler.start", {}, sessionId);
    await cdp.send("Runtime.evaluate", { expression: PROBE }, sessionId);
    await cdp.send("Runtime.runIfWaitingForDebugger", {}, sessionId);
  };
  let attached = Promise.resolve();
  cdp.onAttached = (p) => (attached = attached.then(() => (p.targetInfo.type === "page" ? null : attach(p))));
  const { targetId } = await cdp.send("Target.createTarget", { url: "about:blank" });
  const { sessionId: page } = await cdp.send("Target.attachToTarget", { targetId, flatten: true });
  targets.set(page, { type: "page", url });
  await cdp.send("Page.enable", {}, page);
  await cdp.send("Runtime.enable", {}, page);
  await cdp.send("Page.addScriptToEvaluateOnNewDocument", { source: PROBE }, page);
  await cdp.send("Target.setAutoAttach", { autoAttach: true, waitForDebuggerOnStart: true, flatten: true }, page);
  await cdp.send("Profiler.enable", {}, page);
  await cdp.send("Profiler.startPreciseCoverage", { callCount: true, detailed: false }, page);
  await cdp.send("Profiler.setSamplingInterval", { interval: SAMPLE_US }, page);
  await cdp.send("Profiler.start", {}, page);
  await cdp.send("Page.navigate", { url: `${url}?telemetry=1` }, page);

  const ev = async (expression, sessionId = page) => (await cdp.send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true }, sessionId)).result.value;
  const until = async (expression, ms) => {
    for (const end = Date.now() + ms; Date.now() < end; await sleep(50)) if (await ev(expression).catch(() => false)) return true;
    return false;
  };
  const key = async (k, code) => {
    for (const type of ["keyDown", "keyUp"]) await cdp.send("Input.dispatchKeyEvent", { type, key: k, code, windowsVirtualKeyCode: code === "ArrowDown" ? 40 : 35 }, page);
  };
  const phases = {};
  const snapshot = async (name) => {
    await attached;
    const rows = [];
    for (const [sid, info] of targets) {
      const probe = await ev("globalThis.__waste && JSON.parse(JSON.stringify(globalThis.__waste))", sid).catch(() => null);
      rows.push({ target: info.type, session: sid, url: info.url, probe });
    }
    phases[name] = rows;
  };
  const shown = await until("globalThis.__waste?.events?.shown > 0", 60_000);
  await until("(p => p && p.have >= 0.1 * p.total)(globalThis.__waste?.progress)", 60_000);
  await snapshot("open");
  for (let s = 0; s < Number(a.steps); s++) await key("ArrowDown", "ArrowDown"), await sleep(Number(a.stepMs));
  await key("End", "End");
  await snapshot("scrolled");
  const filled = await until("(p => p && p.have === p.total)(globalThis.__waste?.progress)", 180_000);
  await sleep(500);
  await snapshot("filled");
  await sleep(Number(a.idleMs));
  await snapshot("idle");
  const telemetry = await ev("document.getElementById('telemetry')?.innerText ?? null");
  const memory = await ev("performance.measureUserAgentSpecificMemory?.().then(m => ({ bytes: m.bytes, breakdown: m.breakdown.filter(b => b.bytes > 1 << 20).map(b => ({ bytes: b.bytes, types: b.types, url: b.attribution.map(x => x.url).join(' ') })) }), e => String(e))");
  await attached;
  const coverage = [];
  const samples = [];
  for (const [sid, info] of targets) {
    const { profile } = (await cdp.send("Profiler.stop", {}, sid).catch(() => ({}))) ?? {};
    // KEEP-SET-BESIDE-ORDER-FIX: the one change to count.mjs, the raw profile (line ticks included) of the target running serveKept.
    if (process.env.PROFILE_DIR && profile?.nodes.some((n) => n.callFrame.functionName === "serveKept")) writeFileSync(`${process.env.PROFILE_DIR}/${label}.cpuprofile`, JSON.stringify(profile));
    // Self hits by function, and inclusive: each sample counted once for every function on its stack.
    const nodes = new Map((profile?.nodes ?? []).map((n) => [n.id, n]));
    const parent = new Map();
    for (const n of nodes.values()) for (const c of n.children ?? []) parent.set(c, n.id);
    const keyOf = (n) => `${n.callFrame.url.replace(/^.*?\/client\//, "client/")}|${n.callFrame.functionName}`;
    const self = new Map();
    const inclusive = new Map();
    for (const n of nodes.values()) {
      if (!n.hitCount) continue;
      self.set(keyOf(n), (self.get(keyOf(n)) ?? 0) + n.hitCount);
      const onStack = new Set();
      for (let id = n.id; id !== undefined; id = parent.get(id)) onStack.add(keyOf(nodes.get(id)));
      for (const k of onStack) inclusive.set(k, (inclusive.get(k) ?? 0) + n.hitCount);
    }
    for (const [k, hits] of inclusive) samples.push({ target: info.type, session: sid, url: info.url, fn: k, self: self.get(k) ?? 0, inclusive: hits });
    const r = await cdp.send("Profiler.takePreciseCoverage", {}, sid).catch(() => null);
    for (const s of r?.result ?? []) {
      if (!/\/client\//.test(s.url)) continue;
      for (const f of s.functions) if (f.ranges[0].count) coverage.push({ target: info.type, file: s.url.replace(/^.*?\/client\//, "client/"), fn: f.functionName, count: f.ranges[0].count });
    }
  }
  await cdp.send("Target.closeTarget", { targetId });
  return { label, shown, filled, phases, telemetry, memory, coverage, samples, sampleUs: SAMPLE_US };
}

const url = await host(a.series);
const meta = metadataOf(a.series);
for (let round = 0; round < Number(a.rounds); round++) {
  const profile = mkdtempSync(path.join(T, "profile-"));
  const cdp = await browser(profile);
  for (const label of ["cold", "reopen"]) {
    const row = await visit(cdp, url, label);
    appendFileSync(a.out, `${JSON.stringify({ round, frames: meta.frameCount, ...row })}\n`);
    console.log(`round ${round} ${label}: shown ${row.shown} filled ${row.filled}`);
  }
  cdp.close();
}
process.exit(0);
