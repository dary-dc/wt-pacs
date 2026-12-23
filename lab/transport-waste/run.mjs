// The transport's counts over one reading session, WT and WS interleaved: docs/transport/evidence/transport-waste.md §4.
//   ROUNDS=6 SERIES=exact,view [ARMS=WT,WS,L-on,L-off TRACED=WT,WS] OUT=lab/transport-waste/rows/counted.jsonl NODE_PATH=$(npm root -g) node lab/transport-waste/run.mjs
// Needs target/release/{series-server,pack-series}, the TS bundles (client/transport/ts/build.sh) and strace.
import { execFileSync, spawn } from "node:child_process";
import { appendFileSync, mkdtempSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { order } from "../order.mjs";

const ROOT = path.resolve(import.meta.dirname, "../..");
const env = process.env;
const TRACE = env.TRACE === "1";
const ROUNDS = Number(env.ROUNDS || 6);
const OUT = env.OUT || path.join(ROOT, "lab/transport-waste/rows/counted.jsonl");
const T = mkdtempSync(path.join(tmpdir(), "transport-waste-"));
const children = [];
process.on("exit", () => children.forEach((c) => c.exitCode === null && c.kill("SIGKILL")));

execFileSync(path.join(ROOT, "lab/transport-waste/series.sh"), [T]);
execFileSync("bash", ["-c", `source client/contract/browser_env.sh && make_test_cert ${T} && echo "$CERT_HASH" > ${T}/hash`], { cwd: ROOT });
const certHash = readFileSync(`${T}/hash`, "utf8").trim();
const spki = execFileSync("bash", ["-c", `openssl x509 -in ${T}/cert.pem -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64`]).toString().trim();
const commit = execFileSync("git", ["rev-parse", "--short", "HEAD"], { cwd: ROOT }).toString().trim();

const until = (child, re, what) =>
  new Promise((resolve, reject) => {
    let out = "";
    const on = (d) => (out += d) && re.test(out) && resolve(out.match(re));
    child.stdout?.on("data", on);
    child.stderr?.on("data", on);
    child.once("exit", (c) => reject(new Error(`${what} exited ${c}: ${out}`)));
  });

/** One server per series and build, logging its `session path` line, which carries datagrams and sendmsg per session. */
async function serve(series, bin, args) {
  const port = 20000 + ((Math.random() * 25000) | 0);
  const log = `${T}/${series}.${port}.server.log`;
  // TRACE=1: the lab build's telemetry (per-frame rows, the path every 50 ms) and its debug lines, per server.
  const telemetry = TRACE && {
    WTPACS_TELEMETRY: "1", WTPACS_TELEMETRY_PATH: `${T}/${port}.telemetry.json`,
    WTPACS_PATH_TELEMETRY: "1", WTPACS_PATH_TELEMETRY_MS: "50", WTPACS_PATH_TELEMETRY_PATH: `${T}/${port}.path.jsonl`,
  };
  const server = spawn("bash", ["-c", `exec ${bin} ${args} --port ${port} --bind 127.0.0.1 --series ${T}/${series}.sbnd --cert-pem ${T}/cert.pem --key-pem ${T}/key.pem --websocket > ${log} 2>&1`], {
    env: { ...env, ...telemetry, RUST_LOG: TRACE ? "series_server::transport::link=debug" : "series_server=info", NO_COLOR: "1" },
  });
  const exited = new Promise((r) => server.once("exit", r));
  children.push(server);
  for (let i = 0; i < 100 && !/transport=/m.test(safeRead(log)); i++) await new Promise((r) => setTimeout(r, 100));
  // RELAY: the UDP plane through lab/scripts/link_impair.py with these arguments (amendment 4).
  let dial = port, relay = null;
  if (env.RELAY) {
    dial = port + 1;
    relay = spawn("python3", [`${ROOT}/lab/scripts/link_impair.py`, "--udp", `${dial}:${port}`, "--control-port", String(port + 2), ...env.RELAY.split(" ")]);
    children.push(relay);
    await until(relay, /READY/, "the relay");
  }
  writeFileSync(`${T}/${port}.transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${dial}/`, cert_sha256: certHash }));
  const host = spawn("python3", [`${ROOT}/server/dev-server.py`, "--port", "0", "--metadata", `${T}/${series}.metadata.json`, "--transport", `${T}/${port}.transport.json`]);
  children.push(host);
  const [, staticPort] = await until(host, /port=(\d+)/, "the static host");
  return { pid: server.pid, port, log, exited, base: `http://127.0.0.1:${staticPort}`, banner: safeRead(log).match(/transport=.*/)?.[0], stop: () => [server, host, relay].forEach((c) => c?.kill()) };
}

