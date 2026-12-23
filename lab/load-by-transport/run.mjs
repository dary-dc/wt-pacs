/**
 * The run of docs/server/evidence/load-by-transport.md §5 with §A1 and §A2 on one link: a fresh kernel link and server a
 * visit, N sessions at once, the arms in a seeded Williams order. Rows go to --out as they land. README.md here.
 *
 *   node lab/load-by-transport/run.mjs --link clean|r1|bursts|police --order main|second|hold|pilot [--run 1]
 *     [--sessions 1,16,64] [--rounds 6] [--arms A,B] [--trace] [--chrome PATH] [--out FILE]
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync, spawn, spawnSync } from "node:child_process";
import { createRequire } from "node:module";
import { order } from "../order.mjs";
import { ARMS, ORDERS, busy, nginxConf, placesOpen, saturation, seedOf, skmem, routerCounts, sessionEnds } from "./readings.mjs";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const HERE = path.join(ROOT, "lab/load-by-transport");
const argv = process.argv.slice(2);
const arg = (k, d) => (argv.includes(k) ? argv[argv.indexOf(k) + 1] : d);

if (!process.env.LOAD_BY_TRANSPORT_NS) {
  const r = spawnSync("unshare", ["-rn", process.execPath, ...process.argv.slice(1)], { stdio: "inherit", env: { ...process.env, LOAD_BY_TRANSPORT_NS: "1" } });
  process.exit(r.status ?? 1);
}

const LINK = arg("--link");
const ORDER = arg("--order", "main");
const RUN = arg("--run", ORDER === "pilot" ? "pilot" : "1");
const PLAN = ORDERS[ORDER];
if (!PLAN || !PLAN.links.includes(LINK)) throw new Error(`--order ${ORDER} --link ${LINK}: not a cell of §5 (${JSON.stringify(ORDERS)})`);
const NS = (arg("--sessions") ?? PLAN.sessions.join(",")).split(",").map(Number);
const NAMES = (arg("--arms") ?? PLAN.arms.join(",")).split(",");
const ROUNDS = Number(arg("--rounds", PLAN.rounds));
const TRACE = argv.includes("--trace");
const SERVER = arg("--server", path.join(ROOT, "target/release/series-server"));
const NATIVE = arg("--native", path.join(ROOT, "target/release/native-fill"));
const SERIES = path.join(HERE, ".series");
const PAGE_COMMIT = arg("--page", "16bb20e46");
const OUT = path.resolve(arg("--out", path.join(HERE, `rows/${ORDER}-${LINK}-${RUN}.jsonl`)));
const FILL_LIMIT_MS = Number(arg("--limit-ms", 180_000));
const SERVER_IP = "10.77.0.2";
const [PORT, PAGE_PORT] = [4433, 8765];
const HALF_FILL_MS = 21_500; // 107 407 602 B at 20 Mbit/s a session is 43 s: the dying cells' moment
const PLACE_WAIT_MS = { fill: 40_000, idle: 40_000, reconnect: 40_000, killed: 120_000, vanished: 120_000, "vanished-idle": 180_000 };
const TUNNEL_PORT = 443;

const T = fs.mkdtempSync(path.join(os.tmpdir(), "load-by-transport-"));
const kids = new Set();
const start = (cmd, args, log, env) => {
  const k = spawn(cmd, args, { cwd: ROOT, env: { ...process.env, ...env }, stdio: ["ignore", fs.openSync(log, "w"), fs.openSync(log, "a")] });
  kids.add(k);
  return k;
};
const stop = async (k, signal = "SIGTERM") => {
  if (k.exitCode === null && k.signalCode === null) k.kill(signal);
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
const read = (f) => {
  try {
    return fs.readFileSync(f, "utf8");
  } catch {
    return ""; // a thread or process can end between its listing and its read
  }
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function until(file, text, ms = 15_000) {
  for (const t0 = Date.now(); Date.now() - t0 < ms; await sleep(50)) if (read(file).includes(text)) return read(file);
  throw new Error(`${path.basename(file)} never said ${text}: ${read(file).slice(-400)}`);
}
const inNs = (ns, cmd) => spawnSync("nsenter", [`--net=${ns}`, "sh", "-c", cmd]).stdout.toString();

// The server on core 0 (taskset per server); this driver, the clients and the link's commands on 1-3.
sh(`taskset -a -p -c 1-3 ${process.pid} >/dev/null; ip link set lo up`);
const digests = JSON.parse(fs.readFileSync(path.join(SERIES, "digests.json"), "utf8"));
const NEEDED = JSON.parse(fs.readFileSync(path.join(ROOT, "lab/transport-waste/sizes.json"), "utf8")).exact.reduce((a, b) => a + b, 0);
sh(`openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout ${T}/key.pem -out ${T}/cert.pem \
  -days 10 -nodes -subj '/CN=localhost' -addext 'subjectAltName=IP:${SERVER_IP}' 2>/dev/null`);
const spki = sh(`openssl x509 -in ${T}/cert.pem -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64`);
const certHash = sh(`openssl x509 -in ${T}/cert.pem -outform DER | openssl dgst -sha256 -hex | sed 's/.* //'`);
const pageServer = start("python3", ["server/dev-server.py", "--port", String(PAGE_PORT)], `${T}/page.log`);
await sleep(500);
const { chromium } = createRequire(import.meta.url)("playwright");
const CHROME = arg("--chrome");

/** The arm's sysctls written in the server's namespace and read back; refused, the run stops. */
function sysctls(netns, arm) {
  const out = {};
  for (const [k, v] of Object.entries(arm.sysctl ?? {})) {
    out[k] = inNs(netns, `echo ${v} > /proc/sys/net/ipv4/${k}; cat /proc/sys/net/ipv4/${k}`).trim();
    if (out[k] !== String(v)) throw new Error(`STOP: the server's namespace refused ${k}=${v} (read ${out[k]})`);
  }
  return out;
}

