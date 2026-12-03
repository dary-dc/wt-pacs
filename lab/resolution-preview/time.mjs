/**
 * The deliveries timed, interleaved: for each cell (volume, screen, link), rounds of the arms in a Williams order, each
 * load a fresh browser context behind lab/scripts/link_impair.py (both planes: the page's TCP and every series' UDP). A
 * row per load: first picture, viewable (frames 0 .. w-1 held in any form, w the exact series' memory window) and exact
 * (that set whole and checked: the fill of `exact` and `level`), all from navigation, the bytes that arrived and the
 * relay's CPU. docs/client/evidence/preview-vs-preview.md §3, §10
 *
 *   NODE_PATH=$(npm root -g) node lab/resolution-preview/time.mjs DIR OUT.jsonl [--cells all|calibrate|SET:SCREEN:LINK,...] [--rounds 8]
 *     DIR holds ID.sbnd and ID.metadata.json for ID, ID-level and ID-q8-g8[-cut] of each set
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { createServer } from "node:net";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { order } from "../order.mjs";
import { memoryWindow } from "../../client/view/controller.js";
import { ge } from "./links.mjs";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const argv = process.argv.slice(2);
const [DIR, OUT] = argv;
const arg = (k, d) => (argv.includes(k) ? argv[argv.indexOf(k) + 1] : d);
/** lab/delivery/plan.mjs's forms on claude/delivery (one-way delay, rate, queue), LTE without its blackouts. */
const LINKS = {
  CLEAN: ["--delay-ms", "1", "--rate-kbit", "90000", "--queue-pkts", "300"],
  LTE: ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"],
  LOSS: ["--delay-ms", "20", "--rate-kbit", "20000", "--queue-pkts", "200", ...ge(1)],
};
const SCREENS = { phone: { width: 1080, height: 2100 }, desktop: { width: 1920, height: 1080 } };
/** §3: six (set, screen) pairs on CLEAN and LTE, the three R cells and usb_cine on LOSS. */
const PAIRS = ["dbts_a1:phone", "dbts_b1:phone", "dbts_c1:phone", "usb_cine:phone", "dbts_b1:desktop", "dbts_c1:desktop"];
const ALL = [...["CLEAN", "LTE"].flatMap((l) => PAIRS.map((p) => `${p}:${l}`)), ...["dbts_b1:phone", "dbts_b1:desktop", "dbts_c1:desktop", "usb_cine:phone"].map((p) => `${p}:LOSS`)];
const cellsArg = arg("--cells", "all");
const CELLS = (cellsArg === "all" || cellsArg === "calibrate" ? ALL : cellsArg.split(",")).map((c) => { const [set, screen, link] = c.split(":"); return { set, screen, link }; });
const CALIBRATE = cellsArg === "calibrate";
const ROUNDS = Number(arg("--rounds", 8));
const ARMS = ["V", "V'", "E", "R"];
const DELIVERY = { V: "view", "V'": "view", E: "exact", R: "level" };
const CAP_MS = 90_000;
const POLL_MS = 50;
const SEED = 1;
const T = mkdtempSync(path.join(tmpdir(), "level-time-"));
const children = new Set();
const kill = () => { for (const c of children) c.kill("SIGKILL"); };
process.on("exit", () => { kill(); rmSync(T, { recursive: true, force: true }); });

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out.slice(-400)}`)));
});
const run = (cmd, args) => { const c = spawn(cmd, args, { stdio: ["ignore", "pipe", "inherit"] }); children.add(c); return c; };
async function freePort(udp) {
  if (udp) {
    const s = createSocket("udp4");
    await new Promise((r) => s.bind(0, "127.0.0.1", r));
    const { port } = s.address();
    await new Promise((r) => s.close(r));
    return port;
  }
  const s = createServer();
  await new Promise((r) => s.listen(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];

/** One volume behind one link: the three series' servers, the relay in front of them and of the static host. */
async function world(set, link) {
  const view = readdirSync(DIR).find((f) => f.startsWith(`${set}-q8-g8`) && f.endsWith(".sbnd")).slice(0, -5);
  const ids = [view, set, `${set}-level`];
  const ports = await Promise.all(ids.map(() => freePort(true)));
  const relayed = await Promise.all(ids.map(() => freePort(true)));
  const [http, page] = [await freePort(false), await freePort(false)];
  for (const [k, id] of ids.entries()) {
    const s = run(path.join(ROOT, "target/release/series-server"), ["--port", String(ports[k]), "--bind", "127.0.0.1", "--series", `${DIR}/${id}.sbnd`, "--cert-pem", cert, "--key-pem", key]);
    await started(s, /transport=/);
    writeFileSync(`${T}/${id}-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${relayed[k]}/`, cert_sha256: hash, client: "ts" }));
  }
  const relay = run("python3", [path.join(ROOT, "lab/scripts/link_impair.py"), ...ids.flatMap((_, k) => ["--udp", `${relayed[k]}:${ports[k]}`]), "--tcp", `${page}:${http}`, ...LINKS[link], "--seed", String(SEED)]);
  await started(relay, /READY/);
  const host = run("python3", [path.join(ROOT, "server/dev-server.py"), "--port", String(http), "--metadata", `${DIR}/${ids[0]}.metadata.json`, "--transport", `${T}/${ids[0]}-transport.json`,
    "--exact-metadata", `${DIR}/${set}.metadata.json`, "--exact-transport", `${T}/${set}-transport.json`, "--level-metadata", `${DIR}/${set}-level.metadata.json`, "--level-transport", `${T}/${set}-level-transport.json`]);
  await started(host, /port=/);
  return { url: `http://127.0.0.1:${page}/`, relayPid: relay.pid, stop: () => { for (const c of [relay, host]) c.kill("SIGKILL"); kill(); children.clear(); } };
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });

