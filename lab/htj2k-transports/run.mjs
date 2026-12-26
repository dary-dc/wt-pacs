/**
 * The run of exact-frames-under-loss.md §8 on one form: the relay's TUN plane in a user and network namespace of its
 * own, a relay and a server a visit, a fresh browser a visit, the five arms in a Williams order, each round's plain
 * visits then its jump visits. Rows go to `--out` as they land. lab/htj2k-transports/README.md
 *
 *   node lab/htj2k-transports/run.mjs --form b3-150 [--run 1] [--rounds 10] [--pilot] [--timeouts FILE] [--limit-ms MS]
 *     [--mutate cubic|ge-r-100|one-direction-log|no-force-quic|await-restored|digest|ask-after-fill] [--arms A,B]
 *     [--kinds plain,jump] [--series DIR] [--server PATH] [--native PATH] [--chrome PATH] [--page COMMIT] [--idle-ms 10000] [--out FILE]
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync, spawn, spawnSync } from "node:child_process";
import { createRequire } from "node:module";
import { order } from "../order.mjs";
import { FILL, FORMS, JUMP_TO, busiest, dropRuns, failedVisit, judge, metrics, pooledLoss, relayArgs, seedOf, sentBytes, tally, uncaught } from "./checks.mjs";
import { ccSummary, pathTotals, reportFrames, serverCpuMs, tcpCounts } from "./server-counts.mjs";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const HERE = path.join(ROOT, "lab/htj2k-transports");
const argv = process.argv.slice(2);
const arg = (k, d) => (argv.includes(k) ? argv[argv.indexOf(k) + 1] : d);

if (!process.env.HTJ2K_TRANSPORTS_NS) {
  const r = spawnSync("unshare", ["-rn", process.execPath, ...process.argv.slice(1)], { stdio: "inherit", env: { ...process.env, HTJ2K_TRANSPORTS_NS: "1" } });
  process.exit(r.status ?? 1);
}

/** Each mutant, the check it must fire and the visits that show it (§8 Checks). */
const MUTANTS = {
  cubic: { check: "check 1: the server's sockets ran cubic", arms: ["WS", "H2"], kinds: ["plain"] },
  "ge-r-100": { check: "check 2", arms: ["WT"], kinds: ["plain"] },
  "one-direction-log": { check: "check 2", arms: ["WT"], kinds: ["plain"] },
  "no-force-quic": { check: "check 3", arms: ["H3"], kinds: ["plain"] },
  "await-restored": { check: "check 4", arms: ["H2", "H3"], kinds: ["jump"] },
  digest: { check: "check 5", arms: ["WT"], kinds: ["plain"] },
  "ask-after-fill": { check: "check 4", arms: ["NH2", "NH3"], kinds: ["jump"] },
};
const FORM = arg("--form");
const MUTATE = arg("--mutate", "");
const PILOT = argv.includes("--pilot") || Boolean(MUTATE);
const RUN = arg("--run", MUTATE ? `mutant-${MUTATE}` : PILOT ? "pilot" : "1");
const ROUNDS = Number(arg("--rounds", PILOT ? 2 : 10));
const SERIES = path.resolve(arg("--series", path.join(HERE, ".series")));
const SERVER = arg("--server", path.join(ROOT, "target/release/series-server"));
const NATIVE = arg("--native", path.join(ROOT, "target/release/native-arms"));
const IDLE_MS = Number(arg("--idle-ms", 10_000));
const PAGE_COMMIT = arg("--page", "97962bda9");
const OUT = path.resolve(arg("--out", path.join(HERE, `rows/${FORM}-${RUN}.jsonl`)));
if (!FORMS[FORM]) throw new Error(`--form ${FORM}: one of ${Object.keys(FORMS).join(" ")}`);
if (MUTATE && !MUTANTS[MUTATE]) throw new Error(`--mutate ${MUTATE}: one of ${Object.keys(MUTANTS).join(" ")}`);
const TIMEOUTS = arg("--timeouts") ? JSON.parse(fs.readFileSync(arg("--timeouts"), "utf8"))[FORM] : null;
if (!PILOT && !TIMEOUTS) throw new Error("a counted run takes its visit timeouts from the pilot: --timeouts FILE (§8 Rounds)");
const limitOf = (kind) => TIMEOUTS?.[kind] ?? Number(arg("--limit-ms", 180_000));

