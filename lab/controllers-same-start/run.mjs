// Four controller arms of one build, each its own page and server behind one userspace link, interleaved and seeded.
// docs/queue/CONTROLLERS-SAME-START/protocol.md on claude/work-ledger is the protocol; README.md here runs it.
//
//   NODE_PATH=$(npm root -g) node lab/controllers-same-start/run.mjs --rig TREE --arms B=TREE:TARGET:--congestion+bbr,...
//     --series DIR --link ord|deep|w3d|w4d|wifi|l01|l05|l1 --rounds 6 [--first-round 0] [--cells open,...] --out rows.jsonl
import { execFileSync, spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { createSocket } from "node:dgram";
import { appendFileSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const { chromium } = createRequire(import.meta.url)("playwright");
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
/** The tree whose relay and traces run: lab/scripts/link_impair.py and lab/.traces/links. */
const RIG = path.resolve(arg("--rig", new URL("../..", import.meta.url).pathname));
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
const CELLS = arg("--cells", "open,jump,scroll,flick,pause").split(",");
const SEED = arg("--seed", "controllers-same-start-2026-12-27");
const OUT = arg("--out", "rows.jsonl");
const SIZES = JSON.parse(readFileSync(path.join(SERIES, "sizes.json")));
const N = SIZES.length;
/** The protocol's links: rates in kbit/s, one-way delay in ms, a queue in ms of the mean rate or in bytes. */
const ORD = { down: 30000, up: 10000, oneWay: 13, queue: ["--queue-ms", "100"] };
const LINKS = {
  ord: ORD,
  deep: { ...ORD, queue: ["--queue-ms", "725"] },
  w3d: { trace: "W3", up: 10000, oneWay: 13, queue: ["--queue-bytes", "689000"] },
  w4d: { trace: "W4", up: 10000, oneWay: 13, queue: ["--queue-bytes", "671000"] },
  wifi: { down: 35000, up: 35000, oneWay: 5, queue: ["--queue-ms", "100"], extra: ["--jitter-ms", "4", "--jitter-mode", "ordered"] },
  l01: { ...ORD, extra: ["--loss", "0.1"] },
  l05: { ...ORD, extra: ["--loss", "0.5"] },
  l1: { ...ORD, extra: ["--loss", "1"] },
};
const link = LINKS[LINK];
/** [recording, from s, length s]: lab/controller-tests/run.mjs's W3 and W4, cut and replayed in a loop. */
const WINDOWS = { W3: ["lte-driving-2012.trace", 15, 30], W4: ["5g-lte-driving-2020.trace", 340, 60] };
const traceFile = (w) => {
  const [file, from, len] = WINDOWS[w];
  const ms = readFileSync(path.join(RIG, "lab/.traces/links", file), "utf8").split("\n").filter(Boolean).map(Number)
    .filter((t) => t >= from * 1000 && t < (from + len) * 1000).map((t) => t - from * 1000);
  const out = path.join(T, `${w}.trace`);
  writeFileSync(out, ms.join("\n") + "\n");
  return out;
};
/** A frame's time on the link at its mean rate, in ms: the steady scroll steps 1.2 of it apart, the fast one 0.4. */
const meanKbit = link.trace ? (() => { const [file, from, len] = WINDOWS[link.trace];
  const n = readFileSync(path.join(RIG, "lab/.traces/links", file), "utf8").split("\n").filter(Boolean).map(Number)
    .filter((t) => t >= from * 1000 && t < (from + len) * 1000).length;
  return (n * 1500 * 8) / len / 1000; })() : link.down;
const FRAME_MS = (SIZES.reduce((a, s) => a + s, 0) / N) * 8 / meanKbit;
const STEADY_MS = Math.round(1.2 * FRAME_MS), FLICK_MS = Math.round(0.4 * FRAME_MS);
const WAIT_MS = 90000, PAUSE_MS = 12000;

const T = mkdtempSync(path.join(tmpdir(), "controllers-same-start-"));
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

/** One key for every visit. */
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
  const flows = [...log.matchAll(/flow (\S+) (.+?) packets (\d+) bytes (\d+)(?: sojourn p50 ([\d.]+) p99 ([\d.]+))?/g)];
  const toClient = flows.filter((m) => m[1] === "client");
  const late = /self-timing packets (\d+) late p50 ([\d.]+) p99 ([\d.]+)/.exec(log);
  const busiest = toClient.reduce((a, m) => (!a || Number(m[3]) > Number(a[3]) ? m : a), null);
  return { flowLines: flows.map((m) => m.slice(1, 7).join(" ")), dials: toClient.length, toClientBytes: toClient.reduce((s, m) => s + Number(m[4]), 0),
    queueP50Ms: busiest?.[5] ? Number(busiest[5]) : null, queueP99Ms: busiest?.[6] ? Number(busiest[6]) : null,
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

async function relay(serverPort, seed) {
  const listen = await freeUdpPort(), control = await freeUdpPort();
  const rate = link.trace ? ["--trace", traceFile(link.trace)] : ["--rate-kbit", String(link.down)];
  const r = spawnKept("python3", [path.join(RIG, "lab/scripts/link_impair.py"), "--udp", `${listen}:${serverPort}`, "--delay-ms", String(link.oneWay),
    ...rate, "--rate-up-kbit", String(link.up), ...link.queue, ...(link.extra ?? []), "--seed", String(seed), "--self-timing", "--control-port", String(control)]);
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
/** The process's user and system processor time, in ms: /proc's clock ticks at 100 a second. */
const cpuMs = (pid) => { try { const f = readFileSync(`/proc/${pid}/stat`, "utf8").split(") ")[1].split(" "); return (Number(f[11]) + Number(f[12])) * 10; } catch { return null; } };
const rcvbufErrors = () => { const [names, values] = readFileSync("/proc/net/snmp", "utf8").split("\n").filter((l) => l.startsWith("Udp:")).map((l) => l.split(/\s+/));
  return Number(values[names.indexOf("RcvbufErrors")]); };

async function visit(arm, cell, round) {
  const kernelDropsBefore = rcvbufErrors();
  const port = await freeUdpPort();
  const srv = server(arm, port);
  const banner = (await started(srv, /transport=[^\n]*/))[0];
  const ln = await relay(port, round + 1);
  const page = await host(arm, ln.listen);
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });
  await context.addInitScript(watch);
  const row = { link: LINK, queue: link.queue.join(" "), stepMs: cell === "scroll" ? STEADY_MS : cell === "flick" ? FLICK_MS : undefined, round, arm: arm.name, cell, seed: SEED, at: new Date().toISOString(), banner };
  const q = cell === "pause" ? "?preset=on-demand" : "";
  try {
    const tab = await context.newPage();
    tab.on("pageerror", (e) => (row.pageErrors ??= []).push(e.message));
    const t0 = Date.now();
    await tab.goto(page.url + q);
    const first = await waitFor(tab, shownFn, [0, N], WAIT_MS);
    row.firstShown = first;
    if (cell === "jump") {
      await sleep(500);
      const at = await pageNow(tab);
      await tab.keyboard.press("End");
      const ok = await waitFor(tab, shownFn, [N - 1, N], WAIT_MS);
      row.jumpMs = ok ? shownAt(await tab.evaluate(() => globalThis.__watch), N - 1, at) - at : null;
      await waitFor(tab, filledFn, null, WAIT_MS);
    } else if (cell === "scroll" || cell === "flick") {
      const steps = [];
      for (let i = 1; i < N; i++) {
        steps.push({ i, at: await pageNow(tab) });
        await tab.keyboard.press("ArrowDown");
        await sleep(cell === "scroll" ? STEADY_MS : FLICK_MS);
      }
      const ok = await waitFor(tab, shownFn, [N - 1, N], WAIT_MS);
      const log = await tab.evaluate(() => globalThis.__watch);
      const waits = steps.map((s, k) => { const t = shownAt(log, s.i, s.at); const next = steps[k + 1]?.at ?? Infinity; return t !== null && t < next ? t - s.at : null; });
      row.onTime = waits.filter((w) => w !== null).length;
      row.steps = steps.length;
      row.stopMs = ok ? shownAt(log, N - 1, steps.at(-1).at) - steps.at(-1).at : null;
      await waitFor(tab, filledFn, null, WAIT_MS);
    } else if (cell === "pause") {
      await sleep(PAUSE_MS);
      const at = await pageNow(tab);
      await tab.keyboard.press("End");
      const ok = await waitFor(tab, shownFn, [N - 1, N], WAIT_MS);
      row.askMs = ok ? shownAt(await tab.evaluate(() => globalThis.__watch), N - 1, at) - at : null;
      await sleep(500);
    } else {
      row.filled = await waitFor(tab, filledFn, null, WAIT_MS);
    }
    const log = await tab.evaluate(() => globalThis.__watch);
    row.firstMs = first ? shownAt(log, 0) - (await tab.evaluate(() => performance.timeOrigin)) : null;
    row.end = statusNumbers(log.at(-1)?.status ?? "");
    row.wallMs = Date.now() - t0;
  } catch (e) {
    row.error = String(e?.message ?? e).slice(0, 300);
  } finally {
    await browser.close().catch(() => {});
    const tail = await ln.end();
    Object.assign(row, tallyOf(tail), { kernelDrops: rcvbufErrors() - kernelDropsBefore, serverCpuMs: cpuMs(srv.pid) });
    await stop(srv);
    await stop(page.http);
  }
  const received = row.end?.received || 0;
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
    const show = ["firstMs", "jumpMs", "stopMs", "onTime", "askMs", "sentPerNeeded", "queueP99Ms", "serverCpuMs", "lateP99", "void", "error"]
      .filter((k) => row[k] !== undefined).map((k) => `${k}=${typeof row[k] === "number" ? Math.round(row[k] * 100) / 100 : row[k]}`);
    console.log(`round ${r} ${LINK} ${arm.name} ${cell} fill=${row.end?.fill} exact=${row.end?.exact}/${row.end?.received} dials=${row.dials} ${show.join(" ")}`);
  }
}
