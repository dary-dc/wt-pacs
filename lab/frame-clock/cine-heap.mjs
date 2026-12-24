// The view worker's heap over a reader's cine, arms interleaved: docs/client/evidence/frame-clock-in-a-worker.md §The cine's paints kept only for a lab
//
//   NODE_PATH=$(npm root -g) node lab/frame-clock/cine-heap.mjs --out ROWS.csv [--seconds 600] [--pairs 3] [--order] ARM=CHECKOUT ...
//   (run from a checkout with target/release/series-server and pack-series built; each CHECKOUT serves its own client/)
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, copyFileSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const SECONDS = Number(arg("--seconds", 600));
const OUT = arg("--out");
const SAMPLE_S = 60;
const PAIRS = Number(arg("--pairs", 3));
const ARMS = process.argv.filter((a) => /^\w+=\//.test(a)).map((a) => a.split("="));
const T = mkdtempSync(path.join(tmpdir(), "cine-heap-"));
const children = [];
process.on("exit", () => children.forEach((c) => c.kill("SIGKILL")));

/** Each round of arms in its own Fisher-Yates order on mulberry32, so the order is the protocol's, not the run's. */
function seeded(items, rounds, seed) {
  let s = seed;
  const rand = () => ((s = (s + 0x6d2b79f5) | 0), (((s ^ (s >>> 15)) * (1 | s)) ^ 0) >>> 0) / 2 ** 32;
  const order = [];
  for (let r = 0; r < rounds; r++) {
    const a = [...items];
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    order.push(...a);
  }
  return order;
}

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

/** run_check.sh's three-frame grey series, at 30 frames a second. */
function series() {
  mkdirSync(`${T}/frames`);
  for (const i of ["000", "001", "002"]) copyFileSync(`${ROOT}/client/contract/frames/grey-16.j2c`, `${T}/frames/${i}.htj2k`);
  const d = readFileSync(`${ROOT}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
  const meta = { frameCount: 3, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT", frameTimeMs: 1000 / 30,
    window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: [d, d, d] } };
  writeFileSync(`${T}/metadata.json`, JSON.stringify(meta));
  execFileSync(`${ROOT}/target/release/pack-series`, ["--metadata", `${T}/metadata.json`, "--frames", `${T}/frames`, "--output", `${T}/s.sbnd`]);
  writeFileSync(`${T}/s.json`, JSON.stringify(meta));
  return `${T}/s.sbnd`;
}

async function serve(sbnd, checkout) {
  const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
  const port = await freeUdpPort();
  const server = spawn(`${ROOT}/target/release/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--series", sbnd, "--cert-pem", cert, "--key-pem", key],
    { stdio: ["ignore", "pipe", "inherit"] });
  await started(server, /transport=/);
  writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
  const http = spawn("python3", [`${checkout}/server/dev-server.py`, "--port", "0", "--metadata", `${T}/s.json`, "--transport", `${T}/transport.json`],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server, http);
  const [, p] = await started(http, /port=(\d+)/);
  return { url: `http://127.0.0.1:${p}/`, stop: () => [server, http].forEach((c) => c.kill("SIGKILL")) };
}

/** A CDP session on the view worker, through the browser's own endpoint: playwright gives none for a worker. */
async function workerHeap(debugPort) {
  const { webSocketDebuggerUrl } = await (await fetch(`http://127.0.0.1:${debugPort}/json/version`)).json();
  const ws = new WebSocket(webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let id = 0;
  const waiting = new Map();
  ws.onmessage = ({ data }) => { const m = JSON.parse(data); waiting.get(m.id)?.(m); };
  const send = (method, params = {}, sessionId) => new Promise((r) => { waiting.set(++id, r); ws.send(JSON.stringify({ id, method, params, sessionId })); });
  const { targetInfos } = (await send("Target.getTargets")).result;
  const view = targetInfos.find((t) => t.type === "worker" && t.url.includes("view-worker"));
  const { sessionId } = (await send("Target.attachToTarget", { targetId: view.targetId, flatten: true })).result;
  return {
    async read() {
      await send("HeapProfiler.collectGarbage", {}, sessionId);
      return (await send("Runtime.getHeapUsage", {}, sessionId)).result.usedSize;
    },
    close: () => ws.close(),
  };
}

async function run(arm, checkout, sbnd, round) {
  const host = await serve(sbnd, checkout);
  const debugPort = 9300 + round;
  const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ args: [`--remote-debugging-port=${debugPort}`] });
  const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
  page.on("pageerror", (e) => console.error(`${arm}: page error: ${e.message}`));
  await page.goto(host.url);
  await page.waitForTimeout(5000);
  const heap = await workerHeap(debugPort);
  await page.click("#cine");
  const playing = await page.textContent("#cine");
  for (let s = 0; s <= SECONDS; s += SAMPLE_S) {
    if (s) await page.waitForTimeout(SAMPLE_S * 1000);
    const row = [round, arm, s, await heap.read(), playing === "❚❚" ? 1 : 0].join(",");
    appendFileSync(OUT, row + "\n");
    console.log(row);
  }
  heap.close();
  await browser.close();
  host.stop();
}

const sbnd = series();
const order = seeded(ARMS, PAIRS, 20261224);
if (process.argv.includes("--order")) (console.log(order.map(([a]) => a).join(" ")), process.exit(0));
appendFileSync(OUT, "round,arm,seconds,worker_heap_used_bytes,playing\n");
for (const [round, [arm, checkout]] of order.entries()) await run(arm, checkout, sbnd, round);
process.exit(0);