const SERVER_IP = "10.77.0.2";
const [WT_PORT, GET_PORT, H2_PORT, PAGE_PORT] = [4433, 4434, 8443, 8765];
const INDEX = `http://127.0.0.1:${PAGE_PORT}/lab/htj2k-transports/dist/series.index.json`;
const fetchUrl = (port) => `https://${SERVER_IP}:${port}/series.bin?index=${encodeURIComponent(INDEX)}${MUTATE === "await-restored" ? "&mutate=await-restored" : ""}`;
/** §5. `quic`: the banner lines that must read bbr; `tcp`: the server's sockets must; `proto`: every fetch's protocol; `aborts`: a jump aborts the fill (check 4). */
const WT = { transport: "/client/transport/ts/dist/session.js", url: `https://${SERVER_IP}:${WT_PORT}/`, quic: ["transport"] };
const NQ = { native: "quic", url: WT.url, quic: ["transport"], proto: "wt-pacs/1", serverArgs: ["--raw-quic"] };
const ARMS = {
  WT,
  "WT'": WT,
  WS: { transport: "/client/transport/ts/dist/ws-session.js", url: WT.url, tcp: true, ws: true },
  H2: { transport: "/lab/htj2k-transports/dist/fetch-session.js", url: fetchUrl(H2_PORT), tcp: true, proto: "h2", aborts: true, nginx: true },
  H3: { transport: "/lab/htj2k-transports/dist/fetch-session.js", url: fetchUrl(GET_PORT), quic: ["transport", "lab_get"], proto: "h3", aborts: true,
    switches: MUTATE === "no-force-quic" ? [] : [`--origin-to-force-quic-on=${SERVER_IP}:${GET_PORT}`] },
  // docs/transport/evidence/sent-bytes.md §4: WT with one server setting changed each.
  "WT-window": { ...WT, serverArgs: ["--send-window-bytes", "625000"] },
  "WT-bound": { ...WT, serverArgs: ["--congestion", "bbr-bound"], cc: "bbr-bound" },
  "WT-burst": { ...WT, serverArgs: ["--segmentation-offload", "false"] },
  // docs/transport/evidence/native-transport-arms.md §5: a native client of each protocol, `lab/native-arms`, no browser.
  NQ: NQ,
  "NQ'": NQ,
  NQS: { ...NQ, native: "quic-stop", aborts: true },
  NH3: { native: "h3", url: `https://${SERVER_IP}:${GET_PORT}/series.bin`, quic: ["transport", "lab_get"], proto: "h3", aborts: true },
  NH2: { native: "h2", url: `https://${SERVER_IP}:${H2_PORT}/series.bin`, tcp: true, proto: "h2", aborts: true, nginx: true },
  NWS: { native: "ws", url: `wss://${SERVER_IP}:${WT_PORT}/`, tcp: true, ws: true, proto: "websocket" },
};
const NAMES = (arg("--arms") ?? MUTANTS[MUTATE]?.arms.join(",") ?? "WT,WT',WS,H2,H3").split(",");
const KINDS = (arg("--kinds") ?? MUTANTS[MUTATE]?.kinds.join(",") ?? "plain,jump").split(",");

const T = fs.mkdtempSync(path.join(os.tmpdir(), "htj2k-transports-"));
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
  return { busy: v[0] + v[1] + v[2] + v[5] + v[6] + v[7], total: v.reduce((a, b) => a + b, 0) };
});
const median = (v) => [...v].sort((a, b) => a - b)[(v.length - 1) >> 1];

