// The page's checks in desktop Chromium, served by serve.py with its echo, the app's two message carriers stood in
// for by page-side echoes. Exits 0 when both pages are isolated, the stream arrives in chunks before its end, every
// size comes back exact, a run whose echoes change one byte reads exact: false for every size, and a short links run
// answers every link's every ask, its stand-in stamps mapped onto the page's clock, and one whose WebSocket cannot open
// says so and times the other links. Times here are the stand-ins', not a measurement.
// Usage: node smoke.mjs [OUT.json]
import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");

const PORT = 8461, ECHO = 8462, NO_ECHO = 8463;
const STREAM_BYTES = 16 * (64 << 10);
const LINKS = { rounds: 2, frames: 3, fill: 8, pace: 20 };
const STAMPED = ["replyProxy", "replyProxyBusy", "messagePort", "sharedBuffer"];

/** Answers a text ask as the app does (Ask.kt): frames as ArrayBuffers; the shared buffer once, then "frame" a frame. */
function standInSource(text, post) {
  const [link, ...numbers] = text.split(" ");
  const [frames, frameBytes, messageBytes] = numbers.map(Number);
  const mark = () => globalThis.probeApp?.mark(link);
  if (link === "sharedBuffer") {
    globalThis.sharedSent ??= (post(new SharedArrayBuffer(frameBytes)), true);
    for (let i = 0; i < frames; i++) setTimeout(() => { mark(); post("frame"); });
    return;
  }
  for (let i = 0; i < frames; i++) {
    for (let at = 0; at < frameBytes; at += messageBytes) {
      setTimeout(() => { if (at === 0) mark(); post(new ArrayBuffer(Math.min(messageBytes, frameBytes - at))); });
    }
  }
}

/** The app's bridge (MainActivity.Bridge) on a clock an hour ahead of the page's; `mark` stamps a frame as Stamps does.
 * Each stamped link starts with a minute-old stamp, as a failed visit leaves one. */
function standInApp(echoUrl, stamped) {
  const nowUs = () => (performance.now() + 3_600_000) * 1000;
  const stamps = Object.fromEntries(stamped.map((link) => [link, [nowUs() - 60e6]]));
  globalThis.probeApp = {
    facts: () => JSON.stringify({ echoUrl, cleartextToLoopbackPermitted: true, messagePortSupported: true, features: { WEB_MESSAGE_SHARED_ARRAY_BUFFER: true } }),
    nowUs, cpuMs: () => 0, save: () => "stand-in",
    stamps: (link) => { const taken = stamps[link] ?? []; stamps[link] = []; return JSON.stringify(taken); },
    mark: (link) => (stamps[link] ??= []).push(nowUs()),
  };
}

function standInEchoes({ corrupt, source, app, echoUrl, stamped }) {
  if (app) new Function(`return ${app}`)()(echoUrl, stamped);
  const answer = new Function(`return ${source}`)();
  const echo = (buffer) => {
    const copy = buffer.slice(0);
    if (corrupt) new Uint8Array(copy)[copy.byteLength >> 1] ^= 1;
    return copy;
  };
  const channel = new MessageChannel();
  channel.port2.onmessage = (e) => {
    if (e.data instanceof ArrayBuffer) channel.port2.postMessage(echo(e.data));
    if (typeof e.data === "string") answer(e.data, (data) => channel.port2.postMessage(data));
  };
  addEventListener("DOMContentLoaded", () => postMessage("echo-port", "*", [channel.port1]));
  globalThis.probeEcho = { postMessage(buffer) {
    if (buffer instanceof ArrayBuffer) setTimeout(() => this.onmessage?.({ data: echo(buffer) }));
    if (typeof buffer === "string") answer(buffer, (data) => this.onmessage?.({ data }));
  } };
}

