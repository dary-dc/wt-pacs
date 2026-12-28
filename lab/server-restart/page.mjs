// The release's page in Chromium across a server killed and started again on the same port and key file, for each arm's
// server binary, in a fill and at rest; one JSON row a visit. docs/transport/evidence/server-restart.md
//
//   NODE_PATH=$(npm root -g) node lab/server-restart/page.mjs --series X.sbnd --arm NAME=BIN [--arm ...] --rounds 3 --seed 1 --out DIR
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, closeSync, mkdirSync, openSync, readFileSync, readSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const arms = process.argv.flatMap((a, i) => (process.argv[i - 1] === "--arm" ? [a.split("=")] : []));
const [SERIES, OUT, ROUNDS, SEED] = [arg("--series"), arg("--out"), Number(arg("--rounds", 3)), Number(arg("--seed", 1))];
const STATES = ["fill", "rest"];
const HEARD_MS = 40_000;
mkdirSync(OUT, { recursive: true });

const children = new Set();
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); });
const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function shuffled(items, seed) {
  let s = seed;
  const next = () => ((s = (s * 1103515245 + 12345) % 2 ** 31) / 2 ** 31);
  const a = [...items];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(next() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}

async function freeUdpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

function serve(bin, port, dir, log) {
  const server = spawn(bin, ["--port", String(port), "--bind", "127.0.0.1", "--series", SERIES,
    "--cert-pem", `${dir}/cert.pem`, "--key-pem", `${dir}/key.pem`], { stdio: ["ignore", "pipe", "pipe"], env: { ...process.env, RUST_LOG: "debug" } });
  server.stderr.on("data", (d) => appendFileSync(log, d));
  server.stdout.on("data", (d) => appendFileSync(log, d));
  children.add(server);
  server.once("exit", () => children.delete(server));
  return server;
}

/** The bundle's own metadata, which the page reads at /series/metadata (as client/viewer/check.mjs reads it). */
function metadataOf(sbnd) {
  const b = Buffer.alloc(1 << 20);
  const fd = openSync(sbnd, "r");
  readSync(fd, b, 0, b.length, 0);
  closeSync(fd);
  return JSON.parse(b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)).toString());
}

/** Every QUIC session's close in a Chromium net log, its wall time in ms and its error. */
function closesIn(netlog) {
  const text = readFileSync(netlog, "utf8");
  const log = JSON.parse(text.trimEnd().endsWith("}") ? text : `${text.trimEnd().replace(/,$/, "")}]}`);
  const type = Object.fromEntries(Object.entries(log.constants.logEventTypes).map(([k, v]) => [v, k]));
  const offset = Number(log.constants.timeTickOffset);
  return log.events.filter((e) => type[e.type] === "QUIC_SESSION_CLOSED")
    .map((e) => ({ at: Number(e.time) + offset, event: type[e.type], source: e.source.id, ...e.params }));
}

async function visit(arm, bin, state, round, n) {
  const name = `${String(n).padStart(2, "0")}-${state}-${arm}-r${round}`;
  const dir = path.join(OUT, name);
  mkdirSync(dir, { recursive: true });
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${dir}/key.pem`, "-out", `${dir}/cert.pem`,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${dir}/cert.pem`, "-outform", "DER"]) }).toString().split(" ")[0];
  const port = await freeUdpPort();
  let server = serve(bin, port, dir, `${dir}/server-1.log`);
  await started(server, /transport=/);
  writeFileSync(`${dir}/metadata.json`, JSON.stringify(metadataOf(SERIES)));
  writeFileSync(`${dir}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${dir}/metadata.json`, "--transport", `${dir}/transport.json`],
    { stdio: ["ignore", "pipe", "ignore"] });
  children.add(http);
  const [, httpPort] = await started(http, /port=(\d+)/);

  const netlog = `${dir}/netlog.json`;
  const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ args: [`--log-net-log=${netlog}`] });
  const tab = await browser.newPage({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });
  const line = () => tab.textContent("#status");
  const received = async () => Number(/received (\d+)/.exec(await line())?.[1] ?? 0);
  const total = metadataOf(SERIES).frameCount;
  const row = { visit: name, arm, state, round, frames: total };
  const lines = [];
  try {
    await tab.goto(`http://127.0.0.1:${httpPort}/?preset=${state === "fill" ? "whole-series" : "on-demand"}`);
    const ready = state === "fill" ? (r) => r >= 2 && r < total : (r) => r >= 1;
    const t0 = Date.now();
    while (!ready(await received())) {
      if (Date.now() - t0 > 120_000) throw new Error(`not ready: ${await line()}`);
      await sleep(state === "fill" ? 20 : 200);
    }
    if (state === "rest") await sleep(5_000);
    row.receivedAtKill = await received();
    server.kill("SIGKILL");
    row.killed = Date.now();
    await new Promise((r) => (server.exitCode !== null || server.signalCode ? r() : server.once("exit", r)));
    server = serve(bin, port, dir, `${dir}/server-2.log`);
    await started(server, /transport=/);
    row.up = Date.now();
    if (state === "rest") {
      await sleep(1_000);
      await tab.keyboard.press("ArrowRight");
      row.stepped = Date.now() - row.killed;
    }
    const until = row.killed + HEARD_MS;
    let last = "";
    while (Date.now() < until) {
      const now = await line();
      if (now !== last) { lines.push({ at: Date.now() - row.killed, status: now }); last = now; }
      if (state === "fill" && row.wholeMs === undefined && (await received()) >= total) row.wholeMs = Date.now() - row.killed;
      if (state === "rest" && row.stepMs === undefined && (await received()) >= 2) row.stepMs = Date.now() - row.killed - row.stepped;
      await sleep(100);
    }
  } catch (e) {
    row.error = e.message;
  } finally {
    await browser.close();
    for (const c of children) c.kill("SIGKILL");
  }
  writeFileSync(`${dir}/status.jsonl`, lines.map((l) => JSON.stringify(l)).join("\n") + "\n");
  const closes = closesIn(netlog).map((c) => ({ ...c, ms: c.at - row.killed }));
  writeFileSync(`${dir}/closes.json`, JSON.stringify(closes, null, 1));
  rmSync(netlog);
  const after = closes.filter((c) => c.ms >= 0 && c.event === "QUIC_SESSION_CLOSED");
  row.heard = after[0] ? { ms: after[0].ms, quic_error: after[0].quic_error, details: after[0].details, from_peer: after[0].from_peer } : null;
  row.upMs = row.up - row.killed;
  const second = readFileSync(`${dir}/server-2.log`, "utf8");
  row.resetsSent = second.split("sending stateless reset").length - 1;
  row.invalidCid = second.split("dropping packet with invalid CID").length - 1;
  return row;
}

const plan = shuffled(Array.from({ length: ROUNDS }, (_, r) => STATES.flatMap((s) => arms.map(([a, b]) => [a, b, s, r + 1]))).flat(), SEED);
let n = 0;
for (const [arm, bin, state, round] of plan) {
  const row = await visit(arm, bin, state, round, ++n);
  appendFileSync(path.join(OUT, "rows.jsonl"), JSON.stringify(row) + "\n");
  console.log(JSON.stringify(row));
}
