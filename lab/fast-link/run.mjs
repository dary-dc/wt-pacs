/**
 * The run of docs/transport/evidence/fast-link.md §4 on one cell: a kernel shaper on a veth pair between this
 * namespace (the browser's) and the server's, check 1's blasts, then the five arms in the seeded order, a fresh server
 * and browser a visit. Rows go to `--out` as they land. lab/fast-link/README.md
 *
 *   node lab/fast-link/run.mjs --cell 1000-40 --seed SEED [--run 1] [--rounds 10] [--smoke] [--arms A,B]
 *     [--kinds plain,jump] [--limit-ms 30000] [--idle-ms 5000] [--series DIR] [--server PATH] [--chrome PATH]
 *     [--page COMMIT] [--out FILE] [--trace DIR [--net-log] [--server-untraced PATH] [--server-clock-at-start PATH]
 *     [--server-first-sample PATH]]
 *   --trace: each visit's server controller and path traces (and with --net-log Chrome's net log), reduced into the row's
 *   `start` (lab/wt-start-mode/README.md); the server must be built with `telemetry`. Arm WTu: WT on the untraced server;
 *   arm WTs: WT, traced, on the server built with `lab-probe-rtt-clock-at-start` before its first sample; arm WTf: the same
 *   with its first sample (late-quic-start.md §15).
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync, spawn, spawnSync } from "node:child_process";
import { createRequire } from "node:module";
import { failedVisit, metrics } from "../htj2k-transports/checks.mjs";
import { CELLS, blastVerdict, judge, shaperQdiscs, threadCpu, visitsOf } from "./checks.mjs";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const LAB = path.join(ROOT, "lab/htj2k-transports");
const argv = process.argv.slice(2);
const arg = (k, d) => (argv.includes(k) ? argv[argv.indexOf(k) + 1] : d);

if (!process.env.FAST_LINK_NS) {
  const r = spawnSync("unshare", ["-rn", process.execPath, ...process.argv.slice(1)], { stdio: "inherit", env: { ...process.env, FAST_LINK_NS: "1" } });
  process.exit(r.status ?? 1);
}

const CELL = arg("--cell");
const SEED = arg("--seed");
const SMOKE = argv.includes("--smoke");
const RUN = arg("--run", SMOKE ? "smoke" : "1");
const ROUNDS = Number(arg("--rounds", SMOKE ? 1 : 10));
const SERIES = path.resolve(arg("--series", path.join(LAB, ".series")));
const SERVER = arg("--server", path.join(ROOT, "target/release/series-server"));
const IDLE_MS = Number(arg("--idle-ms", 5_000));
const LIMIT_MS = Number(arg("--limit-ms", 30_000));
const PAGE_COMMIT = arg("--page");
const TRACE = argv.includes("--trace") ? path.resolve(arg("--trace")) : null;
const NET_LOG = argv.includes("--net-log");
const SERVER_UNTRACED = arg("--server-untraced");
const SERVER_CLOCK_AT_START = arg("--server-clock-at-start");
const SERVER_FIRST_SAMPLE = arg("--server-first-sample");
const OUT = path.resolve(arg("--out", path.join(ROOT, `lab/fast-link/rows/${CELL}-${RUN}.jsonl`)));
if (!CELLS[CELL]) throw new Error(`--cell ${CELL}: one of ${Object.keys(CELLS).join(" ")}`);
if (!SEED || !PAGE_COMMIT) throw new Error("--seed and --page: the page's seed and the commit that fixed it (§4 Order)");
const { mbps, rtt } = CELLS[CELL];

const [CLIENT_IP, SERVER_IP] = ["10.77.0.1", "10.77.0.2"];
const [WT_PORT, GET_PORT, H2_PORT, PAGE_PORT, CEILING_PORT] = [4433, 4434, 8443, 8765, 4500];
const INDEX = `http://127.0.0.1:${PAGE_PORT}/lab/htj2k-transports/dist/series.index.json`;
const fetchUrl = (port) => `https://${SERVER_IP}:${port}/series.bin?index=${encodeURIComponent(INDEX)}`;
const WT = { transport: "/client/transport/ts/dist/session.js", url: `https://${SERVER_IP}:${WT_PORT}/`, quic: ["transport"] };
const ARMS = {
  WT,
  "WT'": WT,
  WTu: { ...WT, untraced: true, server: SERVER_UNTRACED },
  WTs: { ...WT, server: SERVER_CLOCK_AT_START },
  WTf: { ...WT, server: SERVER_FIRST_SAMPLE },
  WS: { transport: "/client/transport/ts/dist/ws-session.js", url: WT.url, tcp: true, ws: true },
  H2: { transport: "/lab/htj2k-transports/dist/fetch-session.js", url: fetchUrl(H2_PORT), tcp: true, proto: "h2", nginx: true },
  H3: { transport: "/lab/htj2k-transports/dist/fetch-session.js", url: fetchUrl(GET_PORT), quic: ["transport", "lab_get"], proto: "h3",
    switches: [`--origin-to-force-quic-on=${SERVER_IP}:${GET_PORT}`] },
};
const NAMES = (arg("--arms") ?? Object.keys(ARMS).join(",")).split(",");
const KINDS = (arg("--kinds") ?? "plain,jump").split(",");

const T = fs.mkdtempSync(path.join(os.tmpdir(), "fast-link-"));
const kids = new Set();
const start = (cmd, args, log, env) => {
  const k = spawn(cmd, args, { cwd: ROOT, env: { ...process.env, ...env }, stdio: ["ignore", fs.openSync(log, "w"), fs.openSync(log, "a")] });
  kids.add(k);
  return k;
};
const stop = async (k) => {
  if (k.exitCode === null && k.signalCode === null) k.kill("SIGTERM");
  await new Promise((r) => (k.exitCode !== null || k.signalCode !== null ? r() : k.once("exit", r)));
  kids.delete(k);
};
process.on("exit", () => {
  for (const k of kids) k.kill("SIGKILL");
  fs.rmSync(T, { recursive: true, force: true });
});
process.on("SIGTERM", () => process.exit(143));
process.on("SIGINT", () => process.exit(130));
const sh = (cmd) => execFileSync("bash", ["-c", cmd], { cwd: ROOT }).toString().trim();
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function until(file, text, ms = 15_000) {
  for (const t0 = Date.now(); Date.now() - t0 < ms; await sleep(50)) {
    const line = (fs.existsSync(file) ? fs.readFileSync(file, "utf8") : "").split("\n").find((l) => l.includes(text));
    if (line) return line;
  }
  throw new Error(`${path.basename(file)} never said ${text}: ${fs.existsSync(file) ? fs.readFileSync(file, "utf8").slice(-400) : ""}`);
}
const cores = () => fs.readFileSync("/proc/stat", "utf8").split("\n").filter((l) => /^cpu\d/.test(l)).map((l) => {
  const v = l.split(/\s+/).slice(1, 9).map(Number);
  return { busy: v[0] + v[1] + v[2] + v[5] + v[6] + v[7], softirq: v[6], total: v.reduce((a, b) => a + b, 0) };
});
const share = (a, b, key) => a.map((c, k) => (b[k][key] - c[key]) / Math.max(1, b[k].total - c.total));

/** Every thread's CPU (schedstat, ns); the network service's threads marked. */
function threads() {
  const out = {};
  for (const pid of fs.readdirSync("/proc").filter((p) => /^\d+$/.test(p))) {
    let cmd;
    try {
      cmd = fs.readFileSync(`/proc/${pid}/cmdline`, "latin1");
    } catch {
      continue;
    }
    const networkService = cmd.includes("network.mojom.NetworkService");
    let tids = [];
    try {
      tids = fs.readdirSync(`/proc/${pid}/task`);
    } catch {}
    for (const tid of tids) {
      try {
        const ns = Number(fs.readFileSync(`/proc/${pid}/task/${tid}/schedstat`, "utf8").split(" ")[0]);
        out[`${pid}/${tid}`] = { ns, comm: fs.readFileSync(`/proc/${pid}/task/${tid}/comm`, "utf8").trim(), networkService };
      } catch {}
    }
  }
  return out;
}