// The relay on core 0, the servers on 1, this driver and so the page server and the browser on 2-3.
sh(`taskset -a -p -c 2,3 ${process.pid} >/dev/null; ip link set lo up`);
const meta = JSON.parse(fs.readFileSync(path.join(SERIES, "metadata.json"), "utf8"));
const digests = [...meta.digests.frames];
const ranges = JSON.parse(fs.readFileSync(path.join(SERIES, "series.index.json"), "utf8")).ranges;
if (MUTATE === "digest") digests[0] = digests[0].replace(/^./, (c) => (c === "0" ? "1" : "0"));
fs.mkdirSync(path.join(HERE, "dist"), { recursive: true });
fs.copyFileSync(path.join(SERIES, "series.index.json"), path.join(HERE, "dist/series.index.json"));
sh(`openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout ${T}/key.pem -out ${T}/cert.pem \
  -days 10 -nodes -subj '/CN=localhost' -addext 'subjectAltName=IP:${SERVER_IP}' 2>/dev/null`);
const spki = sh(`openssl x509 -in ${T}/cert.pem -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64`);
const certHash = sh(`openssl x509 -in ${T}/cert.pem -outform DER | openssl dgst -sha256 -hex | sed 's/.* //'`);
const nginxVersion = sh(`bash ${HERE}/nginx.sh fetch 2>&1 | grep -m1 'nginx version'`);
const pageServer = start("python3", ["server/dev-server.py", "--port", String(PAGE_PORT)], `${T}/page.log`);
await sleep(500);
const { chromium } = createRequire(import.meta.url)("playwright");
const CHROME = arg("--chrome");

/** §5: written in the server's namespace before its servers start and read back; refused, the run stops. The mutant `cubic` leaves the kernel's default. */
function tcpSettings(netns) {
  const settings = { tcp_congestion_control: "bbr", tcp_notsent_lowat: "16384" };
  const read = {};
  for (const [k, v] of Object.entries(settings)) {
    const write = MUTATE === "cubic" && k === "tcp_congestion_control" ? "" : `echo ${v} > /proc/sys/net/ipv4/${k} && `;
    const r = spawnSync("nsenter", [`--net=${netns}`, "sh", "-c", `${write}cat /proc/sys/net/ipv4/${k}`]);
    read[k] = r.stdout.toString().trim();
    if (write && read[k] !== v) throw new Error(`STOP: the server's namespace refused ${k}=${v} (read ${read[k] || r.stderr.toString().trim()}): the TCP arms are not run on another setting (§5)`);
  }
  return read;
}

async function startServer(arm, netns) {
  if (arm.nginx) {
    const k = start("nsenter", [`--net=${netns}`, "taskset", "-c", "1", "bash", `${HERE}/nginx.sh`, "run"], `${T}/server.log`,
      { PORT: String(H2_PORT), CERT: `${T}/cert.pem`, KEY: `${T}/key.pem`, SERIES, RUN: `${T}/nginx` });
    for (let n = 0; spawnSync("nsenter", [`--net=${netns}`, "bash", "-c", `exec 3<>/dev/tcp/127.0.0.1/${H2_PORT}`]).status; n++) {
      if (n > 100) throw new Error(`nginx never listened: ${fs.readFileSync(`${T}/server.log`, "utf8").slice(-400)}`);
      await sleep(50);
    }
    return { k, banner: nginxVersion };
  }
  const k = start("nsenter", [`--net=${netns}`, "taskset", "-c", "1", SERVER, "--series", path.join(SERIES, "series.sbnd"),
    "--cert-pem", `${T}/cert.pem`, "--key-pem", `${T}/key.pem`, "--port", String(WT_PORT), "--bind", SERVER_IP, "--websocket",
    "--allow-origin", `http://127.0.0.1:${PAGE_PORT}`, "--lab-get-port", String(GET_PORT), "--lab-get-file", path.join(SERIES, "series.bin"),
    ...(arm.serverArgs ?? [])],
  `${T}/server.log`, { WTPACS_PATH_TELEMETRY: "1", WTPACS_PATH_TELEMETRY_PATH: `${T}/path.jsonl`, WTPACS_CC_TRACE: `${T}/cc.jsonl`,
    WTPACS_TELEMETRY: "1", WTPACS_TELEMETRY_PATH: `${T}/report.json` });
  await until(`${T}/server.log`, "telemetry=");
  return { k, banner: fs.readFileSync(`${T}/server.log`, "utf8").split("\n").filter((l) => /^[a-z_]+=/.test(l)).join("\n") };
}

