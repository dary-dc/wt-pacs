// Three commits' viewers, each its own page and server behind one userspace link, six visits each, interleaved and
// seeded. docs/queue/RELEASE-NEXT-WHOLE/protocol.md on claude/work-ledger is the protocol; lab/release-whole/README.md runs it.
//
//   NODE_PATH=$(npm root -g) node lab/release-whole/run.mjs --arms v0=/tmp/rnw/v0:/tmp/rnw/target-v0,... --series DIR
//     --link cellular|wifi|edge --rounds 5 [--first-round 0] [--cells open,jump,...] [--queue-pkts N] --seed S --out rows.jsonl
import { execFileSync, spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { createSocket } from "node:dgram";
import { appendFileSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = new URL("../..", import.meta.url).pathname;
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
/** An arm is `name=TREE:TARGET[:SERVER_FLAGS]`, its server flags joined by `+`. */
const ARMS = arg("--arms").split(",").map((s) => {
  const [name, rest] = s.split("=");
  const [tree, target, flags] = rest.split(":");
  return { name, tree, target, flags: flags ? flags.split("+") : [] };
});
const SERIES = arg("--series");
const LINK = arg("--link", "cellular");
const ROUNDS = Number(arg("--rounds", 5));
const FIRST = Number(arg("--first-round", 0));
const CELLS = arg("--cells", "open,jump,scroll,pause,restart,refused").split(",");
const SEED = arg("--seed", "release-next-whole-2026-12-27");
const OUT = arg("--out", "rows.jsonl");
/** The relay's queue in packets when given, else the link's `queueMs`: link_impair.py takes one of the two. */
const QUEUE_PKTS = arg("--queue-pkts") ? Number(arg("--queue-pkts")) : null;
const SIZES = JSON.parse(readFileSync(path.join(SERIES, "sizes.json")));
const N = SIZES.length;

/** Rates in kbit/s, one-way delay in ms: the protocol's links. */
const LINKS = {
  cellular: { down: 103000, up: 19000, oneWay: 23, queueMs: 100 },
  wifi: { down: 218000, up: 218000, oneWay: 5, queueMs: 100 },
  edge: { down: 2000000, up: 2000000, oneWay: 0, queueMs: 100 },
};
const link = LINKS[LINK];

const T = mkdtempSync(path.join(tmpdir(), "release-whole-"));
const children = new Set();
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  const take = (d) => { out += d; const m = re.exec(out); if (m) resolve(m); };
  child.stdout.on("data", take);
  child.stderr?.on("data", take);
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out.slice(-400)}`)));
});
async function freeUdpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}
const spawnKept = (cmd, args, opts) => { const c = spawn(cmd, args, { stdio: ["ignore", "pipe", "pipe"], ...opts }); children.add(c); c.once("exit", () => children.delete(c)); return c; };
const stop = async (c) => { if (c.exitCode !== null || c.signalCode) return; const gone = new Promise((r) => c.once("exit", r)); c.kill("SIGKILL"); await gone; };

/** One key for every visit: a restart is the same server on the same key. */
const key = `${T}/key.pem`, cert = `${T}/cert.pem`;
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const HASH = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
const b = readFileSync(path.join(SERIES, "series.sbnd"));
const metaFile = `${T}/metadata.json`;
writeFileSync(metaFile, b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)));

function server(arm, port, extra = []) {
  return spawnKept(path.join(arm.target, "release/series-server"), ["--port", String(port), "--bind", "127.0.0.1", "--series", path.join(SERIES, "series.sbnd"),
    "--cert-pem", cert, "--key-pem", key, ...arm.flags, ...extra]);
}

/** The relay's exit tally: the server-to-client link's bytes and its flows, one a dial. */
function tallyOf(log) {
  const flows = [...log.matchAll(/flow (\S+) (.+?) packets (\d+) bytes (\d+)/g)];
  const toClient = flows.filter((m) => m[1] === "client");
  const late = /self-timing packets (\d+) late p50 ([\d.]+) p99 ([\d.]+)/.exec(log);
  return { flowLines: flows.map((m) => m.slice(1, 5).join(" ")), dials: toClient.length, toClientBytes: toClient.reduce((s, m) => s + Number(m[4]), 0),
    lateP99: late ? Number(late[3]) : null, void: !late || /VOID/.test(log), s2c: /server->client sent (\d+) lost (\d+) overflowed (\d+)/.exec(log)?.slice(1).map(Number),
    s2cBytes: /udp bytes .* server->client delivered (\d+) lost (\d+) overflowed (\d+) codel (\d+)/.exec(log)?.slice(1).map(Number) };
}

/** Each change of the page's number, quality label and status line, timed on the page's own clock. */
function watch() {
  const log = (globalThis.__watch = []);
  const read = () => {
    const number = document.getElementById("number")?.textContent ?? "";
    const quality = document.getElementById("quality");
    const status = document.getElementById("status")?.textContent ?? "";
    const last = log.at(-1);
    const row = { t: performance.timeOrigin + performance.now(), number, quality: quality && !quality.hidden ? quality.className : "", status };
    if (!last || last.number !== row.number || last.quality !== row.quality || last.status !== row.status) log.push(row);
  };
  addEventListener("DOMContentLoaded", () => new MutationObserver(read).observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true }));
}

/** When frame `i` (0-based) was first on screen at or after `from`, by the watch: its number settled, not waiting. */
const shownAt = (log, i, from = 0) => log.find((r) => r.t >= from && r.number === `${i + 1} / ${N}` && r.quality !== "waiting")?.t ?? null;
const statusNumbers = (s) => ({
  received: Number(/received (\d+)/.exec(s)?.[1] ?? NaN), exact: Number(/exact (\d+)/.exec(s)?.[1] ?? NaN),
  inexact: Number(/not exact (\d+)/.exec(s)?.[1] ?? NaN), firstPicture: Number(/first picture (\d+) ms/.exec(s)?.[1] ?? NaN),
  fill: Number(/fill (\d+) ms/.exec(s)?.[1] ?? NaN), errors: [...s.matchAll(/error: ([^·]+)/g)].map((m) => m[1].trim()),
});

async function host(arm, wtPort) {
  const transport = `${T}/${arm.name}-${wtPort}-transport.json`;
  writeFileSync(transport, JSON.stringify({ wt_url: `https://127.0.0.1:${wtPort}/`, cert_sha256: HASH, client: "ts" }));
  const http = spawnKept("python3", [path.join(arm.tree, "server/dev-server.py"), "--port", "0", "--metadata", metaFile, "--transport", transport]);
  const [, p] = await started(http, /port=(\d+)/);
  return { http, url: `http://127.0.0.1:${p}/` };
}

