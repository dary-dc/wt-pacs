/**
 * The tries of a plan, one relay each: the relay's link for the try's cell, a fresh browser context, the page,
 * the cut. Each try's row is appended as it lands. claude/fill-cut-cost:docs/transport/evidence/fill-cut-cost.md
 *
 *   NODE_PATH=$(npm root -g) node lab/fill-cut/run.mjs --plan plan.jsonl --out rows.jsonl \
 *     --base http://127.0.0.1:HTTP --server SRV --relay IN --control CTRL
 */
import fs from "node:fs";
import dgram from "node:dgram";
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : undefined; };
const [PLAN, OUT, BASE] = [arg("--plan"), arg("--out"), arg("--base")];
const [SERVER, RELAY, CONTROL] = ["--server", "--relay", "--control"].map((k) => Number(arg(k)));
const ROOT = new URL("../..", import.meta.url).pathname;
const sock = dgram.createSocket("udp4");

function startRelay({ rateKbit, rttMs }) {
  const relay = spawn("python3", [`${ROOT}lab/scripts/link_impair.py`, "--udp", `${RELAY}:${SERVER}`,
    "--control-port", String(CONTROL), "--rate-kbit", String(rateKbit), "--delay-ms", String(rttMs / 2),
    "--queue-ms", String(rttMs), "--self-timing"]);
  let out = "";
  relay.stdout.on("data", (d) => { out += d; });
  relay.stderr.on("data", (d) => { out += d; });
  const ready = new Promise((resolve, reject) => {
    const t = setInterval(() => { if (out.includes("READY")) { clearInterval(t); resolve(); } }, 20);
    relay.on("exit", () => { clearInterval(t); reject(new Error(`relay exited: ${out}`)); });
  });
  const stop = () => new Promise((resolve) => { relay.on("exit", () => resolve(out)); relay.kill("SIGTERM"); });
  return { ready, stop };
}

/** Unix ms at which the dial's reads first reach `bytes`, or null. */
function reachedAt(reads, bytes) {
  let sum = 0;
  for (const r of reads) if ((sum += r.bytes) >= bytes) return r.at;
  return null;
}

function derive(t, r) {
  const reads = r.events.filter((e) => e.kind === "read" && e.at >= r.askedAt);
  const cutDial = reads[0]?.dial ?? null;
  const before = reads.filter((e) => e.dial === cutDial);
  const received = before.reduce((s, e) => s + e.bytes, 0);
  const redial = r.events.find((e) => e.kind === "dial" && e.dial > cutDial) ?? null;
  const ready = redial && r.events.find((e) => e.kind === "dial-ready" && e.dial === redial.dial);
  const again = redial ? reads.filter((e) => e.dial === redial.dial) : [];
  const whole = reachedAt(again, r.wireBytes);
  const rest = received > 0 && received < r.wireBytes ? reachedAt(again, r.wireBytes - received) : null;
  const ms = (a, b) => (a === null || b === null || a === undefined || b === undefined ? null : Math.round((a - b) * 10) / 10);
  return {
    receivedBeforeCut: received,
    wholeBeforeCut: received >= r.wireBytes,
    redialToReadyMs: ms(ready?.at, redial?.at),
    redialToFrameMs: ms(r.arrivedAt, redial?.at),
    redialToWholeReadMs: ms(whole, redial?.at),
    redialToRestReadMs: ms(rest, redial?.at),
    savedMs: ms(whole, rest),
    cutToRedialMs: ms(redial?.at, r.cutAt),
    readsAgain: again.length,
  };
}

const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_PATH || chromium.executablePath(),
  args: ["--no-proxy-server", "--disable-background-networking", "--disable-background-timer-throttling", "--disable-renderer-backgrounding"] });
const plan = fs.readFileSync(PLAN, "utf8").trim().split("\n").map((l) => JSON.parse(l));
const done = new Set(fs.existsSync(OUT) ? fs.readFileSync(OUT, "utf8").trim().split("\n").filter(Boolean).map((l) => JSON.parse(l).try) : []);
for (const t of plan) {
  if (done.has(t.try)) continue;
  const relay = startRelay(t);
  await relay.ready;
  const context = await browser.newContext();
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.exposeBinding("cutPath", () => new Promise((ok) => sock.send("cut", CONTROL, "127.0.0.1", () => ok())));
  const startedAt = Date.now();
  await page.goto(`${BASE}/lab/fill-cut/index.html?warm=${t.warm}&frame=${t.frame}&bytes=${t.bytes}&cut=${t.cut}`);
  const r = await page.waitForFunction(() => globalThis.__fillCut, null, { timeout: 90_000, polling: 50 })
    .then((h) => h.jsonValue(), (e) => ({ timedOut: String(e.message).split("\n")[0] }));
  await context.close();
  const relayLog = await relay.stop();
  const timing = relayLog.split("\n").find((l) => l.startsWith("self-timing")) ?? "";
  const row = { ...t, tookMs: Date.now() - startedAt, errors, relayTiming: timing, relayVoid: timing.includes("VOID") };
  Object.assign(row, r.timedOut ? { failed: r.timedOut } : { failed: r.failed, resumes: r.resumedAt.length, ...derive(t, r), events: r.events, askedAt: r.askedAt, cutAt: r.cutAt, arrivedAt: r.arrivedAt });
  fs.appendFileSync(OUT, JSON.stringify(row) + "\n");
  console.log(`try ${t.try} ${t.cell} ${t.bytes} cut ${t.cut}: received ${row.receivedBeforeCut} redial->frame ${row.redialToFrameMs} saved ${row.savedMs}${row.relayVoid ? " VOID" : ""}${row.failed ? ` failed ${row.failed}` : ""}`);
}
await browser.close();
sock.close();