/** The page's `visit` and `check` in one, from a native client (lab/native-arms), which holds its connection until `client.stdin` ends. */
function nativeVisit(arm, kind, limitMs) {
  const args = ["--arm", arm.native, "--url", arm.url, "--cert-sha256", certHash, "--series", SERIES, "--kind", kind, "--limit-ms", String(limitMs)];
  if (MUTATE === "digest" || MUTATE === "ask-after-fill") args.push("--mutate", MUTATE);
  const client = spawn(NATIVE, args, { cwd: ROOT, stdio: ["pipe", "pipe", "pipe"] });
  kids.add(client);
  let out = "", err = "";
  client.stderr.on("data", (d) => (err = (err + d).slice(-400)));
  return new Promise((resolve, reject) => {
    client.stdout.on("data", (d) => {
      out += d;
      if (out.includes("\n")) resolve({ ...JSON.parse(out.split("\n")[0]), client });
    });
    client.once("exit", (code) => reject(new Error(`native-arms exited ${code} before its row: ${err}`)));
  });
}

async function visit(round, name, kind, prev) {
  const arm = ARMS[name];
  const seed = seedOf(FORM, RUN, round, name, kind);
  const row = { form: FORM, run: RUN, round, arm: name, kind, prev, seed, pilot: PILOT, mutate: MUTATE || undefined, page: PAGE_COMMIT, at: new Date().toISOString() };
  for (const f of ["path.jsonl", "cc.jsonl", "report.json", "drops.log"]) fs.rmSync(`${T}/${f}`, { force: true });
  const link = FORMS[FORM].kernel ? ["lab/sent-bytes/kernel_link.py"] : ["lab/scripts/link_impair.py", "--seed", String(seed), "--drop-log", `${T}/drops.log`];
  const relay = start("taskset", ["-c", "0", "python3", ...link, ...relayArgs(FORM, MUTATE)], `${T}/relay.log`);
  let server, browser;
  let closing = false;
  try {
    const netns = (await until(`${T}/relay.log`, "READY")).match(/server_netns=(\S+)/)[1];
    row.tcpSettings = tcpSettings(netns);
    server = await startServer(arm, netns);
    row.banner = server.banner;
    let page;
    if (arm.native) row.client = `native-arms --arm ${arm.native}`;
    else {
      const switches = [`--ignore-certificate-errors-spki-list=${spki}`, "--enable-quic", ...(arm.switches ?? [])];
      browser = await chromium.launch({ headless: true, executablePath: CHROME, args: switches });
      browser.on("disconnected", () => closing || (row.crash ??= "the browser disconnected"));
      Object.assign(row, { browser: browser.version(), switches });
      page = await browser.newPage();
      page.on("crash", () => (row.crash ??= "the page crashed"));
      page.on("pageerror", (e) => (row.pageErrors ??= []).push(String(e?.message ?? e)));
      if (process.env.DEBUG_CONSOLE) page.on("console", (m) => console.error("console:", m.text()));
      await page.goto(`http://127.0.0.1:${PAGE_PORT}/lab/htj2k-transports/page.html`);
      await page.waitForFunction(() => globalThis.__ready);
    }
    const limitMs = limitOf(kind);
    const samples = [cores()];
    const sampler = setInterval(() => samples.push(cores()), 1000);
    let guard;
    const r = await Promise.race([
      arm.native ? nativeVisit(arm, kind, limitMs) : page.evaluate((a) => globalThis.visit(a), { transport: arm.transport, url: arm.url, hash: certHash, kind, limitMs }),
      new Promise((_, reject) => (guard = setTimeout(() => reject(new Error("the page never returned")), limitMs + 60_000))),
    ]).finally(() => clearTimeout(guard));
    clearInterval(sampler);
    samples.push(cores());
    const each = samples.slice(1).map((s, k) => busiest(samples[k], s));
    row.busiestCore = { visit: busiest(samples[0], samples.at(-1)), median: median(each), max: Math.max(...each) };
    if (arm.tcp) {
      const ss = sh(`nsenter --net=${netns} ss -tin state established '( sport = :${WT_PORT} or sport = :${H2_PORT} )' || true`);
      row.tcp = tcpCounts(ss);
      row.tcpCongestion = [...new Set([...ss.matchAll(/(\S+) wscale:/g)].map((m) => m[1]))];
      if (arm.ws) row.upgrade = new RegExp(`${SERVER_IP}:${WT_PORT}\\s`).test(ss) ? "websocket" : null;
      if (r.timedOut) row.ss = ss;
    }
    const at = (t) => (t === null || t === undefined ? t : t - r.dial);
    Object.assign(row, { timedOut: r.timedOut || undefined, limitMs, dial: r.dial, askAt: at(r.askAt), end: at(r.end),
      lastByte: Object.fromEntries(Object.entries(r.lastByte).map(([i, t]) => [i, at(t)])), failures: r.failures,
      error: r.error ?? undefined });
    row.failed = failedVisit(row) ?? undefined;
    if (row.failed) Object.assign(row, { timedOut: true, end: limitMs });
    Object.assign(row, metrics({ ...row, dial: 0 }));
    if (arm.native) row.clientCpuMs = r.cpuMs;
    const checked = arm.native ? r : await page.evaluate((d) => globalThis.check(d), digests);
    row.exact = checked.exact ?? {};
    row.protocols = checked.protocols;
    if (checked.error) row.checkError = checked.error;
    if (r.timedOut) row.serverLog = sh(`tail -c 2000 ${T}/server.log; tail -c 2000 ${T}/nginx/error.log 2>/dev/null || true`);
    for (const [k, what] of [[relay, "the relay"], [server.k, "the server"]]) if (k.exitCode !== null || k.signalCode !== null) row.crash ??= `${what} exited`;
  } catch (e) {
    row.crash ??= String(e?.message ?? e);
    if (row.crash.startsWith("STOP:")) throw e;
  } finally {
    closing = true;
    await browser?.close().catch(() => {});
    for (const k of [...kids].filter((k) => k.spawnfile === NATIVE)) (k.stdin.end(), await stop(k));
    if (server) {
      if (arm.quic) await until(`${T}/path.jsonl`, '"closed":true', 5_000).catch(() => (row.server = { noClosingRow: true }));
      row.server = { ...row.server, cpuMs: serverCpuMs(server.k.pid) };
      if (row.clientCpuMs !== undefined && row.kind === "plain") row.CPU = row.clientCpuMs + row.server.cpuMs;
      await stop(server.k);
      Object.assign(row.server, pathTotals(`${T}/path.jsonl`), { frames: reportFrames(`${T}/report.json`) }, { cc: ccSummary(`${T}/cc.jsonl`) });
    }
    await stop(relay);
  }
  const relayLog = fs.readFileSync(`${T}/relay.log`, "utf8");
  let drops = fs.existsSync(`${T}/drops.log`) ? fs.readFileSync(`${T}/drops.log`, "utf8") : "";
  if (MUTATE === "one-direction-log") drops = drops.split("\n").filter((l) => !l.includes(" client->server ")).join("\n");
  row.relay = { args: relayArgs(FORM, MUTATE), kernel: FORMS[FORM].kernel, ...tally(relayLog), log: dropRuns(drops) };
  row.kernel = os.release().split("-")[0];
  row.sent = sentBytes(row, ranges);
  if (row.sent.ratio !== undefined) row[row.kind === "plain" ? "B" : "BJ"] = row.sent.ratio;
  return row;
}