async function startServer(arm, netns) {
  const log = `${T}/server.log`;
  const k = start("nsenter", [`--net=${netns}`, "taskset", "-c", "0", SERVER, "--series", `${SERIES}/series.sbnd`,
    "--cert-pem", `${T}/cert.pem`, "--key-pem", `${T}/key.pem`, "--port", String(PORT), "--bind", SERVER_IP,
    "--allow-origin", `http://127.0.0.1:${PAGE_PORT}`, "--max-sessions-per-address", "128", "--max-sessions", "256", ...arm.server],
  log, { RUST_LOG: "series_server=info", NO_COLOR: "1" });
  await until(log, "telemetry=");
  const banner = read(log).split("\n").filter((l) => /^[a-z_]+=/.test(l)).join("\n");
  if (arm.client === "ws" && !/^ws_congestion=bbr$/m.test(banner)) throw new Error(`STOP: the WebSocket is not on bbr: ${banner}`);
  return { k, log, banner, pid: Number(inNs(netns, `pgrep -n -f '^${SERVER}'`).trim()) || k.pid };
}

function proc(pid) {
  const stat = read(`/proc/${pid}/stat`).split(") ")[1]?.split(" ") ?? [];
  const status = read(`/proc/${pid}/status`);
  const kb = (key) => Number(status.match(new RegExp(`^${key}:\\s+(\\d+)`, "m"))?.[1] ?? 0);
  const snmp = read(`/proc/${pid}/net/snmp`).split("\n").filter((l) => l.startsWith("Udp:")).map((l) => l.split(/\s+/));
  const udp = (key) => (snmp.length === 2 ? Number(snmp[1][snmp[0].indexOf(key)]) : null);
  let tasks = [];
  try {
    tasks = fs.readdirSync(`/proc/${pid}/task`).map((t) => read(`/proc/${pid}/task/${t}/status`));
  } catch {}
  const switches = (key) => tasks.reduce((a, t) => a + Number(t.match(new RegExp(`^${key}:\\s+(\\d+)`, "m"))?.[1] ?? 0), 0);
  return { user: Number(stat[11]), sys: Number(stat[12]), hwm_kb: kb("VmHWM"), rss_kb: kb("VmRSS"),
    voluntary: switches("voluntary_ctxt_switches"), involuntary: switches("nonvoluntary_ctxt_switches"),
    sndbuf_errors: udp("SndbufErrors"), rcvbuf_errors: udp("RcvbufErrors"), fds: count(`/proc/${pid}/fd`) };
}
const count = (dir) => {
  try {
    return fs.readdirSync(dir).length;
  } catch {
    return null;
  }
};
const perCore = () => read("/proc/stat").split("\n").filter((l) => /^cpu\d/.test(l)).map((l) => l.split(/\s+/).slice(1, 9).map(Number));