/** The pinned set's size: client/view/controller.js memoryWindow of the exact series (256 MiB over a frame's decoded bytes, capped at the series). */
function pinned(set) {
  const m = JSON.parse(readFileSync(`${DIR}/${set}.metadata.json`));
  return Math.min(m.frameCount, memoryWindow(m));
}

/** The relay's CPU share, sampled each second from /proc: true once it is over 95 % for 3 s running. */
function cpuWatch(pid) {
  const ticks = () => { const f = readFileSync(`/proc/${pid}/stat`, "utf8").split(") ")[1].split(" "); return Number(f[11]) + Number(f[12]); };
  const hz = 100;
  let last = ticks(), run = 0, saturated = false, peak = 0;
  const t = setInterval(() => {
    try { const now = ticks(); const share = (now - last) / hz; last = now; peak = Math.max(peak, share); run = share > 0.95 ? run + 1 : 0; saturated ||= run >= 3; } catch {}
  }, 1000);
  return () => (clearInterval(t), { saturated, relayCpuPeak: Math.round(peak * 100) / 100 });
}

/**
 * The view worker's own metrics, asked every POLL_MS by the lab with ids the page never uses, their replies kept from
 * the page's handler: frames held ahead of frame 0 (any form) and the bytes that arrived on the series' session.
 */
const OBSERVER = () => {
  const W = globalThis.Worker;
  const LAB = 1e9;
  globalThis.__lab = { seen: {}, polls: 0 };
  globalThis.Worker = class extends W {
    constructor(url, opts) {
      super(url, opts);
      if (String(url).includes("view-worker")) globalThis.__lab.worker = this;
    }
    set onmessage(h) {
      super.onmessage = h && ((e) => (e.data?.kind === "reply" && e.data.id >= LAB ? globalThis.__lab.reply(e.data.value) : h.call(this, e)));
    }
    get onmessage() { return super.onmessage; }
  };
  const lab = globalThis.__lab;
  lab.reply = (m) => {
    const t = performance.now();
    lab.polls += 1;
    const bytes = m.arrivals?.bytes ?? 0;
    if (bytes && lab.firstByte === undefined) lab.firstByte = t;
    if (bytes !== lab.bytes) lab.lastByte = t;
    lab.bytes = bytes;
    if (lab.w !== undefined && lab.seen.first !== undefined && m.decodedAhead >= lab.w - 1) lab.seen.viewable ??= t;
    lab.ahead = m.decodedAhead;
  };
  let k = 0;
  setInterval(() => lab.worker?.postMessage({ kind: "metrics", id: LAB + k++ }), 50);
  new MutationObserver(() => {
    const t = document.getElementById("status")?.textContent ?? "";
    if (/first picture/.test(t) || document.getElementById("quality")?.hidden === false || /resolution preview/.test(document.getElementById("mark")?.textContent)) lab.seen.first ??= performance.now();
    if (/fill \d+ ms/.test(t)) lab.seen.fill ??= performance.now();
  }).observe(document, { childList: true, characterData: true, subtree: true });
};

