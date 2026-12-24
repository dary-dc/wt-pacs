// The view's fill paused while an exact frame is owed: docs/design/exact-behind-fill.md §5, run as written. lab/exact-pauses/README.md
//
//   TREE=tree DIR=demo-series FORMS=LOSS,DEEP18,LTE,CLEAN RUNS=10 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node run.mjs
// TREE's server is built with --features lab-levers and lab/ranked-deep-cause/log.patch; its client carries the lab key `pause`.
// ARMS=REL,PR,C picks arms; C, one connection for both series, needs lab/exact-race/build.sh and TREE_ONE: lab/exact-race/README.md.
// E, the exact frames as entries N..2N−1 of the view's one bundle, needs lab/one-bundle's bundle and TREE built with its log.patch: lab/one-bundle/README.md.
// EF, E from the two files ingest writes (the session's ?exact=, --root): SERVER_BIN_ONE is then a build that still has --exact-from for E.
import { spawn } from "node:child_process";
import dgram from "node:dgram";
import { appendFileSync, existsSync, linkSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const TREE = env.TREE, DIR = env.DIR, ID = env.ID || "dbts_b1-q8-g8";
const FORMS_ASKED = (env.FORMS || "LOSS,DEEP18,LTE,CLEAN").split(",");
const RUNS = Number(env.RUNS || 10), FIRST = Number(env.FIRST || 0);
const OUT = env.OUT || "rows.jsonl";
const RELAY_CPU = env.RELAY_CPU || "3";
const ge = (mean) => { const r = 100 / 3.5, m = mean / 100; return ["--loss-model", "ge", "--ge-p", (m * r / (1 - m)).toFixed(5), "--ge-r", r.toFixed(4)]; };
// lab/read-ahead/run.mjs's forms, as LINK-CEILING and READ-AHEAD-O1 ran them.
const FORMS = {
  CLEAN: ["--delay-ms", "1", "--rate-kbit", "90000", "--queue-pkts", "300"],
  LTE: ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"],
  LOSS: ["--delay-ms", "20", "--rate-kbit", "20000", "--queue-pkts", "200", ...ge(1)],
  DEEP18: ["--delay-ms", "23", "--rate-kbit", "18000", "--queue-ms", "800"],
};
// An arm: the client's `pause` key, and whether the view server's send window follows cwnd (B).
const ARMS = {
  REL: { pause: null, cwnd: false },
  P: { pause: "fill", cwnd: false },
  B: { pause: null, cwnd: true },
  PB: { pause: "fill", cwnd: true },
  PR: { pause: "stop", cwnd: false },
  PK: { pause: "keep", cwnd: false },
  C: { pause: null, cwnd: false, one: true },
  E: { pause: null, cwnd: false, exact: true },
  EF: { pause: null, cwnd: false, exact: true, files: true },
};
const ARMS_ASKED = env.ARMS?.split(",");
// A smoke, never a counted run: the pair's two fetches held this long, to show whether the first picture waits for them.
const HOLD_PAIR_MS = Number(env.HOLD_PAIR_MS ?? 0);
// The press 1 s after frame 0 shown (X), or once wider's keep part runs (XK, READ-AHEAD-O1's K1 times); XJ jumps to the last frame 100 ms after the press.
const K1_MS = { CLEAN: 1700, LTE: 2000, LOSS: 3700, DEEP18: 3600 };
const CELLS = [
  { preset: "nearby", cell: "X", arms: ["REL", "P", "B", "PB", "PR"] },
  { preset: "nearby", cell: "XJ", arms: ["REL", "P", "B", "PB", "PR"] },
  { preset: "wider", cell: "X", arms: ["REL", "P", "B", "PB", "PR", "PK"] },
  { preset: "wider", cell: "XK", arms: ["REL", "P", "B", "PB", "PR", "PK"] },
  { preset: "wider", cell: "XJ", arms: ["REL", "P", "B", "PB", "PR", "PK"] },
].filter((c) => !env.CELLS || env.CELLS.split(",").includes(`${c.preset}:${c.cell}`))
  .map((c) => (ARMS_ASKED ? { ...c, arms: ARMS_ASKED } : c));
const JUMP_AFTER_MS = 100;
// The refill has ended once the view's port forwarded no data packet for this long; a visit waits at most REFILL_CAP_MS.
const QUIET_MS = 2500, REFILL_CAP_MS = 45000;
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { readSession } = await import(path.join(TREE, "lab/ranked-deep-cause/session.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;
const RUN = path.join(TREE, "target/exact-pauses");
mkdirSync(RUN, { recursive: true });
const kids = [];
const run = (cmd, args, cwd, log, extraEnv) => {
  const c = spawn(cmd, args, { cwd, stdio: ["ignore", "pipe", "pipe"], detached: true, env: { ...process.env, ...extraEnv } });
  if (log) { c.stdout.on("data", (d) => appendFileSync(log, d)); c.stderr.on("data", (d) => appendFileSync(log, d)); }
  kids.push(c);
  return c;
};
const stopAll = () => { for (const c of kids) try { process.kill(-c.pid, "SIGKILL"); } catch {} };
process.on("exit", stopAll);
const ready = (c, re) => new Promise((ok, no) => {
  let out = "";
  const read = (d) => { out += d; if (re.test(out)) ok(); };
  c.stdout.on("data", read);
  c.stderr.on("data", read);
  c.once("exit", (code) => no(new Error(`exited ${code}: ${out}`)));
});

const cert = JSON.parse(readFileSync(path.join(TREE, "client/dev-transport.json"))).cert_sha256;
// Under --root the two files' paths, which a server under --series does not read; the page's metadata names the exact
// series by its name there, as ingest names it by its file's stem.
const ROOT = path.join(RUN, "root"), AT = { lossy: [ID, "DBTS/VIEW"], exact: [EXACT, "DBTS/EXAC"] };
const PAGE_META = path.join(RUN, "view.metadata.json");
writeFileSync(PAGE_META, JSON.stringify({ ...meta, exactSeries: "EXAC" }));
mkdirSync(path.join(ROOT, "DBTS"), { recursive: true });
for (const [name, port] of [["lossy", 5433], ["exact", 5434]]) {
  const [id, at] = AT[name];
  if (!existsSync(path.join(ROOT, `${at}.sbnd`))) linkSync(path.join(DIR, `${id}.sbnd`), path.join(ROOT, `${at}.sbnd`));
  writeFileSync(path.join(RUN, `${name}-transport.json`), JSON.stringify({ wt_url: `https://127.0.0.1:${port}/${at}`, cert_sha256: cert }));
}
const certArgs = ["--cert-pem", path.join(TREE, "server/dev-cert/cert.pem"), "--key-pem", path.join(TREE, "server/dev-cert/key.pem")];
// One binary for every arm; B's view server is the same with its send window following cwnd.
const LOG = { lossy: path.join(RUN, "lossy.log"), cwnd: path.join(RUN, "cwnd.log"), exact: path.join(RUN, "exact.log"), entries: path.join(RUN, "entries.log"), files: path.join(RUN, "files.log") };
const PORT = { lossy: 4433, cwnd: 4435, entries: 4437, files: 4438 };
const ONE_ID = env.ONE_ID || `${EXACT}-one`;
const BIN = env.SERVER_BIN ?? path.join(TREE, "target/release/series-server");
const E = ARMS_ASKED?.includes("E") ? [[4437, ["--series", path.join(DIR, `${ONE_ID}.sbnd`)], "entries", ["--exact-from", String(N)], env.SERVER_BIN_ONE ?? BIN]] : [];
const EF = ARMS_ASKED?.includes("EF") ? [[4438, ["--root", ROOT], "files", []]] : [];
const servers = [[4433, ID, "lossy", []], [4435, ID, "cwnd", ["--send-window-follows-cwnd"]], [4434, EXACT, "exact", []], ...E, ...EF].map(([port, id, name, extra, bin = BIN]) =>
  run("taskset", ["-c", "0-2", bin, "--port", String(port), ...(Array.isArray(id) ? id : ["--series", path.join(DIR, `${id}.sbnd`)]), ...certArgs, ...extra],
    TREE, LOG[name], { RUST_LOG: "series_server::transport::link=debug,series_server::transport::server=debug" }));
const exactServers = Object.fromEntries([...E, ...EF].map(([, , name], k) => [name, servers[3 + k]]));
const host = run("taskset", ["-c", "0-2", "python3", "server/dev-server.py", "--port", "8765",
  "--metadata", PAGE_META, "--transport", path.join(RUN, "lossy-transport.json"),
  "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`), "--exact-transport", path.join(RUN, "exact-transport.json")],
  TREE, path.join(RUN, "host.log"));
const ONE = 4436;
const one = ARMS_ASKED?.includes("C") &&
  run("taskset", ["-c", "0-2", path.join(TREE, "target/release/one-session-relay"), "--port", String(ONE), "--congestion", "bbr", "--send-window-bytes", "67108864", ...certArgs], TREE, path.join(RUN, "one.log"));
// C's page from a static host of its own, whose tree serves lab/exact-race's session module: a Playwright route costs the first picture ~0.9 s.
const oneHost = one && (() => {
  for (const [name, query] of [["one", ""], ["one-exact", "?one=exact"]]) {
    writeFileSync(path.join(RUN, `${name}-transport.json`), JSON.stringify({ wt_url: `https://127.0.0.1:5433/${query}`, cert_sha256: cert }));
  }
  return run("taskset", ["-c", "0-2", "python3", "server/dev-server.py", "--port", "8766",
    "--metadata", path.join(DIR, `${ID}.metadata.json`), "--transport", path.join(RUN, "one-transport.json"),
    "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`), "--exact-transport", path.join(RUN, "one-exact-transport.json")],
    env.TREE_ONE, path.join(RUN, "one-host.log"));
})();
await Promise.all([...servers.map((s) => ready(s, /transport=/)), ready(host, /port=87/), ...(one ? [ready(one, /relay port=/), ready(oneHost, /port=87/)] : [])]);

/** CPU seconds (user + system) each process has used: the servers', and C's relay. */
const cpuOf = (c) => { const f = readFileSync(`/proc/${c.pid}/stat`, "utf8").split(") ")[1].split(" "); return (Number(f[11]) + Number(f[12])) / 100; };
const cpu = () => ({ lossy: cpuOf(servers[0]), cwnd: cpuOf(servers[1]), exact: cpuOf(servers[2]), ...Object.fromEntries(Object.entries(exactServers).map(([k, c]) => [k, cpuOf(c)])), ...(one ? { one: cpuOf(one) } : {}) });
/** Server-to-page bytes on the link, each UDP port's last tally summed. */
const linkBytes = (tally) => { const last = {}; for (const m of tally.matchAll(/udp :(\d+) [^\n]* bytes (\d+)/g)) last[m[1]] = Number(m[2]); return Object.values(last).reduce((a, b) => a + b, 0); };

/** The view worker's events as the page hears them, on the page's clock. */
function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, exact: m.exact, have: m.have, total: m.total, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

/** The relay's tally on asking, and the view port's last data packet in it (wall clock, ms). */
async function lastFull(relayOut, ctrl) {
  const before = relayOut().length;
  const sock = dgram.createSocket("udp4");
  await new Promise((ok) => sock.send("stats", ctrl, "127.0.0.1", ok));
  sock.close();
  for (let n = 0; n < 50; n++) {
    const m = relayOut().slice(before).match(/udp :5433 [^\n]*last_full ([\d.]+)/);
    if (m) return Number(m[1]) * 1000;
    await new Promise((ok) => setTimeout(ok, 10));
  }
  return null;
}

const size = (f) => { try { return statSync(f).size; } catch { return 0; } };
async function sessionOf(log, from) {
  for (let waited = 0; waited < 20000; waited += 200) {
    const text = readFileSync(log).subarray(from).toString();
    if (/session path/.test(text)) return readSession(text);
    await new Promise((ok) => setTimeout(ok, 200));
  }
  return { ...readSession(readFileSync(log).subarray(from).toString()), ended: false };
}

/** Under E, each ask's arrival, its stream opened and its write returned, and every fill write that held the loop over 1 ms, on the server's clock (ms). */
function serialSend(text) {
  const out = { asks: {}, held: [], dataBlocked: null };
  for (const line of text.replace(/\x1b\[[0-9;]*m/g, "").split("\n")) {
    const t = Date.parse(line.slice(0, 27));
    const m = line.match(/(ask read|ask stream opened|ask write returned) frame=(\d+)/);
    if (m) (out.asks[m[2]] ??= {})[m[1].split(" ").at(-1)] = t;
    const h = line.match(/write held the loop frame=(\d+) ms=([\d.]+) cwnd=(\d+) rtt_us=(\d+) data_blocked=(\d+)/);
    if (h) out.held.push({ t, frame: +h[1], ms: +h[2], cwnd: +h[3], rttUs: +h[4], dataBlocked: +h[5] });
    const b = line.match(/data_blocked=(\d+)/);
    if (b) out.dataBlocked = +b[1];
  }
  return out;
}

let ctrlPort = 9800;
async function visit(label, form, { preset, cell }) {
  const arm = ARMS[label];
  const view = arm.files ? "files" : arm.exact ? "entries" : arm.cwnd ? "cwnd" : "lossy";
  const from = { view: size(LOG[view]), exact: size(LOG.exact) };
  const ctrl = ctrlPort++;
  const relay = run("taskset", ["-c", RELAY_CPU, "chrt", "-f", "50", "python3", path.join(TREE, "lab/scripts/link_impair.py"), "--self-timing",
    ...(arm.one ? ["--udp", `5433:${ONE}`] : arm.exact ? ["--udp", `5433:${PORT[view]}`] : ["--udp", `5433:${PORT[view]}`, "--udp", "5434:4434"]), "--tcp", `9700:${arm.one ? 8766 : 8765}`, "--control-port", String(ctrl), ...FORMS[form]], TREE);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const browser = await chromium.launch();
  const row = { label, preset, form, cell, id: ID };
  const cpu0 = cpu();
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    if (HOLD_PAIR_MS) await page.route(/\/(series\/EXAC\/metadata|wt\/EXAC\/dev-transport\.json)$/, (r) => setTimeout(() => r.continue(), HOLD_PAIR_MS));
    const opts = encodeURIComponent(JSON.stringify(arm.pause ? { pause: arm.pause } : arm.exact ? { oneDownloader: true } : {}));
    await page.goto(`http://127.0.0.1:9700/?view=worker&preset=${preset}&opts=${opts}`, { waitUntil: "commit" });
    const first = await page.waitForFunction(() => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const s = e.find((x) => x.type === "shown" && x.i === 0);
      return s && { t: s.t, origin: performance.timeOrigin };
    }, null, { timeout: 180000, polling: 10 }).then((h) => h.jsonValue());
    if (first.error) throw new Error(first.error);
    row.firstShown = Math.round(first.t);
    const start = first.t + (cell === "XK" ? K1_MS[form] : 1000);
    const r = await page.evaluate(async ({ start, jumpTo, jumpAfter }) => {
      const el = document.getElementById("lossless");
      await new Promise((ok) => setTimeout(ok, Math.max(0, start - performance.now())));
      while (el.hidden && performance.now() - start < 30000) await new Promise((ok) => setTimeout(ok, 5));
      if (el.hidden) return { error: "lossless button hidden 30 s after the press was due" };
      const press = performance.now();
      el.click();
      let jumpAt = null;
      if (jumpTo !== null) {
        await new Promise((ok) => setTimeout(ok, jumpAfter));
        const slice = document.getElementById("slice");
        jumpAt = performance.now();
        slice.value = String(jumpTo);
        slice.dispatchEvent(new Event("input"));
      }
      for (;;) {
        const e = globalThis.__events;
        // XJ leaves the pressed slice, so its reading is the jump's alone.
        const x = jumpAt === null && e.find((v) => v.type === "shown" && v.exact === true && v.t >= press);
        if (x) return { pressDelay: Math.round(press - start), press, xMs: x.t - press, xFrame: x.i };
        const j = jumpAt !== null && e.find((v) => v.type === "shown" && v.i === jumpTo && v.t >= jumpAt);
        if (j) return { pressDelay: Math.round(press - start), press, jumpMs: j.t - jumpAt };
        const bad = e.find((v) => v.type === "failed" && v.t >= press);
        if (bad) return { error: `${bad.scope}: ${bad.reason}` };
        if (performance.now() - press > 60000) return { error: `no ${jumpAt === null ? "exact" : "jump"} paint in 60 s` };
        await new Promise((ok) => setTimeout(ok, 2));
      }
    }, { start, jumpTo: cell === "XJ" ? N - 1 : null, jumpAfter: JUMP_AFTER_MS });
    if (r.error) throw new Error(r.error);
    const { press, ...readings } = r;
    Object.assign(row, readings);
    if (cell !== "XJ") {
      // The refill: the view port's last data packet once QUIET_MS pass with none, from the press.
      const pressWall = first.origin + press;
      for (const t0 = Date.now(); ; ) {
        await new Promise((ok) => setTimeout(ok, 500));
        const last = await lastFull(() => tally, ctrl);
        if (last !== null && Date.now() - last > QUIET_MS) { row.refillMs = Math.round(last - pressWall); break; }
        if (Date.now() - t0 > REFILL_CAP_MS) { row.refillCapped = true; row.refillMs = last && Math.round(last - pressWall); break; }
      }
      row.fillDone = await page.evaluate(() => { const p = globalThis.__events.filter((v) => v.type === "progress"); return p.at(-1) ? p.at(-1).have === p.at(-1).total : null; });
    }
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.contexts()[0]?.pages()[0]?.goto("about:blank").catch(() => {});
    await new Promise((ok) => setTimeout(ok, 300));
    await browser.close();
  }
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  const { written, ...server } = await sessionOf(LOG[view], from.view);
  row.server = server;
  row.void = /VOID/.test(tally);
  row.udp = tally.match(/udp :\d+ [^\n]*/g)?.slice(-2);
  if (arm.exact) row.serial = serialSend(readFileSync(LOG[view]).subarray(from.view).toString());
  // The bytes on the link: quinn's own count of what each of the visit's sessions sent, the exact one's under REL and PR.
  const exactSession = arm.exact || arm.one ? null : (await sessionOf(LOG.exact, from.exact)).udp_tx_bytes;
  row.exactUdpTxBytes = exactSession;
  row.linkBytes = arm.one ? linkBytes(tally) : (server.udp_tx_bytes ?? 0) + (exactSession ?? 0);
  const cpu1 = cpu();
  row.cpu = Object.fromEntries(Object.keys(cpu1).map((k) => [k, +(cpu1[k] - cpu0[k]).toFixed(2)]));
  return row;
}

for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const form of FORMS_ASKED) for (const c of CELLS) {
    let prev = null;
    for (const label of order(c.arms, k)) {
      const row = { round: k, prev, t: new Date().toISOString(), ...(await visit(label, form, c)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      process.stderr.write(`${k} ${form} ${c.preset} ${c.cell} ${label}: x ${row.xMs?.toFixed(0)} j ${row.jumpMs?.toFixed(0) ?? "-"} refill ${row.refillMs ?? "-"} twice ${row.server?.twiceBytes ?? "-"} ${row.void ? "VOID " : ""}${row.error ?? ""}\n`);
      prev = label;
    }
  }
}
stopAll();
process.exit(0);