/** Every process under `pid`, from /proc: a browser's renderers and network service included. */
function descendants(pid) {
  const parent = Object.fromEntries(fs.readdirSync("/proc").filter((d) => /^\d+$/.test(d)).map((d) => [d, read(`/proc/${d}/stat`).split(") ")[1]?.split(" ")[1]]));
  const out = [];
  for (let frontier = [String(pid)]; frontier.length; ) {
    frontier = Object.keys(parent).filter((d) => frontier.includes(parent[d]));
    out.push(...frontier.map(Number));
  }
  return out;
}

async function startNginx(form, netns) {
  const conf = nginxConf(form, read(path.join(ROOT, "deploy/nginx/entrypoint.sh")), read(path.join(ROOT, "deploy/nginx/websocket.conf")),
    { listen: `${SERVER_IP}:${TUNNEL_PORT}`, upstream: `${SERVER_IP}:${PORT}`, dir: T });
  fs.writeFileSync(`${T}/nginx.conf`, conf.text);
  fs.writeFileSync(`${T}/nginx.log`, "");
  const k = start("nsenter", [`--net=${netns}`, "taskset", "-c", "0", "nginx", "-e", `${T}/nginx.log`, "-c", `${T}/nginx.conf`, "-g", "daemon off;"],
    `${T}/nginx.out`);
  for (const t0 = Date.now(); !inNs(netns, `ss -tlnH '( sport = :${TUNNEL_PORT} )'`).trim(); await sleep(50))
    if (Date.now() - t0 > 10_000 || k.exitCode !== null) throw new Error(`STOP: nginx did not listen: ${read(`${T}/nginx.out`)}${read(`${T}/nginx.log`).slice(-400)}`);
  return { k, form, listen: conf.listen, send_timeout: conf.send_timeout, version: spawnSync("nginx", ["-v"]).stderr.toString().trim() };
}

/** Why nginx closed each tunnel, from its error log: a client or upstream timeout, or a socket error. */
const tunnelEnds = (log) => ({
  client_timed_out: (log.match(/client timed out/g) ?? []).length,
  upstream_timed_out: (log.match(/upstream timed out/g) ?? []).length,
  connection_timed_out: (log.match(/\(110: Connection timed out\)/g) ?? []).length,
});

/** N browser sessions in one headless Chromium, each its own context, so its own connection; `go` navigates them. */
async function browserClients(arm, n, cell) {
  const browser = await chromium.launch({ headless: true, executablePath: CHROME, args: [`--ignore-certificate-errors-spki-list=${spki}`, "--enable-quic"] });
  const page = { reconnect: "reconnect", idle: "idle", "vanished-idle": "idle" }[cell] ?? "fill";
  const dial = arm.nginx ? `https://${SERVER_IP}:${TUNNEL_PORT}/id/` : `https://${SERVER_IP}:${PORT}/`;
  const url = `http://127.0.0.1:${PAGE_PORT}/lab/load-by-transport/fill.html?transport=${arm.client}&cell=${page}` +
    `&url=${encodeURIComponent(dial)}&hash=${certHash}`;
  const pages = [];
  for (let i = 0; i < n; i++) pages.push(await (await browser.newContext()).newPage());
  const go = () => Promise.all(pages.map((p) => p.goto(url))).then(() => Promise.all(pages.map((p) => p.waitForFunction(() => globalThis.__session, null, { timeout: FILL_LIMIT_MS, polling: 250 })
    .then(() => p.evaluate(() => globalThis.__session), (e) => ({ error: String(e?.message ?? e) })))));
  const kill = () => descendants(process.pid).filter((pid) => read(`/proc/${pid}/cmdline`).includes(CHROME ?? "chrom")).forEach((pid) => {
    try {
      process.kill(pid, "SIGKILL");
    } catch {}
  });
  return { go, browser: browser.version(), kill, close: () => browser.close().catch(() => {}) };
}

