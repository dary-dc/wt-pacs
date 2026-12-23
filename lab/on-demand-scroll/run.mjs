// A timed scroll over frames kept on the device, on the product's viewer under on demand, one arm a patched copy of the
// client; `?opts={}` loads the lab hooks, `?scroll=1` (lab/viewer/hooks.js) records the paints: docs/client/evidence/on-demand-past-the-decoder.md §Protocol.
//
//   NODE_PATH=$(npm root -g) node lab/on-demand-scroll/run.mjs --series X.sbnd --out rows.jsonl
//     [--arms today,aa,a,b,c] [--rest-arms today,c] [--speeds 10,20,30,40] [--rounds 5] [--first-round 0] [--seed 20261223]
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const HERE = path.join(ROOT, "lab/on-demand-scroll");
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const list = (k, d) => arg(k, d).split(",");
const SERIES = path.resolve(arg("--series"));
const OUT = path.resolve(arg("--out"));
const SEED = Number(arg("--seed", "20261223"));
/** Each arm's patch of the release's client; `aa` is today again, the A/A arm. */
const PATCHES = { today: null, aa: null, a: "a-nearer.patch", b: "b-let-go.patch", c: "c-from-kept.patch" };
const ARMS = list("--arms", "today,aa,a,b,c");
const SPEEDS = list("--speeds", "10,20,30,40").map(Number);
/** ms after the reader's last step that its frame may still take. */
const SETTLE_MS = 5000;
/** ms from frame 0 shown to the first step: none in every arm, and a second's rest in the arms `--rest-arms` names. */
const RESTS = { 0: ARMS, 1000: list("--rest-arms", "today,c").filter((a) => ARMS.includes(a)) };

const T = mkdtempSync(path.join(tmpdir(), "on-demand-scroll-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });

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

function metadataOf(sbnd) {
  const b = readFileSync(sbnd);
  return JSON.parse(b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)).toString());
}

/** The series server on a fresh certificate; the transport file every arm's page dials. */
async function serve() {
  const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) })
    .toString().split(" ")[0];
  const port = await freeUdpPort();
  const server = spawn(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server"), ["--port", String(port), "--bind", "127.0.0.1",
    "--series", SERIES, "--cert-pem", cert, "--key-pem", key, "--max-sessions-per-address", "64"], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, /transport=/);
  writeFileSync(`${T}/metadata.json`, JSON.stringify(metadataOf(SERIES)));
  writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
}

/** Arm `name`'s copy of the page's files, its patch applied, on a static host of its own: an origin, so a store, of its own. */
async function host(name) {
  const dir = `${T}/${name}`;
  for (const p of ["client", "lab/viewer", "lab/frame-clock", "server/dev-server.py"]) cpSync(path.join(ROOT, p), path.join(dir, p), { recursive: true });
  if (PATCHES[name]) execFileSync("git", ["apply", path.join(HERE, PATCHES[name])], { cwd: dir });
  const http = spawn("python3", [`${dir}/server/dev-server.py`, "--port", "0", "--metadata", `${T}/metadata.json`, "--transport", `${T}/transport.json`],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, p] = await started(http, /port=(\d+)/);
  return `http://127.0.0.1:${p}/client/viewer/`;
}