fs.mkdirSync(path.dirname(OUT), { recursive: true });
console.log(`${FORM} run ${RUN}: ${ROUNDS} round(s) of ${NAMES.join(" ")}, ${KINDS.join(" then ")}; rows to ${path.relative(ROOT, OUT)}`);
const rows = [];
let stopped = null;
let first = true;
outer: for (let round = 0; round < ROUNDS; round++) {
  for (const kind of KINDS) {
    let prev = null;
    for (const name of order(NAMES, round)) {
      if (!first) await sleep(IDLE_MS);
      first = false;
      let row;
      try {
        row = await visit(round, name, kind, prev);
      } catch (e) {
        stopped = String(e?.message ?? e);
        break outer;
      }
      stopped = judge(row, ARMS[name]);
      if (stopped) row.stop = stopped;
      rows.push(row);
      fs.appendFileSync(OUT, JSON.stringify(row) + "\n");
      const m = kind === "plain" ? `F ${row.F?.toFixed(0)} G ${row.G?.toFixed(0)}` : `J ${row.J?.toFixed(0)} JF ${row.JF?.toFixed(0)}`;
      console.log(`r${round} ${kind.padEnd(5)} ${name.padEnd(3)} ${m} ms F0 ${row.F0?.toFixed(0)} wall ${row.end?.toFixed(0)}` +
        ` core ${row.busiestCore?.visit?.toFixed(2)}/${row.busiestCore?.max?.toFixed(2)} ${row.protocols?.join(",") ?? ""}${row.tcpCongestion ? ` ${row.tcpCongestion}` : ""}` +
        `${row.timedOut ? "  TIMEOUT" : ""}${row.void ? `  VOID ${row.void.join("; ")}` : ""}`);
      if (stopped && !MUTATE) break outer;
      prev = name;
    }
  }
}
await stop(pageServer);

