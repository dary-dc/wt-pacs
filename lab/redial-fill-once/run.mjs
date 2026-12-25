/**
 * The tries, REL and FIX interleaved in a seeded order, one relay and one fresh browser context each; each row
 * appended as it lands, so a rerun with the same seed resumes. docs/client/evidence/a-run-waiting-on-a-dial.md
 *
 *   NODE_PATH=$(npm root -g) node lab/redial-fill-once/run.mjs --out rows.jsonl --rounds N --seed S \
 *     --base http://127.0.0.1:HTTP --server SRV --relay IN --idle MS --bytes B
 */
import fs from "node:fs";
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : undefined; };
const [OUT, BASE] = [arg("--out"), arg("--base")];
const [ROUNDS, SEED, SERVER, RELAY, IDLE, BYTES] = ["--rounds", "--seed", "--server", "--relay", "--idle", "--bytes"].map((k) => Number(arg(k)));
const CELL = { rateKbit: 20_000, rttMs: 60, stepMs: 16 };
const ROOT = new URL("../..", import.meta.url).pathname;

function mulberry32(a) {
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const random = mulberry32(SEED);
const plan = [];
for (let round = 0; round < ROUNDS; round++) {
  const arms = random() < 0.5 ? ["rel", "fix"] : ["fix", "rel"];
  for (const arm of arms) plan.push({ try: plan.length, round, arm, seed: SEED, ...CELL, idleMs: IDLE, bytes: BYTES });
}

function startRelay({ rateKbit, rttMs }) {
  const relay = spawn("python3", [`${ROOT}lab/scripts/link_impair.py`, "--udp", `${RELAY}:${SERVER}`,
    "--rate-kbit", String(rateKbit), "--delay-ms", String(rttMs / 2), "--queue-ms", String(rttMs), "--self-timing"]);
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

const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_PATH || chromium.executablePath(),
  args: ["--no-proxy-server", "--disable-background-networking", "--disable-background-timer-throttling", "--disable-renderer-backgrounding"] });
const done = new Set(fs.existsSync(OUT) ? fs.readFileSync(OUT, "utf8").trim().split("\n").filter(Boolean).map((l) => JSON.parse(l).try) : []);
for (const t of plan) {
  if (done.has(t.try)) continue;
  const relay = startRelay(t);
  await relay.ready;
  const context = await browser.newContext();
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto(`${BASE}/lab/redial-fill-once/index.html?arm=${t.arm}&step=${t.stepMs}&idle=${t.idleMs}&bytes=${t.bytes}`);
  const r = await page.waitForFunction(() => globalThis.__redial, null, { timeout: 90_000, polling: 50 })
    .then((h) => h.jsonValue(), (e) => ({ timedOut: String(e.message).split("\n")[0] }));
  await context.close();
  const timing = (await relay.stop()).split("\n").find((l) => l.startsWith("self-timing")) ?? "";
  const row = { ...t, errors, relayTiming: timing, relayVoid: timing.includes("VOID"), ...r };
  if (!r.timedOut) row.sentPerNeeded = Math.round((r.readBytes / r.neededBytes) * 1000) / 1000;
  fs.appendFileSync(OUT, JSON.stringify(row) + "\n");
  console.log(`try ${t.try} ${t.arm}: ${row.sentPerNeeded ?? row.timedOut}× (frames ${r.frames?.length}, dials ${r.dialsAfter})${row.relayVoid ? " VOID" : ""}`);
}
await browser.close();