/** N native-fill processes, one a session (its own socket and port, as N devices), started by `go`. */
function nativeClients(n) {
  let procs = [];
  const result = (k, i) => {
    const log = read(`${T}/native.${i}.log`);
    const total = log.match(/^total bytes=(\d+) ms=([\d.]+) dial_ms=([\d.]+) .*failed=(\d+)/m);
    const exact = (log.match(/ identical=true /g) ?? []).length;
    return total ? { frames: exact + Number(total[4]), exact, bytes: Number(total[1]), failed: Number(total[4]), dial_ms: Math.round(Number(total[3])), ms: Math.round(Number(total[2]) + Number(total[3])) }
      : { error: log.slice(-300) || `exit ${k.exitCode ?? k.signalCode}` };
  };
  const go = () => {
    procs = Array.from({ length: n }, (_, i) => start(NATIVE, ["--url", `https://${SERVER_IP}:${PORT}/`, "--cert-sha256", certHash,
      "--bundle", `${SERIES}/series.sbnd`, "--fill", `0-${digests.length - 1}`], `${T}/native.${i}.log`, { TOKIO_WORKER_THREADS: "1" }));
    return Promise.all(procs.map((k, i) => new Promise((r) => (k.exitCode !== null ? r() : k.once("exit", r))).then(() => result(k, i))));
  };
  return { go, kill: () => procs.forEach((k) => k.kill("SIGKILL")), close: async () => Promise.all(procs.map((k) => stop(k))) };
}

