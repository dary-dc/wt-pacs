/**
 * handover.py's round on one host, for checking the tool, not the phone: the relay's `rebind` gives the server a
 * new client address under a live session (a move), its `cut` loses the path (a death). Writes handover.py's rows.
 * docs/transport/evidence/connection-migration.md §5
 *
 *   NODE_PATH=$(npm root -g) node lab/session-survival/handover_dry.mjs --base URL --control PORT --out rows.jsonl
 *     [--events rebind,rebind|cut|rebind,cut] [--rounds 2] [--arms built|fetch] [--fill 40] [--pace 250] [--at 3,6]
 *     [--series dry]
 * CHROME_ARGS adds launch flags (fetch_dry.sh's: QUIC forced to the relay, its certificate trusted).
 */
import fs from "node:fs";
import dgram from "node:dgram";
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const BASE = arg("--base");
const CONTROL = Number(arg("--control"));
const OUT = arg("--out");
const EVENTS = arg("--events", "rebind,rebind").split(",");
const AT = arg("--at", "3,6").split(",").map(Number);
const ROUNDS = Number(arg("--rounds", 2));
const ARMS = arg("--arms", "built").split(",");
const FILL = Number(arg("--fill", 40));
const PACE = Number(arg("--pace", 250));
const SERIES = arg("--series", "dry");
/** `--clients release=/client/arm-release/consumer.js`: that variant loads another copy of the client, a past revision. */
const CLIENTS = Object.fromEntries(arg("--clients", "").split(",").filter(Boolean).map((kv) => kv.split("=")));
const clientOf = (v) => (CLIENTS[v] ? `&client=${CLIENTS[v]}` : "");

const sock = dgram.createSocket("udp4");
const poke = (m) => new Promise((r) => sock.send(m, CONTROL, "127.0.0.1", () => r()));
const browser = await chromium.launch({ args: ["--disable-background-timer-throttling", "--disable-renderer-backgrounding",
  ...(process.env.CHROME_ARGS ?? "").split(" ").filter(Boolean)] });
console.log(`chromium ${browser.version()}`);

async function oneRound(arm, round) {
  const page = await browser.newPage();
  if (process.env.DEBUG) page.on("console", (m) => console.log(`  [page] ${m.text()}`)).on("pageerror", (e) => console.log(`  [error] ${e.message}`));
  const began = Date.now();
  const fetchArm = arm === "fetch" ? `&arm=fetch&series=${SERIES}&tag=r${round}-${began}` : "";
  await page.goto(`${BASE}/lab/session-survival/index.html?variant=${arm}${clientOf(arm)}&fill=${FILL}&pace=${PACE}${fetchArm}`);
  await page.waitForFunction(() => globalThis.__wtpacsReady, null, { timeout: 30000 });
  const start = Date.now();
  const switches = [];
  for (const [k, event] of EVENTS.entries()) {
    await new Promise((r) => setTimeout(r, Math.max(0, start + AT[k] * 1000 - Date.now())));
    switches.push({ to: event, at: await page.evaluate(() => performance.timeOrigin + performance.now()) });
    await poke(event);
  }
  const done = await page.waitForFunction(() => globalThis.__wtpacsDone, null, { timeout: (FILL * PACE) + 90000 }).then(() => true, () => false);
  const result = done ? await page.evaluate(() => globalThis.__wtpacsResult) : null;
  await page.close();
  return { network: null, switches, result, began, ended: Date.now() };
}

const out = fs.createWriteStream(OUT, { flags: "a" });
for (let round = 0; round < ROUNDS; round++) {
  for (const arm of ARMS.map((_, k) => ARMS[(k + round) % ARMS.length])) {
    const row = { round, arm, ...(await oneRound(arm, round)) };
    out.write(JSON.stringify(row) + "\n");
    console.log(`round ${round} ${arm}: ${row.result ? `${row.result.frames.length}/${FILL} frames, ${row.result.resumedAt.length} re-dials, ${row.result.retriedAt?.length ?? 0} retried GETs` : "not done"}`);
    await new Promise((r) => setTimeout(r, 1500));
  }
}
out.end();
await browser.close();
sock.close();
