// SCROLL-FEEL's browser check: each ?scroll= mode does what its line says, judged from the page's own paint log, a
// decoder floored at a phone's 135 ms. A crafted series: one 16-bit grey frame 60 times. docs/queue/SCROLL-FEEL.md
//
//   NODE_PATH=$(npm root -g) node lab/scroll-feel/check.mjs [--floor 135] [--rate 40] [--out rows.jsonl]
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const FLOOR = Number(arg("--floor", 135));
const RATE = Number(arg("--rate", 40));
const OUT = arg("--out");
/** `?fill=`: 0 asks only what the hand and the path name; 1, the product's default, the series as well. */
const FILL = arg("--fill", "0");
const N = 60;
const T = mkdtempSync(path.join(tmpdir(), "scroll-feel-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const failures = [];
const say = (ok, why) => ok || failures.push(why);
const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function host() {
  mkdirFrames();
  const target = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release");
  execFileSync(`${target}/pack-series`, ["--metadata", `${T}/metadata.json`, "--frames", `${T}/frames`, "--output", `${T}/s.sbnd`], { stdio: "ignore" });
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/key.pem`, "-out", `${T}/cert.pem`,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${T}/cert.pem`, "-outform", "DER"]) }).toString().split(" ")[0];
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  const server = spawn(`${target}/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--series", `${T}/s.sbnd`, "--cert-pem", `${T}/cert.pem`, "--key-pem", `${T}/key.pem`], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, /transport=/);
  writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${T}/metadata.json`, "--transport", `${T}/transport.json`], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, p] = await started(http, /port=(\d+)/);
  return `http://127.0.0.1:${p}/`;
}

function mkdirFrames() {
  execFileSync("mkdir", ["-p", `${T}/frames`]);
  const d = readFileSync(path.join(ROOT, "client/contract/frames/grey-16.xxh3"), "utf8").trim();
  for (let i = 0; i < N; i++) execFileSync("cp", [path.join(ROOT, "client/contract/frames/grey-16.j2c"), `${T}/frames/${String(i).padStart(3, "0")}.htj2k`]);
  writeFileSync(`${T}/metadata.json`, JSON.stringify({ frameCount: N, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT",
    window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: Array(N).fill(d) } }));
}

/** The hand moved `steps` slices by `how` at `RATE` a second, then still for 1.5 s; the log from the first move. */
async function run(tab, how, steps) {
  const from = (await tab.evaluate(() => globalThis.__scrollLog())).length;
  if (how === "slider") {
    await tab.locator("#slice").fill(String(steps));
  } else {
    for (let k = 0; k < steps; k++) {
      if (how === "keys") await tab.keyboard.press("ArrowRight");
      else await tab.mouse.wheel(0, 100);
      await sleep(1000 / RATE);
    }
  }
  // The label mid-scroll, read on both sides of the log so that no paint falls between them.
  const mid = await tab.evaluate(async () => {
    const text = () => document.getElementById("status").textContent;
    const before = text();
    const log = await globalThis.__scrollLog();
    return before === text() ? { label: Number(before.match(/^frame (\d+)/)?.[1]) - 1, painted: log.findLast((e) => e.painted !== undefined)?.painted } : null;
  });
  await sleep(1500);
  const log = (await tab.evaluate(() => globalThis.__scrollLog())).slice(from);
  const status = await tab.locator("#status").textContent();
  return { log, status, mid };
}