async function relay(serverPort) {
  const listen = await freeUdpPort(), control = await freeUdpPort();
  const queue = QUEUE_PKTS ? ["--queue-pkts", String(QUEUE_PKTS)] : ["--queue-ms", String(link.queueMs)];
  const r = spawnKept("python3", [path.join(ROOT, "lab/scripts/link_impair.py"), "--udp", `${listen}:${serverPort}`, "--delay-ms", String(link.oneWay),
    "--rate-kbit", String(link.down), "--rate-up-kbit", String(link.up), ...queue, "--self-timing", "--control-port", String(control)]);
  let log = "";
  r.stdout.on("data", (d) => (log += d));
  r.stderr.on("data", (d) => (log += d));
  await started(r, /READY/);
  return { listen, log: () => log, end: async () => { const gone = new Promise((res) => r.once("exit", res)); r.kill("SIGTERM"); await Promise.race([gone, sleep(3000)]); await stop(r); return log; } };
}

const waitFor = async (tab, fn, arg, ms) => tab.waitForFunction(fn, arg, { timeout: ms, polling: 20 }).then(() => true, () => false);
const shownFn = ([i, n]) => (globalThis.__watch ?? []).some((r) => r.number === `${i + 1} / ${n}` && r.quality !== "waiting");
const filledFn = () => /fill \d+ ms/.test(document.getElementById("status")?.textContent ?? "");
const pageNow = (tab) => tab.evaluate(() => performance.timeOrigin + performance.now());