const server = spawn("python3", [new URL("serve.py", import.meta.url).pathname, "--port", PORT, "--echo-port", ECHO], { stdio: ["ignore", "pipe", "inherit"] });
await new Promise((resolve) => server.stdout.once("data", resolve));
const browser = await chromium.launch();
const loads = [
  { path: "coop/index.html", ws: true, corrupt: false },
  { path: "dip/index.html", ws: true, corrupt: false },
  { path: "dip/index.html", ws: false, corrupt: true },
  { path: `dip/links.html?rounds=${LINKS.rounds}&frames=${LINKS.frames}&pace=${LINKS.pace}&fill=${LINKS.fill}`, ws: false, corrupt: false, app: ECHO },
  { path: `dip/links.html?rounds=1&frames=1&pace=${LINKS.pace}&fill=1`, ws: false, corrupt: false, app: NO_ECHO },
];
const rows = [];
try {
  for (const load of loads) {
    const page = await browser.newPage();
    const app = load.app ? standInApp.toString() : null;
    await page.addInitScript(standInEchoes, { corrupt: load.corrupt, source: standInSource.toString(), app, echoUrl: `ws://127.0.0.1:${load.app}/`, stamped: STAMPED });
    const ws = load.ws ? `ws=ws://127.0.0.1:${ECHO}/` : "";
    await page.goto(`http://127.0.0.1:${PORT}/${load.path}${ws && (load.path.includes("?") ? "&" : "?") + ws}`);
    const row = await page.waitForFunction(() => globalThis.probeRow, null, { timeout: 180_000 }).then((h) => h.jsonValue());
    rows.push({ ...row, warning: await page.locator("#warning:visible").textContent({ timeout: 1000 }).catch(() => null) });
    await page.close();
  }
} finally {
  await browser.close();
  server.kill();
}
if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify(rows, null, 1));
/** Every link visited every round, each round starting one link later, each paced frame and the fill answered, the held body
 * whole and ended after its pause, and every stand-in-stamped visit holding a stamp per frame asked, each paced frame mapped from
 * the app's clock to a time within -1 ms and half the pace. */
function linksOk(row) {
  const visits = row.visits.filter((v) => !v.error && v.askToLastMs.length === LINKS.frames && v.fillMs > 0);
  const held = row.held.every((h) => h.bytes === 100 << 10 && h.endMs >= 2000);
  console.log("links", row.links.join(" "), `held ${row.held.map((h) => `${h.bytes} B, end ${h.endMs?.toFixed(0)} ms`).join("; ")}`);
  for (const [link, s] of Object.entries(row.summary)) console.log(`  ${link} ask-to-last ${s.askToLastMedianMs?.toFixed(2)} ms, fill ${s.fillMedianMs?.toFixed(1)} ms`);
  for (const v of row.visits.filter((v) => v.error)) console.log(`  ${v.link} round ${v.round}: ${v.error}`);
  const n = row.links.length;
  const rotated = row.visits.every((v, k) => v.link === row.links[(Math.floor(k / n) + k) % n]);
  const stamped = visits.filter((v) => STAMPED.includes(v.link));
  const mapped = stamped.length === STAMPED.length * LINKS.rounds && stamped.every((v) =>
    v.stamps === LINKS.frames + LINKS.fill && v.frameMs.every((ms) => typeof ms === "number" && ms > -1 && ms < LINKS.pace / 2));
  console.log("  stand-in frame times", stamped.map((v) => `${v.link} ${Math.min(...v.frameMs).toFixed(1)}-${Math.max(...v.frameMs).toFixed(1)} ms`).join(", "));
  return row.crossOriginIsolated && n === 6 && visits.length === 6 * LINKS.rounds && rotated && held && mapped;
}

/** The WebSocket that cannot open is named on the page and in the row, and left out of every round; the other links run. */
function noEchoOk(row) {
  console.log("no echo:", row.warning, "links", row.links.join(" "));
  return typeof row.webSocketOpened === "string" && /did not open/.test(row.warning ?? "")
    && !row.links.includes("webSocket") && row.links.length === 5 && row.visits.every((v) => !v.error);
}

const noEchoRow = rows.pop();
const linksRow = rows.pop();
const carriers = (row) => (row.webSocket === "no echo URL" ? [] : ["webSocket"]).concat("messagePort", "replyProxy");
let ok = true;
rows.forEach((row, i) => {
  const s = row.stream;
  const streamed = s.bytes === STREAM_BYTES && s.chunks.length > 1 && s.chunks[0].atMs < s.endMs / 2;
  ok &&= row.capabilities.crossOriginIsolated && streamed;
  console.log(new URL(row.location).pathname, loads[i].corrupt ? "(one byte changed)" : "", JSON.stringify(row.capabilities));
  console.log(`  stream ${s.bytes} B in ${s.chunks?.length} reads, first at ${s.chunks?.[0]?.atMs.toFixed(0)} ms, end at ${s.endMs?.toFixed(0)} ms`);
  for (const name of carriers(row)) {
    const sizes = Array.isArray(row[name]) ? row[name] : [];
    ok &&= sizes.length === 4 && sizes.every((r) => r.exact === !loads[i].corrupt);
    for (const r of sizes) console.log(`  ${name} ${r.size} B exact=${r.exact} rtt=${r.roundTripMedianMs?.toFixed(2)} ms burst=${r.burst?.mbPerS.toFixed(0)} MB/s`);
    if (!sizes.length) console.log(`  ${name}`, JSON.stringify(row[name]));
  }
});
ok &&= linksOk(linksRow) && linksRow.webSocketOpened === true && linksRow.warning === null;
ok &&= noEchoOk(noEchoRow);
process.exit(ok ? 0 : 1);