/** After the server has exited: its frame rows, its path samples and its `ask written` lines, for one fresh visit. */
function harvest(server) {
  const lines = (f) => safeRead(f).split("\n").filter(Boolean).map((l) => JSON.parse(l));
  const report = JSON.parse(safeRead(`${T}/${server.port}.telemetry.json`) || "{}");
  const frames = (report.server_frames ?? []).map((r) => [r.frame_index, r.t_serve_us, r.read_us, r.write_us]);
  const path = lines(`${T}/${server.port}.path.jsonl`)
    .map((r) => [r.unix_ms, r.cwnd, r.rtt_us, r.lost_packets, r.sent_packets, r.closed, r.sent_bytes, r.lost_bytes]);
  const asks = safeRead(server.log).split("\n").filter((l) => l.includes("ask written")).map((l) => [
    Date.parse(l.split(/\s+/)[0]), Number(l.match(/frame=(\d+)/)[1]), Number(l.match(/cwnd=(\d+)/)[1]), Number(l.match(/rtt_us=(\d+)/)[1]),
  ]);
  return { frames, path_samples: path, asks_written: asks };
}

const safeRead = (f) => {
  try {
    return readFileSync(f, "utf8");
  } catch {
    return "";
  }
};

/** utime + stime in clock ticks (USER_HZ 100), the live threads' time on CPU (ns), the host's UDP datagrams received, every thread's voluntary and involuntary switches, the peak RSS since reset. */
function proc(pid) {
  const stat = readFileSync(`/proc/${pid}/stat`, "utf8").split(") ")[1].split(" ");
  let voluntary = 0, involuntary = 0, run_ns = 0;
  for (const tid of readdirSync(`/proc/${pid}/task`)) {
    run_ns += Number(safeRead(`/proc/${pid}/task/${tid}/schedstat`).split(" ")[0] || 0);
    const s = safeRead(`/proc/${pid}/task/${tid}/status`);
    voluntary += Number(s.match(/^voluntary_ctxt_switches:\s+(\d+)/m)?.[1] ?? 0);
    involuntary += Number(s.match(/^nonvoluntary_ctxt_switches:\s+(\d+)/m)?.[1] ?? 0);
  }
  const status = readFileSync(`/proc/${pid}/status`, "utf8");
  const kb = (k) => Number(status.match(new RegExp(`^${k}:\\s+(\\d+)`, "m"))[1]);
  const udp = readFileSync("/proc/net/snmp", "utf8").split("\n").filter((l) => l.startsWith("Udp:"));
  const in_datagrams = Number(udp[1].split(/\s+/)[udp[0].split(/\s+/).indexOf("InDatagrams")]);
  return { ticks: Number(stat[11]) + Number(stat[12]), user_ticks: Number(stat[11]), run_ns, in_datagrams, voluntary, involuntary, hwm_kb: kb("VmHWM"), rss_kb: kb("VmRSS") };
}

/** strace's summary table, attached to every thread for the visit only: name → calls. */
async function traced(pid, visit) {
  const file = `${T}/strace.${Date.now()}`;
  const tids = readdirSync(`/proc/${pid}/task`).flatMap((t) => ["-p", t]);
  const st = spawn("strace", ["-f", "-c", "-o", file, ...tids], { stdio: ["ignore", "ignore", "pipe"] });
  children.push(st);
  await until(st, /Process \d+ attached/, "strace");
  await new Promise((r) => setTimeout(r, 300));
  const row = await visit();
  st.kill("SIGINT");
  await new Promise((r) => st.once("exit", r));
  const calls = {};
  for (const line of readFileSync(file, "utf8").split("\n")) {
    const m = line.trim().match(/^[\d.]+\s+[\d.]+\s+\d+\s+(\d+)\s+(?:\d+\s+)?(\w+)$/);
    if (m && m[2] !== "total") calls[m[2]] = Number(m[1]);
  }
  return { ...row, syscalls: calls };
}

const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ args: [`--ignore-certificate-errors-spki-list=${spki}`] });