/** One visit: arm × cell, its own server, relay, host and browser. */
/** The kernel's UDP receive-buffer drops in this network namespace: a datagram dropped there reaches no relay count. */
const rcvbufErrors = () => { const [names, values] = readFileSync("/proc/net/snmp", "utf8").split("\n").filter((l) => l.startsWith("Udp:")).map((l) => l.split(/\s+/));
  return Number(values[names.indexOf("RcvbufErrors")]); };

async function visit(arm, cell, round) {
  const kernelDropsBefore = rcvbufErrors();
  const port = await freeUdpPort();
  const extra = cell === "refused" ? ["--max-sessions", "1"] : [];
  let srv = server(arm, port, extra);
  const banner = (await started(srv, /transport=[^\n]*/))[0];
  const ln = await relay(port);
  const page = await host(arm, ln.listen);
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });
  await context.addInitScript(watch);
  const row = { link: LINK, queue: QUEUE_PKTS ? `${QUEUE_PKTS} pkts` : `${link.queueMs} ms`, round, arm: arm.name, cell, seed: SEED, at: new Date().toISOString(), banner };
  const q = cell === "pause" ? "?preset=on-demand" : "";
  try {
    const tab = await context.newPage();
    tab.on("pageerror", (e) => (row.pageErrors ??= []).push(e.message));
    let second;
    if (cell === "refused") {
      await tab.goto(page.url + q);
      row.firstFilled = await waitFor(tab, filledFn, null, 60000);
      // A second reader: its own context, so no frame reaches it from the first tab's cache.
      const other = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });
      await other.addInitScript(watch);
      second = await other.newPage();
      second.on("pageerror", (e) => (row.pageErrors ??= []).push(e.message));
      row.t0 = Date.now();
      await second.goto(page.url + q);
      await sleep(10000);
      row.refusedStatus = await second.evaluate(() => document.getElementById("status")?.textContent ?? "");
      row.firstEnd = statusNumbers(await tab.evaluate(() => document.getElementById("status")?.textContent ?? ""));
      const closedAt = await pageNow(second);
      await tab.close();
      const ok = await waitFor(second, shownFn, [0, N], 30000);
      const log = await second.evaluate(() => globalThis.__watch);
      const shown = shownAt(log, 0);
      row.shownBeforeClose = shown !== null && shown < closedAt;
      row.afterCloseMs = ok && !row.shownBeforeClose ? shown - closedAt : null;
      await waitFor(second, filledFn, null, 60000);
      row.end = statusNumbers((await second.evaluate(() => globalThis.__watch)).at(-1)?.status ?? "");
      row.statuses = [...new Set(log.map((r) => r.status.replace(/ · (client|delivery|routes|codec|renderer)[^·]*/g, "")))].slice(0, 12);
    } else {
      const t0 = Date.now();
      await tab.goto(page.url + q);
      const first = await waitFor(tab, shownFn, [0, N], 60000);
      row.firstShown = first;
      if (cell === "jump") {
        await sleep(500);
        const at = await pageNow(tab);
        await tab.keyboard.press("End");
        const ok = await waitFor(tab, shownFn, [N - 1, N], 60000);
        row.jumpMs = ok ? shownAt(await tab.evaluate(() => globalThis.__watch), N - 1, at) - at : null;
        await waitFor(tab, filledFn, null, 60000);
      } else if (cell === "scroll") {
        const steps = [];
        for (let i = 1; i < N; i++) {
          steps.push({ i, at: await pageNow(tab) });
          await tab.keyboard.press("ArrowDown");
          await sleep(100);
        }
        const ok = await waitFor(tab, shownFn, [N - 1, N], 60000);
        const log = await tab.evaluate(() => globalThis.__watch);
        const waits = steps.map((s, k) => { const t = shownAt(log, s.i, s.at); const next = steps[k + 1]?.at ?? Infinity; return t !== null && t < next ? t - s.at : null; });
        row.onTime = waits.filter((w) => w !== null).length;
        row.steps = steps.length;
        row.stopMs = ok ? shownAt(log, N - 1, steps.at(-1).at) - steps.at(-1).at : null;
        await waitFor(tab, filledFn, null, 60000);
      } else if (cell === "pause") {
        await sleep(15000);
        const at = await pageNow(tab);
        await tab.keyboard.press("End");
        const ok = await waitFor(tab, shownFn, [N - 1, N], 60000);
        row.askMs = ok ? shownAt(await tab.evaluate(() => globalThis.__watch), N - 1, at) - at : null;
        await sleep(500);
      } else if (cell === "restart") {
        await sleep(1000);
        await stop(srv);
        await sleep(1000);
        srv = server(arm, port, extra);
        await started(srv, /transport=/);
        const at = await pageNow(tab);
        row.restartFilled = await waitFor(tab, filledFn, null, 60000);
        const log = await tab.evaluate(() => globalThis.__watch);
        const filled = log.find((r) => /fill \d+ ms/.test(r.status));
        row.filledBeforeRestart = Boolean(filled && filled.t < at);
        row.afterRestartMs = row.restartFilled && !row.filledBeforeRestart ? filled.t - at : null;
      } else {
        await waitFor(tab, filledFn, null, 60000);
      }
      const log = await tab.evaluate(() => globalThis.__watch);
      row.firstMs = first ? shownAt(log, 0) - (await tab.evaluate(() => performance.timeOrigin)) : null;
      row.end = statusNumbers(log.at(-1)?.status ?? "");
      row.wallMs = Date.now() - t0;
    }
  } catch (e) {
    row.error = String(e?.message ?? e).slice(0, 300);
  } finally {
    await browser.close().catch(() => {});
    const tail = await ln.end();
    Object.assign(row, tallyOf(tail), { kernelDrops: rcvbufErrors() - kernelDropsBefore });
    await stop(srv);
    await stop(page.http);
  }
  const received = (row.end?.received || 0) + (row.firstEnd?.received || 0);
  const needed = cell === "pause" ? SIZES[0] + SIZES[N - 1] : received * (SIZES.reduce((a, s) => a + s, 0) / N);
  row.deliveredPerNeeded = needed ? row.toClientBytes / needed : null;
  // Accepted by the relay's queue, or dropped before it: every byte the server sent. The bytes line's delivered lacks what is still queued at exit.
  row.sentPerNeeded = needed && row.s2cBytes ? (row.toClientBytes + row.s2cBytes.slice(1).reduce((a, n) => a + n, 0)) / needed : null;
  return row;
}