async function visit(round, name, n, cell, prev) {
  const arm = ARMS[name];
  const row = { link: LINK, order: ORDER, run: RUN, round, arm: name, sessions: n, cell, prev, seed: seedOf(LINK, ORDER, RUN, n), page: PAGE_COMMIT,
    trace: TRACE || undefined, at: new Date().toISOString(), needed: n * NEEDED };
  const link = start("python3", [path.join(HERE, "link.py"), "--form", LINK, "--sessions", String(n)], `${T}/link.log`);
  let server, clients, tracer, nginx;
  const samples = [];
  let sampler;
  try {
    const ready = await until(`${T}/link.log`, "READY");
    const [, sns, rns] = ready.match(/server_netns=(\S+) router_netns=(\S+)/);
    row.sysctl = sysctls(sns, arm);
    server = await startServer(arm, sns);
    row.banner = server.banner;
    if (arm.nginx) {
      nginx = await startNginx(arm.nginx, sns);
      row.nginx = { form: nginx.form, version: nginx.version, listen: nginx.listen, send_timeout: nginx.send_timeout };
    }
    if (TRACE) {
      tracer = start("strace", ["-f", "-c", "-o", `${T}/strace`, "-p", String(server.pid)], `${T}/strace.log`);
      await sleep(500);
    }
    clients = arm.client === "nq" ? nativeClients(n) : await browserClients(arm, n, cell);
    const before = { proc: proc(server.pid), cores: perCore(), router: routerCounts(rns), logAt: read(server.log).length };
    const sample = () => samples.push({ t: Date.now(), cores: perCore(), sock: skmem(inNs(sns, "ss -tumnH -a")), fds: proc(server.pid).fds,
      open: placesOpen(arm, cell === "reconnect" ? 2 * n : n, inNs(sns, `ss -tnH state established state close-wait '( sport = :${PORT} )'`), read(server.log).slice(before.logAt)),
      tunnels: nginx ? inNs(sns, `ss -tnH state established state close-wait '( sport = :${TUNNEL_PORT} )'`).split("\n").filter((l) => l.trim()).length : undefined });
    sampler = setInterval(sample, 100);
    const done = clients.go();
    let ended = null;
    if (cell === "killed" || cell.startsWith("vanished")) {
      await sleep(HALF_FILL_MS);
      if (cell.startsWith("vanished")) for (const dev of ["wkr0", "wkr1"]) inNs(rns, `tc qdisc change dev ${dev} root handle 1: netem delay 40ms limit 100000 loss 100%`);
      clients.kill();
      ended = Date.now();
    }
    const sessions = await Promise.race([done, sleep(FILL_LIMIT_MS + 30_000).then(() => null)]);
    const finished = ended ?? Date.now();
    row.clients = sessions ?? "the visit's limit passed";
    row.fill_ms = sessions?.every((s) => s.ms) ? Math.max(...sessions.map((s) => s.ms)) : null;
    row.exact = sessions?.reduce((a, s) => a + (s.exact ?? 0), 0) ?? 0;
    if (clients.browser) row.browser = clients.browser;
    if (!ended) await clients.close();
    const returned = [];
    for (const t0 = Date.now(); Date.now() - t0 < PLACE_WAIT_MS[cell]; await sleep(100)) {
      const open = samples.at(-1)?.open ?? n;
      while (returned.length < n - open) returned.push(Date.now() - finished);
      if (open === 0) break;
    }
    row.places_returned_ms = returned;
    row.places_open_after = samples.at(-1)?.open ?? null;
    if (nginx) {
      const at = (k) => samples.find((s) => s.t >= finished && s[k] === 0)?.t;
      row.nginx.tunnels_open_after = samples.at(-1)?.tunnels ?? null;
      row.nginx.tunnels_closed_ms = at("tunnels") ? at("tunnels") - finished : null;
      row.nginx.ends = tunnelEnds(read(`${T}/nginx.log`));
    }
    clearInterval(sampler);
    sample();
    const after = { proc: proc(server.pid), cores: perCore(), router: routerCounts(rns) };
    row.server = {
      user_ms: (after.proc.user - before.proc.user) * 10, sys_ms: (after.proc.sys - before.proc.sys) * 10,
      hwm_rise_kb: after.proc.hwm_kb - before.proc.rss_kb, rss_after_kb: after.proc.rss_kb,
      voluntary: after.proc.voluntary - before.proc.voluntary, involuntary: after.proc.involuntary - before.proc.involuntary,
      sndbuf_errors: after.proc.sndbuf_errors - before.proc.sndbuf_errors, rcvbuf_errors: after.proc.rcvbuf_errors - before.proc.rcvbuf_errors,
      fds_peak: Math.max(...samples.map((s) => s.fds ?? 0)), places_peak: Math.max(...samples.map((s) => s.open)),
      ends: sessionEnds(read(server.log).slice(before.logAt)),
    };
    row.softirq_ticks = after.cores.map((c, i) => c[6] - before.cores[i][6]);
    const socks = samples.map((s) => s.sock.tcp + s.sock.udp);
    row.kernel_mem = { peak: Math.max(...socks), mean: Math.round(socks.reduce((a, b) => a + b, 0) / socks.length),
      tcp_peak: Math.max(...samples.map((s) => s.sock.tcp)), udp_peak: Math.max(...samples.map((s) => s.sock.udp)) };
    row.link_counts = Object.fromEntries(Object.keys(after.router).map((k) => [k, after.router[k] - before.router[k]]));
    row.saturation = saturation(samples.map((s) => ({ t: s.t, cores: s.cores })));
    row.busy = busy(before.cores, after.cores);
    if (tracer) {
      await stop(tracer, "SIGINT");
      row.syscalls = Object.fromEntries([...read(`${T}/strace`).matchAll(/^\s*[\d.]+\s+[\d.]+\s+\d+\s+(\d+)\s+(?:\d+\s+)?(\w+)$/gm)]
        .filter((m) => m[2] !== "total").map((m) => [m[2], Number(m[1])]));
    }
  } catch (e) {
    row.crash = String(e?.message ?? e);
    if (row.crash.startsWith("STOP:")) throw e;
  } finally {
    clearInterval(sampler);
    await clients?.close();
    if (nginx) await stop(nginx.k, "SIGKILL");
    if (server) await stop(server.k);
    await stop(link);
  }
  return row;
}