// The server and the shaper's other side on cores 0-1; this driver, the page server and the browser on 2-3.
sh(`taskset -a -p -c 2,3 ${process.pid} >/dev/null; ip link set lo up`);

/** The server's namespace, the veth pair, §4's qdiscs each way and the TCP buffers, read back; anything refused stops the run. */
async function shaper() {
  const ns = start("unshare", ["-n", "sleep", "infinity"], `${T}/ns.log`);
  const own = fs.readlinkSync("/proc/self/ns/net");
  const netns = `/proc/${ns.pid}/ns/net`;
  for (let n = 0; fs.readlinkSync(netns) === own; n++) {
    if (n > 100) throw new Error("STOP: no server namespace");
    await sleep(20);
  }
  const inNs = (cmd) => sh(`nsenter --net=${netns} bash -c '${cmd}'`);
  sh(`ip link add c0 type veth peer name s0 netns ${ns.pid} && ip addr add ${CLIENT_IP}/24 dev c0 && ethtool -K c0 tso off gso off gro off >/dev/null && ip link set c0 up`);
  inNs(`ip link set lo up && ip addr add ${SERVER_IP}/24 dev s0 && ethtool -K s0 tso off gso off gro off >/dev/null && ip link set s0 up`);
  for (const q of shaperQdiscs("c0", CELLS[CELL])) sh(q);
  for (const q of shaperQdiscs("s0", CELLS[CELL])) inNs(q);
  const want = { tcp_rmem: "4096 131072 67108864", tcp_wmem: "4096 16384 67108864" };
  const server = { ...want, tcp_congestion_control: "bbr", tcp_notsent_lowat: "16384" };
  const read = { client: {}, server: {} };
  for (const [side, settings, run] of [["client", want, sh], ["server", server, inNs]]) {
    for (const [k, v] of Object.entries(settings)) {
      read[side][k] = run(`echo "${v}" > /proc/sys/net/ipv4/${k}; cat /proc/sys/net/ipv4/${k}`).replace(/\s+/g, " ");
      if (read[side][k] !== v) throw new Error(`STOP: the ${side}'s namespace refused ${k}=${v} (read ${read[side][k]})`);
    }
  }
  read.rmem_max = sh("cat /proc/sys/net/core/rmem_max");
  read.qdiscs = { "client->server": sh("tc qdisc show dev c0"), "server->client": inNs("tc qdisc show dev s0") };
  return { ns, netns, inNs, read };
}

