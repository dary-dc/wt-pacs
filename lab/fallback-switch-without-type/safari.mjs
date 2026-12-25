/**
 * Safari's viewer on a session the relay silences, by arm: `quiet` (no event), `return` (the page hidden and shown
 * again before the silence is proved), `return-release` (the same on the release's downloader). Each WebTransport
 * session reaches the server from its own UDP port and gets BUDGET bytes, then nothing. One row a round, seeded order.
 * docs/transport/evidence/websocket-fallback.md §Where the browser names no network
 *
 *   node lab/fallback-switch-without-type/safari.mjs RUN [--rounds 3] [--seed 25]
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createServer as createHttpServer } from "node:http";
import { connect, createServer } from "node:net";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const [RUN, ...rest] = process.argv.slice(2);
const opt = (name, d) => Number(rest[rest.indexOf(name) + 1] ?? d) || d;
const ROUNDS = rest.includes("--rounds") ? opt("--rounds", 3) : 3;
const SEED = rest.includes("--seed") ? opt("--seed", 25) : 25;
const FRAMES = 40;
const BUDGET = 400_000;
const ROUND_MS = 120_000;
const DRIVER = 4445;
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); });
process.on("SIGTERM", () => process.exit(143));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

/** UDP to `port`; each client port is one session, served `BUDGET` bytes and then silenced. */
async function udpRelay(port) {
  const relay = { clients: new Map() };
  const front = createSocket("udp4");
  front.on("message", (msg, from) => {
    const key = `${from.address}:${from.port}`;
    let c = relay.clients.get(key);
    if (!c) {
      c = { sent: 0, up: createSocket("udp4") };
      c.up.on("message", (back) => {
        if (c.sent >= BUDGET) return;
        c.sent += back.length;
        front.send(back, from.port, from.address);
      });
      relay.clients.set(key, c);
    }
    if (c.sent < BUDGET) c.up.send(msg, port, "127.0.0.1");
  });
  await new Promise((r) => front.bind(0, "127.0.0.1", r));
  return Object.assign(relay, { port: front.address().port });
}

/** TCP to `port`, counted. */
async function tcpRelay(port) {
  const relay = { connections: 0 };
  const server = createServer((page) => {
    relay.connections += 1;
    const up = connect(port, "127.0.0.1");
    for (const [a, b] of [[page, up], [up, page]]) {
      a.on("close", () => b.destroy());
      a.on("error", () => {});
      a.pipe(b);
    }
  });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  return Object.assign(relay, { port: server.address().port });
}