/** The pilot's flood (amendment A2), TCP then UDP, from the server's namespace at N × 20 Mbit/s. */
async function flood(n) {
  const out = {};
  for (const proto of ["tcp", "udp"]) {
    const link = start("python3", [path.join(HERE, "link.py"), "--form", LINK, "--sessions", String(n)], `${T}/link.log`);
    try {
      const [, sns] = (await until(`${T}/link.log`, "READY")).match(/server_netns=(\S+)/);
      const before = perCore();
      const sink = start("python3", [path.join(HERE, "flood.py"), "sink", "--proto", proto, "--sessions", String(n)], `${T}/sink.log`);
      await sleep(500);
      const send = start("nsenter", [`--net=${sns}`, "taskset", "-c", "0", "python3", path.join(HERE, "flood.py"), "send", "--proto", proto,
        "--sessions", String(n), "--to", "10.77.0.1"], `${T}/send.log`);
      await Promise.all([sink, send].map((k) => new Promise((r) => (k.exitCode !== null ? r() : k.once("exit", r)))));
      out[proto] = { ...JSON.parse(read(`${T}/sink.log`).trim().split("\n").at(-1) || "{}"), busy: busy(before, perCore()) };
    } finally {
      await stop(link);
    }
  }
  return out;
}

fs.mkdirSync(path.dirname(OUT), { recursive: true });
console.log(`${LINK} ${ORDER} run ${RUN}: N ${NS.join(",")}, ${ROUNDS} round(s) of ${NAMES.join(" ")}; rows to ${path.relative(ROOT, OUT)}`);
let stopped = null;
outer: for (const n of NS) {
  if (ORDER === "pilot") {
    const row = { link: LINK, order: "pilot", run: RUN, sessions: n, flood: await flood(n), at: new Date().toISOString() };
    fs.appendFileSync(OUT, JSON.stringify(row) + "\n");
    console.log(`flood N ${n}: tcp ${row.flood.tcp.carried_mbps} udp ${row.flood.udp.carried_mbps} of ${n * 20} Mbit/s`);
  }
  for (const cell of PLAN.cells) {
    const names = NAMES.filter((a) => !PLAN.only?.[cell] || PLAN.only[cell].includes(a));
    for (let round = 0; round < ROUNDS; round++) {
      let prev = null;
      for (const name of order(names, round + seedOf(LINK, ORDER, RUN, n))) {
        let row;
        try {
          row = await visit(round, name, n, cell, prev);
        } catch (e) {
          stopped = String(e?.message ?? e);
          break outer;
        }
        fs.appendFileSync(OUT, JSON.stringify(row) + "\n");
        const mb = row.needed / 1e6;
        console.log(`N ${n} ${cell} r${round} ${name.padEnd(10)} fill ${row.fill_ms} ms exact ${row.exact}/${n * digests.length}` +
          ` cpu ${(((row.server?.user_ms ?? 0) + (row.server?.sys_ms ?? 0)) / mb).toFixed(2)} ms/MB kmem ${row.kernel_mem?.peak}` +
          ` sent/needed ${((row.link_counts?.from_server_bytes ?? 0) / row.needed).toFixed(3)} places ${row.places_open_after}` +
          `${row.saturation?.saturated ? ` SATURATED ${row.saturation.by}` : ""}${row.crash ? ` CRASH ${row.crash}` : ""}`);
        prev = name;
      }
    }
  }
}
await stop(pageServer);
if (stopped) {
  console.log(`STOPPED: ${stopped}`);
  process.exit(3);
}
