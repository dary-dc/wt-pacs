// WINDOW-STRIP's timing: `?strip=1` on and off against the parent, interleaved, with an A/A arm, in headless Chromium over
// loopback. Each run a fresh profile (no cache between runs), the lab's 25 slices/s sawtooth from frame 0 on screen
// (lab/viewer/trace.js), the result posted by lab/viewer/levers.js. docs/lines/client.md, WINDOW-STRIP
//
//   PARENT=tree FRAMES=200 ROUNDS=16 [FIRST=0] MODES=fill,asks OUT=rows.tsv NODE_PATH=$(npm root -g) node lab/window-strip/time.mjs
//   Arms: A and A2 the parent (A2 the noise floor), B this tree with the strip off, S on. Rows: arm round mode first_ms
//   fill_ms missing_ms painted_ms, where missing_ms is the trace's mean time a step's frame was not here and painted_ms
//   the mean ms from a step up to its frame's first paint; a run with no result, VOID.
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const env = process.env;
const PARENT = path.resolve(env.PARENT);
const FRAMES = Number(env.FRAMES ?? 200);
const ROUNDS = Number(env.ROUNDS ?? 16);
const FIRST = Number(env.FIRST ?? 0);
const MODES = (env.MODES ?? "fill,asks").split(",");
const OUT = env.OUT ?? "rows.tsv";
const { order } = await import(path.join(ROOT, "lab/order.mjs"));
const T = mkdtempSync(path.join(tmpdir(), "window-strip-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

// The series: FRAMES copies of the contract's 16-bit grey codestream, each with its digest, as lab/demo-metrics/fill.sh makes it.
mkdirSync(`${T}/frames`);
const digest = readFileSync(path.join(ROOT, "client/contract/frames/grey-16.xxh3"), "utf8").trim();
for (let i = 0; i < FRAMES; i++) copyFileSync(path.join(ROOT, "client/contract/frames/grey-16.j2c"), `${T}/frames/${String(i).padStart(3, "0")}.htj2k`);
const meta = { frameCount: FRAMES, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT", window: { center: [30000], width: [60000], function: "LINEAR" },
  digests: { algorithm: "xxh3-64", frames: Array(FRAMES).fill(digest) } };
writeFileSync(`${T}/metadata.json`, JSON.stringify(meta));
const bin = (name) => path.join(env.CARGO_TARGET_DIR ?? path.join(ROOT, "target"), "release", name);
execFileSync(bin("pack-series"), ["--metadata", `${T}/metadata.json`, "--frames", `${T}/frames`, "--output", `${T}/s.sbnd`]);

// One server for both trees; each tree's own static host serves its client and lab.
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/key.pem`, "-out", `${T}/cert.pem`,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${T}/cert.pem`, "-outform", "DER"]) }).toString().split(" ")[0];
const udp = createSocket("udp4");
await new Promise((r) => udp.bind(0, "127.0.0.1", r));
const port = udp.address().port;
await new Promise((r) => udp.close(r));
const server = spawn(bin("series-server"), ["--port", String(port), "--bind", "127.0.0.1", "--series", `${T}/s.sbnd`, "--cert-pem", `${T}/cert.pem`, "--key-pem", `${T}/key.pem`],
  { stdio: ["ignore", "pipe", "inherit"] });
children.push(server);
await started(server, /transport=/);
writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
async function host(tree) {
  const http = spawn("python3", [path.join(tree, "server/dev-server.py"), "--port", "0", "--metadata", `${T}/metadata.json`, "--transport", `${T}/transport.json`],
    { cwd: tree, stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, p] = await started(http, /port=(\d+)/);
  return `http://127.0.0.1:${p}/`;
}
const pages = { parent: await host(PARENT), self: await host(ROOT) };

// The page posts hello, filled and result to `<post><tag>/`; the run ends on its result.
const waiting = new Map();
const posts = createServer((req, res) => {
  let body = "";
  req.on("data", (d) => (body += d));
  req.on("end", () => {
    res.writeHead(204, { "access-control-allow-origin": "*" }).end();
    const [, tag, what] = req.url.split("/");
    if (what === "result") waiting.get(tag)?.(JSON.parse(body));
  });
});
await new Promise((r) => posts.listen(0, "127.0.0.1", r));
const postUrl = `http://127.0.0.1:${posts.address().port}/`;

const ARMS = { A: ["parent", ""], A2: ["parent", ""], B: ["self", ""], S: ["self", "&strip=1"] };
const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: env.CHROME_PATH || undefined });
let runs = 0;

async function run(arm, round, mode) {
  const [tree, query] = ARMS[arm];
  const tag = `r${runs++}`;
  const result = new Promise((resolve) => {
    waiting.set(tag, resolve);
    setTimeout(() => resolve({ error: "no result in 60 s" }), 60000).unref();
  });
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });
  try {
    const tab = await context.newPage();
    await tab.goto(`${pages[tree]}?post=${encodeURIComponent(`${postUrl}${tag}/`)}&trace=sawtooth${mode === "asks" ? "&preset=on-demand" : ""}${query}`);
    const r = await result;
    const cells = r.error || r.failures?.length ? ["VOID", "VOID", "VOID", "VOID"]
      : [r.firstShown - r.issuedAt, r.fillMs ?? "NA", r.trace?.missingMs, r.painted?.forwardMs].map((x) => (typeof x === "number" ? x.toFixed(1) : String(x)));
    appendFileSync(OUT, `${[arm, round, mode, ...cells].join("\t")}\n`);
    if (r.error || r.failures?.length) console.error(`${arm} ${round} ${mode}: ${r.error ?? JSON.stringify(r.failures)}`);
  } finally {
    waiting.delete(tag);
    await context.close();
  }
}

for (let round = FIRST; round < FIRST + ROUNDS; round++) {
  for (const mode of MODES) for (const arm of order(Object.keys(ARMS), round)) await run(arm, round, mode);
  console.log(`round ${round} done`);
}
await browser.close();
process.exit(0);