/** Each direction's shaper drops and bytes (tc -s), the server's UDP and the client's UDP counters. */
function counters(link) {
  // `dropped` counts sends, not packets: a GSO send (≤ 24 QUIC packets, or a TCP burst) is one. docs/rig-limits.md §3
  const tcStats = (out) => [...out.matchAll(/qdisc (\w+) .*?\n\s*Sent (\d+) bytes (\d+) pkt \(dropped (\d+), overlimits (\d+)/g)]
    .map((m) => ({ qdisc: m[1], bytes: +m[2], packets: +m[3], dropped: +m[4], overlimits: +m[5] }));
  const udp = (out) => {
    const [h, v] = out.split("\n").filter((l) => l.startsWith("Udp:")).map((l) => l.split(/\s+/));
    return Object.fromEntries(h.slice(1).map((k, i) => [k, +v[i + 1]]));
  };
  return {
    "client->server": tcStats(sh("tc -s qdisc show dev c0")),
    "server->client": tcStats(link.inNs("tc -s qdisc show dev s0")),
    serverUdp: udp(link.inNs("cat /proc/net/snmp")),
    clientUdp: udp(sh("cat /proc/net/snmp")),
  };
}
function counterDelta(a, b) {
  const d = (x, y) => (typeof y === "number" ? y - (x ?? 0) : typeof y !== "object" ? y
    : Array.isArray(y) ? y.map((v, k) => d(x?.[k], v)) : Object.fromEntries(Object.keys(y).map((k) => [k, d(x?.[k], y[k])])));
  return d(a, b);
}

/** Check 1: ceiling.py's TCP and UDP blasts each way across the shaper at the cell's rate. */
async function blasts(link) {
  const serve = start("nsenter", [`--net=${link.netns}`, "taskset", "-c", "0,1", "python3", "lab/host/ceiling.py", "serve", "--port", String(CEILING_PORT), "--for", "180"], `${T}/ceiling-serve.log`);
  await sleep(500);
  const out = sh(`python3 lab/host/ceiling.py client --host ${SERVER_IP} --port ${CEILING_PORT} --rounds 1 --secs 25 --rates ${mbps} --gso 40 --wait 10`);
  await stop(serve);
  const rows = out.split("\n").filter(Boolean).map((l) => JSON.parse(l));
  return { ...blastVerdict(rows, mbps), rows };
}

const meta = JSON.parse(fs.readFileSync(path.join(SERIES, "metadata.json"), "utf8"));
const index = JSON.parse(fs.readFileSync(path.join(SERIES, "series.index.json"), "utf8"));
const envelope = (i) => index.ranges[i][1];
fs.mkdirSync(path.join(LAB, "dist"), { recursive: true });
fs.copyFileSync(path.join(SERIES, "series.index.json"), path.join(LAB, "dist/series.index.json"));
sh(`openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout ${T}/key.pem -out ${T}/cert.pem \
  -days 10 -nodes -subj '/CN=localhost' -addext 'subjectAltName=IP:${SERVER_IP}' 2>/dev/null`);
const spki = sh(`openssl x509 -in ${T}/cert.pem -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64`);
const certHash = sh(`openssl x509 -in ${T}/cert.pem -outform DER | openssl dgst -sha256 -hex | sed 's/.* //'`);
const nginxVersion = sh(`bash ${LAB}/nginx.sh fetch 2>&1 | grep -m1 'nginx version'`);
const pageServer = start("python3", ["server/dev-server.py", "--port", String(PAGE_PORT)], `${T}/page.log`);
await sleep(500);
const { chromium } = createRequire(import.meta.url)("playwright");
const CHROME = arg("--chrome");

const traceEnv = (arm) => (TRACE && !arm.untraced ? { WTPACS_CC_TRACE: `${T}/cc.jsonl`, WTPACS_PATH_TELEMETRY: "1", WTPACS_PATH_TELEMETRY_MS: "50",
  WTPACS_PATH_TELEMETRY_PATH: `${T}/path.jsonl` } : {});

async function startServer(arm, netns) {
  if (arm.nginx) {
    const k = start("nsenter", [`--net=${netns}`, "taskset", "-c", "0,1", "bash", `${LAB}/nginx.sh`, "run"], `${T}/server.log`,
      { PORT: String(H2_PORT), CERT: `${T}/cert.pem`, KEY: `${T}/key.pem`, SERIES, RUN: `${T}/nginx` });
    for (let n = 0; spawnSync("nsenter", [`--net=${netns}`, "bash", "-c", `exec 3<>/dev/tcp/127.0.0.1/${H2_PORT}`]).status; n++) {
      if (n > 100) throw new Error(`nginx never listened: ${fs.readFileSync(`${T}/server.log`, "utf8").slice(-400)}`);
      await sleep(50);
    }
    return { k, banner: nginxVersion };
  }
  if ("server" in arm && !arm.server) throw new Error("STOP: arms WTu, WTs and WTf need --server-untraced, --server-clock-at-start and --server-first-sample");
  const k = start("nsenter", [`--net=${netns}`, "taskset", "-c", "0,1", arm.server ?? SERVER, "--series", path.join(SERIES, "series.sbnd"),
    "--cert-pem", `${T}/cert.pem`, "--key-pem", `${T}/key.pem`, "--port", String(WT_PORT), "--bind", SERVER_IP, "--websocket",
    "--allow-origin", `http://127.0.0.1:${PAGE_PORT}`, "--lab-get-port", String(GET_PORT), "--lab-get-file", path.join(SERIES, "series.bin")],
  `${T}/server.log`, traceEnv(arm));
  await until(`${T}/server.log`, "telemetry=");
  return { k, banner: fs.readFileSync(`${T}/server.log`, "utf8").split("\n").filter((l) => /^[a-z_]+=/.test(l)).join("\n") };
}

async function visit(link, round, name, kind, prev) {
  const arm = ARMS[name];
  const row = { cell: CELL, run: RUN, round, arm: name, kind, prev, seed: SEED, smoke: SMOKE || undefined, page: PAGE_COMMIT, at: new Date().toISOString() };
  let server, browser;
  let closing = false;
  if (TRACE) for (const f of ["cc.jsonl", "path.jsonl", "netlog.json"]) fs.rmSync(`${T}/${f}`, { force: true });
  try {
    server = await startServer(arm, link.netns);
    row.banner = server.banner;
    const switches = [`--ignore-certificate-errors-spki-list=${spki}`, "--enable-quic", ...(arm.switches ?? [])];
    const netLog = TRACE && NET_LOG && !arm.untraced ? [`--log-net-log=${T}/netlog.json`, "--net-log-capture-mode=Default"] : [];
    browser = await chromium.launch({ headless: true, executablePath: CHROME, args: [...switches, ...netLog] });
    browser.on("disconnected", () => closing || (row.crash ??= "the browser disconnected"));
    Object.assign(row, { browser: browser.version(), switches });
    const page = await browser.newPage();
    page.on("crash", () => (row.crash ??= "the page crashed"));
    page.on("pageerror", (e) => (row.pageErrors ??= []).push(String(e?.message ?? e)));
    await page.goto(`http://127.0.0.1:${PAGE_PORT}/lab/htj2k-transports/page.html`);
    await page.waitForFunction(() => globalThis.__ready);
    const [c0, t0, n0, w0] = [counters(link), threads(), cores(), performance.now()];
    row.visitMonoMs = Number(process.hrtime.bigint()) / 1e6;
    let guard;
    const r = await Promise.race([
      page.evaluate((a) => globalThis.visit(a), { transport: arm.transport, url: arm.url, hash: certHash, kind, limitMs: LIMIT_MS }),
      new Promise((_, reject) => (guard = setTimeout(() => reject(new Error("the page never returned")), LIMIT_MS + 60_000))),
    ]).finally(() => clearTimeout(guard));
    const [w1, n1, t1, c1] = [performance.now(), cores(), threads(), counters(link)];
    const spanMs = w1 - w0;
    row.cpu = threadCpu(t0, t1, spanMs);
    row.busiestCore = Math.max(...share(n0, n1, "busy"));
    row.softirq = share(n0, n1, "softirq");
    row.counters = counterDelta(c0, c1);
    if (arm.tcp) {
      const ss = sh(`nsenter --net=${link.netns} ss -tin state established '( sport = :${WT_PORT} or sport = :${H2_PORT} )' || true`);
      row.tcpCongestion = [...new Set([...ss.matchAll(/(\S+) wscale:/g)].map((m) => m[1]))];
      row.tcpBytesSent = [...ss.matchAll(/bytes_sent:(\d+)/g)].reduce((n, m) => n + Number(m[1]), 0);
      if (arm.ws) row.upgrade = new RegExp(`${SERVER_IP}:${WT_PORT}\\s`).test(ss) ? "websocket" : null;
    }
    const at = (t) => (t === null || t === undefined ? t : t - r.dial);
    Object.assign(row, { timedOut: r.timedOut || undefined, limitMs: LIMIT_MS, dial: r.dial, askAt: at(r.askAt), end: at(r.end),
      lastByte: Object.fromEntries(Object.entries(r.lastByte).map(([i, t]) => [i, at(t)])), failures: r.failures,
      error: r.error ?? undefined });
    row.failed = failedVisit(row) ?? undefined;
    if (row.failed) Object.assign(row, { timedOut: true, end: LIMIT_MS });
    Object.assign(row, metrics({ ...row, dial: 0 }));
    row.deliveredBytes = Object.keys(row.lastByte).reduce((n, i) => n + envelope(Number(i)), 0);
    row.receiveMsPerMB = row.deliveredBytes ? row.cpu.ioMs / (row.deliveredBytes / 1e6) : null;
    const checked = await page.evaluate((d) => globalThis.check(d), meta.digests.frames);
    row.exact = checked.exact ?? {};
    row.protocols = checked.protocols;
    if (checked.error) row.checkError = checked.error;
    if (r.timedOut) row.serverLog = sh(`tail -c 2000 ${T}/server.log; tail -c 2000 ${T}/nginx/error.log 2>/dev/null || true`);
    if (server.k.exitCode !== null || server.k.signalCode !== null) row.crash ??= "the server exited";
  } catch (e) {
    row.crash ??= String(e?.message ?? e);
    if (row.crash.startsWith("STOP:")) throw e;
  } finally {
    closing = true;
    await browser?.close().catch(() => {});
    if (server) await stop(server.k);
  }
  if (TRACE && !arm.untraced) keepTrace(row);
  return row;
}

/** The visit's traces reduced into `row.start`, and kept whole, gzipped, under TRACE. */
function keepTrace(row) {
  const name = `${CELL}-${RUN}-r${row.round}-${row.arm.replace("'", "p")}-${row.kind}`;
  fs.mkdirSync(path.join(TRACE, "netlog"), { recursive: true });
  try {
    row.start = JSON.parse(sh(`python3 lab/wt-start-mode/reduce.py ${T}/netlog.json ${T}/cc.jsonl ${T}/path.jsonl ${envelope(0)} ${row.visitMonoMs}`));
  } catch (e) {
    row.start = { error: String(e?.message ?? e).slice(0, 400) };
  }
  for (const [f, to] of [["cc.jsonl", `${name}.cc.jsonl.gz`], ["path.jsonl", `${name}.path.jsonl.gz`], ["netlog.json", `netlog/${name}.json.gz`]]) {
    if (fs.existsSync(`${T}/${f}`)) sh(`gzip -c ${T}/${f} > ${path.join(TRACE, to)}`);
  }
}

fs.mkdirSync(path.dirname(OUT), { recursive: true });
const link = await shaper();
const blast = await blasts(link);
const head = { cell: CELL, run: RUN, seed: SEED, page: PAGE_COMMIT, at: new Date().toISOString(), check1: blast, link: link.read, chrome: CHROME };
fs.writeFileSync(OUT.replace(/\.jsonl$/, ".check1.json"), JSON.stringify(head, null, 1) + "\n");
console.log(`${CELL} run ${RUN}: check 1 ${blast.ok ? "passed" : "FAILED"}: ${blast.blasts.map((b) => `${b.test} ${b.onWireMbps.toFixed(0)}`).join(", ")} Mbit/s on the wire`);
let stopped = blast.ok ? null : "check 1: the shaper does not carry the cell's rate; nothing from this cell counts";
let first = true;
outer: for (let round = 0; round < ROUNDS && !stopped; round++) {
  let prev = null;
  for (const { arm: name, kind } of visitsOf(SEED, CELL, round, NAMES, KINDS)) {
    if (!first) await sleep(IDLE_MS);
    first = false;
    let row;
    try {
      row = await visit(link, round, name, kind, prev);
    } catch (e) {
      stopped = String(e?.message ?? e);
      break outer;
    }
    stopped = judge(row, ARMS[name]);
    fs.appendFileSync(OUT, JSON.stringify(row) + "\n");
    const m = kind === "plain" ? `F ${row.F?.toFixed(0)} G ${row.G?.toFixed(0)}` : `J ${row.J?.toFixed(0)} JF ${row.JF?.toFixed(0)}`;
    console.log(`r${round} ${kind.padEnd(5)} ${name.padEnd(3)} ${m} ms F0 ${row.F0?.toFixed(0)} io ${row.cpu?.ioShare?.toFixed(2)} ` +
      `${row.receiveMsPerMB?.toFixed(2)} ms/MB core ${row.busiestCore?.toFixed(2)} ${row.protocols?.join(",") ?? ""}` +
      `${row.timedOut ? "  TIMEOUT" : ""}${row.void ? `  VOID ${row.void.join("; ")}` : ""}`);
    if (stopped) break outer;
    prev = name;
  }
}
await stop(pageServer);
await stop(link.ns);
if (stopped) {
  console.log(`STOPPED: ${stopped}`);
  process.exit(3);
}