/** One load: first, viewable and (exact, level) exact from navigation; a view load ends at viewable. */
async function load(url, delivery, screen, w) {
  const context = await browser.newContext({ viewport: SCREENS[screen], deviceScaleFactor: 1 });
  const tab = await context.newPage();
  const errors = [];
  tab.on("pageerror", (e) => errors.push(e.message));
  await tab.addInitScript(OBSERVER);
  await tab.addInitScript((w) => { globalThis.__lab.w = w; }, w);
  await tab.goto(`${url}?delivery=${delivery}`);
  let capped = false;
  try {
    await tab.waitForFunction((v) => /error/.test(document.getElementById("status").textContent) ||
      (v ? __lab.seen.viewable !== undefined : __lab.seen.fill !== undefined && __lab.seen.viewable !== undefined), delivery === "view", { timeout: CAP_MS, polling: 50 });
  } catch {
    capped = true;
  }
  const status = await tab.textContent("#status");
  const lab = await tab.evaluate(() => ({ ...__lab.seen, firstByte: __lab.firstByte, lastByte: __lab.lastByte, bytes: __lab.bytes, polls: __lab.polls, ahead: __lab.ahead }));
  await context.close();
  if (/error/.test(status)) errors.push(status);
  const num = (re) => Number(re.exec(status)?.[1] ?? NaN);
  const r = (v) => (v === undefined ? null : Math.round(v));
  return { delivered: /delivery (\w+)/.exec(status)?.[1], fellBack: /resolution preview not used/.test(status), w,
    first: r(lab.first), viewable: r(lab.viewable), exact: delivery === "view" ? null : r(lab.fill), firstByte: r(lab.firstByte), lastByte: r(lab.lastByte),
    bytes: lab.bytes ?? null, ahead: lab.ahead ?? null, polls: lab.polls, pageFirstMs: num(/first picture (\d+) ms/), pageFillMs: num(/fill (\d+) ms/),
    received: num(/received (\d+)/), exactFrames: num(/exact (\d+)/), routes: /routes: ([^·]+)/.exec(status)?.[1]?.trim(), capped, errors, ...((errors.length || capped) && { status }) };
}

const version = browser.version();
const commit = execFileSync("git", ["-C", ROOT, "rev-parse", "HEAD"]).toString().trim();
// The relay's guard, once a run: it takes minutes, so not before each cell (§10).
let guard = "skipped";
if (!argv.includes("--no-guard")) try { execFileSync(path.join(ROOT, "lab/scripts/link_impair_check.sh"), { stdio: "ignore" }); guard = "ok"; } catch (e) { guard = `failed: ${e.message}`; }
appendFileSync(OUT, JSON.stringify({ kind: "run", guard, at: new Date().toISOString(), commit, chromium: version, links: LINKS, screens: SCREENS, seed: SEED, pollMs: POLL_MS, capMs: CAP_MS }) + "\n");
const rounds = CALIBRATE ? 1 : ROUNDS;
for (let r = 0; r < rounds; r++) {
  const cells = CELLS.map((_, k) => CELLS[(k + r) % CELLS.length]);
  for (const { set, screen, link } of cells) {
    const w = pinned(set);
    const world_ = await world(set, link);
    const arms = CALIBRATE ? ["E", "V"] : order(ARMS, r);
    let prev = null;
    for (const arm of arms) {
      const cpu = cpuWatch(world_.relayPid);
      const row = { at: new Date().toISOString(), calibration: CALIBRATE, set, screen, link, round: r, arm, prev, ...(await load(world_.url, DELIVERY[arm], screen, w)), ...cpu() };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      console.log(`${link} ${set} ${screen} r${r} ${arm}: first ${row.first} viewable ${row.viewable} exact ${row.exact} bytes ${row.bytes}${row.capped ? " CAPPED" : ""}${row.saturated ? " SATURATED" : ""}${row.errors.length ? ` ${row.errors}` : ""}`);
      prev = arm;
    }
    world_.stop();
  }
}
await browser.close();