mkdirSync(`${RUN}/frames`, { recursive: true });
for (let i = 0; i < FRAMES; i++) writeFileSync(`${RUN}/frames/${String(i).padStart(3, "0")}.htj2k`, readFileSync(`${ROOT}/client/contract/frames/grey-16.j2c`));
const digest = readFileSync(`${ROOT}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
writeFileSync(`${RUN}/metadata.json`, JSON.stringify({ frameCount: FRAMES, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT",
  window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: Array(FRAMES).fill(digest) } }));
const bin = (name) => path.resolve(ROOT, "target", "release", name);
execFileSync(bin("pack-series"), ["--metadata", `${RUN}/metadata.json`, "--frames", `${RUN}/frames`, "--output", `${RUN}/series.sbnd`], { stdio: "ignore" });

const port = 4433;
const server = spawn(bin("series-server"), ["--port", String(port), "--bind", "127.0.0.1", "--series", `${RUN}/series.sbnd`,
  "--cert-pem", `${RUN}/leaf.pem`, "--key-pem", `${RUN}/leaf.key`, "--websocket", "--max-sessions-per-address", "64"], { stdio: ["ignore", "pipe", "inherit"] });
children.push(server);
await started(server, /transport=/);
const udp = await udpRelay(port);
const tcp = await tcpRelay(port);
writeFileSync(`${RUN}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${udp.port}/`, ws_url: `wss://127.0.0.1:${tcp.port}/` }));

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

async function page(tree) {
  const http = spawn("python3", [path.join(tree, "server/dev-server.py"), "--port", "0", "--metadata", `${RUN}/metadata.json`, "--transport", `${RUN}/transport.json`],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, p] = await started(http, /port=(\d+)/);
  return `http://127.0.0.1:${p}/?post=http://127.0.0.1:${results.address().port}/`;
}
const PAGES = { branch: await page(ROOT), release: await page(path.resolve(`${RUN}/release`)) };
const ARMS = { quiet: ["branch", false], return: ["branch", true], "return-release": ["release", true] };

const driver = spawn("safaridriver", ["-p", String(DRIVER)], { stdio: "inherit" });
children.push(driver);
await sleep(3000);
async function call(method, p, body) {
  const r = await fetch(`http://127.0.0.1:${DRIVER}${p}`, { method, headers: { "content-type": "application/json" }, body: body && JSON.stringify(body) });
  const v = (await r.json()).value;
  if (!r.ok) throw new Error(`${method} ${p}: ${r.status} ${JSON.stringify(v).slice(0, 300)}`);
  return v;
}

/** What the page's realm and a worker's say of the network, read after the round so it delays nothing before the return. */
const NETWORK = `const done = arguments[arguments.length - 1];
setTimeout(() => done({ page: { connection: typeof navigator.connection, onLine: navigator.onLine }, worker: "no answer in 2 s" }), 2000);
const w = new Worker(URL.createObjectURL(new Blob(["postMessage({ connection: typeof navigator.connection, onLine: navigator.onLine })"], { type: "text/javascript" })));
w.onmessage = (e) => done({ page: { connection: typeof navigator.connection, onLine: navigator.onLine }, worker: e.data });`;
const SEEN = `if (!window.__seen) { window.__seen = []; document.addEventListener("visibilitychange", () => window.__seen.push(document.visibilityState)); } return window.__seen;`;

/** Hidden by a minimize and shown by a maximize; where Safari shows no `visible` after `hidden`, the event is dispatched and the row says so. */
async function returnFromAway(sid) {
  await call("POST", `/session/${sid}/window/minimize`, {}).catch((e) => console.log(`minimize: ${e.message}`));
  await sleep(1000);
  await call("POST", `/session/${sid}/window/maximize`, {}).catch((e) => console.log(`maximize: ${e.message}`));
  await sleep(300);
  const seen = await call("POST", `/session/${sid}/execute/sync`, { script: SEEN, args: [] });
  if (seen.includes("hidden") && seen.at(-1) === "visible") return { how: "minimized", seen };
  await call("POST", `/session/${sid}/execute/sync`, { script: `document.dispatchEvent(new Event("visibilitychange")); return document.visibilityState;`, args: [] });
  return { how: "dispatched", seen };
}

async function round(arm) {
  const [tree, away] = ARMS[arm];
  const v = await call("POST", "/session", { capabilities: { alwaysMatch: { browserName: "safari" } } });
  const sid = v.sessionId;
  udp.clients.clear();
  tcp.connections = 0;
  try {
    const result = new Promise((resolve) => {
      posted = resolve;
      setTimeout(() => resolve({ error: `no result in ${ROUND_MS / 1000} s` }), ROUND_MS).unref();
    });
    await call("POST", `/session/${sid}/url`, { url: PAGES[tree] });
    await call("POST", `/session/${sid}/execute/sync`, { script: SEEN, args: [] });
    let returned = null;
    if (away) {
      for (let n = 0; n < 200 && ![...udp.clients.values()].some((c) => c.sent >= 76_000); n++) await sleep(25);
      returned = { atBytes: Math.max(0, ...[...udp.clients.values()].map((c) => c.sent)), ...(await returnFromAway(sid)) };
    }
    const r = await result;
    const network = await call("POST", `/session/${sid}/execute/async`, { script: NETWORK, args: [] }).catch((e) => ({ error: e.message }));
    const frames = r.frames ?? [];
    return { safari: v.capabilities.browserVersion, network, returned, overWebSocket: r.overWebSocket ?? null, resumes: r.resumes ?? null,
      sessions: udp.clients.size, sentPerSession: [...udp.clients.values()].map((c) => c.sent), webSockets: tcp.connections,
      frames: frames.length, exact: frames.filter((f) => f.exact).length, failures: r.failures ?? [], error: r.error ?? null };
  } finally {
    await call("DELETE", `/session/${sid}`).catch(() => {});
  }
}

/** A seeded shuffle (mulberry32), so the order is the protocol's and can be read back. */
function shuffled(list, seed) {
  let s = seed >>> 0;
  const rand = () => ((s = (s + 0x6d2b79f5) >>> 0), (((s ^ (s >>> 15)) * (1 | s)) >>> 0) / 2 ** 32);
  const out = [...list];
  for (let i = out.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [out[i], out[j]] = [out[j], out[i]]; }
  return out;
}

const order = shuffled(Array.from({ length: ROUNDS }, (_, r) => Object.keys(ARMS).map((arm) => [arm, r])).flat(), SEED);
for (const [k, [arm, r]] of order.entries()) {
  let row;
  try {
    row = await round(arm);
  } catch (e) {
    row = { error: `driver: ${e.message}` };
  }
  appendFileSync(`${RUN}/rows.jsonl`, `${JSON.stringify({ at: new Date().toISOString(), order: k, round: r, arm, ...row })}\n`);
  console.log(`${k} ${arm}: ${row.overWebSocket ? "WebSocket" : "WebTransport"}, ${row.sessions} WebTransport sessions, ${row.webSockets} WebSockets, ${row.exact}/${FRAMES} exact, return ${row.returned?.how ?? "-"} ${row.error ?? ""}`);
  await sleep(2000);
}
process.exit(0);