async function visit(server, arm) {
  const context = await browser.newContext();
  const tab = await context.newPage();
  const logAt = safeRead(server.log).length;
  writeFileSync(`/proc/${server.pid}/clear_refs`, "5");
  const before = proc(server.pid);
  await tab.goto(`${server.base}/lab/transport-waste/session.html?transport=${arm === "WS" ? "ws" : "ts"}${env.IDLE ? `&idle=${env.IDLE}` : ""}${env.FILL_ASKS ? `&fillAsks=${env.FILL_ASKS}` : ""}${TRACE ? "&trace=1" : ""}`);
  await tab.waitForFunction(() => globalThis.__session, null, { timeout: Number(env.VISIT_TIMEOUT_S || 180) * 1000 });
  const session = await tab.evaluate(() => globalThis.__session);
  await context.close();
  await new Promise((r) => setTimeout(r, 500));
  const after = proc(server.pid);
  const path_ = safeRead(server.log).slice(logAt).split("\n").find((l) => l.includes("session path")) ?? null;
  const field = (k) => (path_ ? Number(path_.match(new RegExp(`\\b${k}=(\\d+)`))?.[1]) : null);
  return {
    session,
    cpu_ticks: after.ticks - before.ticks,
    user_ticks: after.user_ticks - before.user_ticks,
    run_ns: after.run_ns - before.run_ns,
    // Every UDP datagram delivered on the host: the browser's receipt of the server's, and the server's of the browser's.
    udp_in: after.in_datagrams - before.in_datagrams,
    voluntary: after.voluntary - before.voluntary,
    involuntary: after.involuntary - before.involuntary,
    hwm_rise_kb: after.hwm_kb - before.rss_kb,
    path: path_ && { mtu: field("mtu"), rtt_us: field("rtt_us"), cwnd: field("cwnd"), sent: field("sent"), lost: field("lost"), datagrams_tx: field("datagrams_tx"), sendmsg: field("sendmsg") },
  };
}

// WT and WS: the product's build. L-on and L-off: the lab-levers build (CARGO_TARGET_DIR=target/levers), GSO on and off,
// a cause arm for what a sendmsg costs (amendment 2).
const PRODUCT = `${ROOT}/target/release/series-server`, LEVERS = env.LEVERS_BIN || `${ROOT}/target/levers/release/series-server`;
const BUILDS = {
  WT: [PRODUCT, ""],
  WS: [PRODUCT, ""],
  "L-on": [LEVERS, ""],
  "L-off": [LEVERS, "--segmentation-offload false"],
  "L-cwnd": [LEVERS, "--send-window-follows-cwnd"],
};
// FRESH=1: a server started for each visit, so its peak RSS is that one session's (amendment 4).
const FRESH = env.FRESH === "1";
if (TRACE && !FRESH) throw new Error("TRACE=1 needs FRESH=1: a visit's rows are its server's");
const ARMS = (env.ARMS || "WT,WS").split(",");
const TRACED = (env.TRACED ?? "WT,WS").split(",").filter((a) => ARMS.includes(a));
for (const series of (env.SERIES || "exact,view").split(",")) {
  const servers = {};
  for (const arm of FRESH ? [] : ARMS) {
    const key = BUILDS[arm].join(" ");
    servers[arm] = servers[Object.keys(servers).find((a) => BUILDS[a].join(" ") === key)] ?? (await serve(series, ...BUILDS[arm]));
  }
  for (let round = 0; round < ROUNDS; round++) {
    const runs = [...order(ARMS, round).map((arm) => ({ arm, mode: "plain" })), ...(TRACED.length ? order(TRACED, round) : []).map((arm) => ({ arm, mode: "traced" }))];
    for (const { arm, mode } of runs) {
      const server = FRESH ? await serve(series, ...BUILDS[arm]) : servers[arm];
      if (FRESH) await new Promise((r) => setTimeout(r, 500));
      const go = () => visit(server, arm);
      let row = mode === "traced" ? await traced(server.pid, go) : await go();
      if (TRACE) {
        server.stop();
        await server.exited;
        row = { ...row, ...harvest(server) };
      }
      const out = { t: new Date().toISOString(), commit, banner: server.banner, series, round, arm, mode, form: env.FORM ?? null, relay: env.RELAY ?? null, ...row };
      appendFileSync(OUT, JSON.stringify(out) + "\n");
      console.log(series, round, arm, mode, JSON.stringify(row.session), "ticks", row.cpu_ticks, "dgrams", row.path?.datagrams_tx ?? "-", "hwm rise kB", row.hwm_rise_kb);
      if (FRESH) server.stop();
    }
  }
  new Set(Object.values(servers)).forEach((s) => s.stop());
}
await browser.close();
process.exit(0);