const loss = pooledLoss(FORM, rows);
console.log(`check 2, pooled over ${rows.length} visits: ${JSON.stringify(loss)}`);
if (PILOT && loss.fails.length) stopped ??= `check 2: ${loss.fails.join("; ")}`;
if (PILOT && RUN === "pilot") {
  const limits = Object.fromEntries(KINDS.map((kind) => {
    const by = NAMES.map((a) => rows.filter((r) => r.arm === a && r.kind === kind && !r.void).map((r) => r.end));
    return [kind, Math.round(3 * Math.max(...by.filter((v) => v.length).map(median)))];
  }));
  fs.writeFileSync(OUT.replace(/\.jsonl$/, ".timeouts.json"), JSON.stringify({ [FORM]: limits }, null, 1) + "\n");
  console.log(`visit timeouts, 3x the slowest arm's pilot median: ${JSON.stringify(limits)}`);
}
if (MUTATE) {
  const { check } = MUTANTS[MUTATE];
  const pooled = Object.fromEntries(NAMES.map((a) => [a, pooledLoss(FORM, rows.filter((r) => r.arm === a)).fails.map((f) => `check 2: ${f}`)]));
  const missed = uncaught(check, NAMES, rows, pooled);
  console.log(`MUTANT ${MUTATE}: ${missed.length ? `NOT CAUGHT on ${missed.join(",")} by` : `FIRED on ${NAMES.join(",")}:`} ${check}`);
  process.exit(missed.length ? 1 : 0);
}
if (stopped) {
  console.log(`STOPPED: ${stopped}`);
  process.exit(3);
}