/** A seeded order of the round's (arm, cell) visits: Fisher–Yates on SHA-256 of the seed, link and round. */
function orderOf(round) {
  const visits = ARMS.flatMap((arm) => CELLS.map((cell) => ({ arm, cell })));
  let h = createHash("sha256").update(`${SEED}/${LINK}/${round}`).digest();
  let k = 0;
  const next = () => { if (k + 4 > h.length) { h = createHash("sha256").update(h).digest(); k = 0; } const v = h.readUInt32LE(k); k += 4; return v; };
  for (let i = visits.length - 1; i > 0; i--) { const j = next() % (i + 1); [visits[i], visits[j]] = [visits[j], visits[i]]; }
  return visits;
}

/** A run cut short is resumed: a visit already in OUT is not made again. */
const done = new Set((() => { try { return readFileSync(OUT, "utf8").split("\n").filter(Boolean).map(JSON.parse); } catch { return []; } })()
  .map((r) => `${r.link}/${r.round}/${r.arm}/${r.cell}`));
for (let r = FIRST; r < FIRST + ROUNDS; r++) {
  for (const { arm, cell } of orderOf(r)) {
    if (done.has(`${LINK}/${r}/${arm.name}/${cell}`)) continue;
    const row = await visit(arm, cell, r);
    appendFileSync(OUT, JSON.stringify(row) + "\n");
    const show = ["firstMs", "jumpMs", "stopMs", "onTime", "askMs", "afterRestartMs", "afterCloseMs", "shownBeforeClose", "deliveredPerNeeded", "sentPerNeeded", "lateP99", "void", "error"]
      .filter((k) => row[k] !== undefined).map((k) => `${k}=${typeof row[k] === "number" ? Math.round(row[k] * 100) / 100 : row[k]}`);
    console.log(`round ${r} ${LINK} ${arm.name} ${cell} fill=${row.end?.fill} exact=${row.end?.exact}/${row.end?.received} dials=${row.dials} ${show.join(" ")}`);
  }
}