/** What the log says: the slices painted on the way, the largest step, the picture's lag behind the hand, the end. */
function read(log) {
  const paints = log.filter((e) => e.painted !== undefined);
  const hands = log.filter((e) => e.painted === undefined);
  const reached = new Map();
  for (const h of hands) if (!reached.has(h.hand)) reached.set(h.hand, h.t);
  const lags = paints.map((p) => p.t - (reached.get(p.painted) ?? p.t)).sort((a, b) => a - b);
  const steps = paints.slice(1).map((p, k) => Math.abs(p.painted - paints[k].painted));
  const lastHand = hands.at(-1);
  const end = paints.at(-1);
  const span = hands.length > 1 ? (hands.at(-1).t - hands[0].t) / 1000 : 0;
  return {
    handPerS: span ? Math.round((hands.length - 1) / span) : null, painted: paints.length, distinct: new Set(paints.map((p) => p.painted)).size, maxStep: Math.max(0, ...steps),
    lagMedianMs: Math.round(lags[lags.length >> 1] ?? 0), lagMaxMs: Math.round(lags.at(-1) ?? 0),
    end: end?.painted, hand: lastHand?.hand, settleMs: end && lastHand ? Math.round(end.t - lastHand.t) : null,
    behindAtPaint: paints.filter((p) => p.painted !== p.hand).length,
    // Paints begun once the hand had been still for `close`'s 100 ms, with 50 ms for one already in flight.
    afterStop: lastHand ? paints.filter((p) => p.t - lastHand.t >= 150).map((p) => p.painted) : [],
  };
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const url = await host();
const rows = [];
for (const mode of ["newest", "every", "close", "nearest"]) {
  for (const how of ["keys", "wheel", "slider"]) {
    const tab = await (await browser.newContext({ viewport: { width: 800, height: 600 } })).newPage();
    tab.on("pageerror", (e) => failures.push(`${mode} ${how}: page error: ${e.message}`));
    await tab.goto(`${url}?scroll=${mode}&fill=${FILL}&opts=${encodeURIComponent(JSON.stringify({ decodeAtLeastMs: FLOOR }))}`);
    await tab.waitForFunction(() => globalThis.__scrollLog && /^frame 1 of/.test(document.getElementById("status").textContent), null, { timeout: 60000 });
    await tab.mouse.move(400, 300);
    const steps = 30;
    const { log, status, mid } = await run(tab, how, steps);
    const r = { mode, how, fill: FILL, floorMs: FLOOR, ratePerS: how === "slider" ? null : RATE, steps, ...read(log) };
    rows.push(r);
    if (OUT) appendFileSync(OUT, `${JSON.stringify(r)}\n`);
    console.log(JSON.stringify(r));
    const label = Number(status.match(/^frame (\d+)/)?.[1]) - 1;
    say(r.end === r.hand && r.hand === steps, `${mode} ${how}: ended on ${r.end}, the hand on ${r.hand}, not ${steps}`);
    say(label === r.end, `${mode} ${how}: the label names ${label}, the paint ${r.end}`);
    say(!mid || mid.label === mid.painted, `${mode} ${how}: mid-scroll the label names ${mid?.label}, the paint ${mid?.painted}`);
    say(/hand at \d+/.test(status), `${mode} ${how}: no hand on the label: ${status}`);
    if (mode === "newest") say(r.behindAtPaint === 0, `${mode} ${how}: ${r.behindAtPaint} paints not at the hand`);
    if (mode === "every") say(r.maxStep <= 1 && r.distinct === steps, `${mode} ${how}: steps up to ${r.maxStep}, ${r.distinct} slices painted of the ${steps} passed`);
    if (mode === "close") say(r.afterStop.every((i) => i === r.hand), `${mode} ${how}: painted ${r.afterStop} after the hand stopped on ${r.hand}, not the frame under it at once`);
    if (mode === "nearest" && how === "keys" && FILL === "0") say(r.behindAtPaint > 0, `${mode} ${how}: nothing but the hand's frame painted while it outran the decoder`);
    // A slider jump stops at once, so `close` paints the frame under the hand: its line's last clause.
    if (mode === "close" && how !== "slider" && r.behindAtPaint) say(r.maxStep > 1 && r.distinct < steps + 1 && r.distinct > 2, `${mode} ${how}: ${r.distinct} slices painted, steps up to ${r.maxStep}: not every slice, not the newest alone`);
    await tab.context().close();
  }
}
await browser.close();
for (const f of failures) console.log(`FAIL ${f}`);
console.log(failures.length ? `SCROLL-FEEL CHECK FAILED (${failures.length})` : "SCROLL-FEEL CHECK OK");
process.exit(failures.length ? 1 : 0);