/** mulberry32: the schedule's order, reproducible from `--seed`. */
function random(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffled(xs, rand) {
  const a = [...xs];
  for (let k = a.length - 1; k > 0; k--) {
    const j = Math.floor(rand() * (k + 1));
    [a[k], a[j]] = [a[j], a[k]];
  }
  return a;
}

/** The machine's busy share between two reads of /proc/stat. */
const cpu = () => readFileSync("/proc/stat", "utf8").split("\n")[0].split(/\s+/).slice(1).map(Number);
const busy = (a, b) => {
  const d = b.map((x, k) => x - a[k]);
  const total = d.reduce((s, x) => s + x, 0);
  return total ? 1 - (d[3] + d[4]) / total : null;
};

async function opened(context, url) {
  const tab = await context.newPage();
  const errors = [];
  tab.on("pageerror", (e) => errors.push(e.message));
  await tab.goto(url);
  await tab.waitForFunction(() => globalThis.__scroll, null, { timeout: 60000 });
  return { tab, errors };
}

/** The whole series kept on this origin's store: a whole-series visit until every frame is held, then its writes' quiet. */
async function keep(context, url, n) {
  const { tab } = await opened(context, `${url}?preset=whole-series&scroll=1&opts=%7B%7D`);
  await tab.waitForFunction((n) => globalThis.__scroll.view.ledger().then((l) => l.frames.length >= n), n, { timeout: 120000, polling: 500 });
  await tab.waitForTimeout(3000);
  await tab.close();
}

/** One scroll: a fresh on-demand tab, frame 0 shown, `restMs`, `steps` one every `everyMs`, the last step's frame or SETTLE_MS. */
async function scroll(context, url, steps, everyMs, restMs) {
  const { tab, errors } = await opened(context, `${url}?preset=on-demand&scroll=1&opts=%7B%7D`);
  await tab.waitForFunction(() => globalThis.__scroll.painted.some((e) => e.type === "shown" && e.i === 0), null, { timeout: 60000 });
  await tab.waitForTimeout(restMs);
  const before = cpu();
  const r = await tab.evaluate(async ({ steps, everyMs, settle }) => {
    const s = globalThis.__scroll;
    const kept = (await s.view.strip()).states.filter((x) => x >= 2).length;
    const from = s.painted.length;
    const stepped = await s.steps(steps, everyMs);
    const last = stepped.at(-1);
    const end = performance.now() + settle;
    while (performance.now() < end && !s.painted.slice(from).some((e) => e.type === "shown" && e.i === last.i && e.drawnMs + s.issuedAt >= last.at)) {
      await new Promise((r) => setTimeout(r, 5));
    }
    const ledger = await s.view.ledger();
    const { paintMs, decodeMs } = await s.view.telemetry();
    return { kept, stepped, issuedAt: s.issuedAt, events: s.painted.slice(from), held: ledger.frames.length, paintMs, decodeMs: decodeMs.exact };
  }, { steps, everyMs, settle: SETTLE_MS });
  const cpuBusy = busy(before, cpu());
  await tab.close();
  return { ...r, cpuBusy, errors };
}

async function main() {
  const { chromium } = createRequire(import.meta.url)("playwright");
  await serve();
  const n = metadataOf(SERIES).frameCount;
  const urls = {};
  for (const a of ARMS) urls[a] = await host(a);
  const context = await chromium.launchPersistentContext(`${T}/profile`, { executablePath: process.env.CHROME_PATH || undefined,
    viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });
  for (const a of ARMS) await keep(context, urls[a], n);
  // Down the series and back: every frame stepped twice, each once in each direction.
  const steps = [...Array.from({ length: n - 1 }, (_, k) => k + 1), ...Array.from({ length: n - 1 }, (_, k) => n - 2 - k)];
  const cells = Object.entries(RESTS).flatMap(([restMs, arms]) => arms.flatMap((arm) => SPEEDS.map((speed) => ({ arm, speed, restMs: Number(restMs) }))));
  const first = Number(arg("--first-round", "0"));
  for (let round = first; round < first + Number(arg("--rounds", "5")); round++) {
    for (const { arm, speed, restMs } of shuffled(cells, random(SEED + round))) {
      const r = await scroll(context, urls[arm], steps, 1000 / speed, restMs);
      appendFileSync(OUT, `${JSON.stringify({ round, arm, speed, restMs, series: path.basename(SERIES), n, at: new Date().toISOString(), ...r })}\n`);
      console.log(`round ${round} ${arm} ${speed}/s rest ${restMs}: kept ${r.kept}, held ${r.held}, cpu ${r.cpuBusy?.toFixed(2)}${r.errors.length ? `, errors ${r.errors.length}` : ""}`);
    }
  }
  await context.close();
}

await main();
process.exit(0);
