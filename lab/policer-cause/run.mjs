// POLICER-CAUSE: claude/bbr-start's lab/bbr-filter/run.mjs on the policer and its shaper (lab/policer-cause/rule.md): arms AB
// (`bbr`), R (`cubic-restart`), BB (`bbr-bound`), CU (`cubic`); per visit the relay's tally and drop log, the session's path
// stats, its controller and loss traces.
//
//   BIN=... TREE=... DIR=demo-series FORMS=POL10,SH10 CELLS=F,X ARMS=AB,R RUNS=5 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node run.mjs
import { spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { readSession } from "../ranked-deep-cause/session.mjs";

const env = process.env;
const TREE = env.TREE, DIR = env.DIR, ID = env.ID || "dbts_b1-q8-g8";
const FORMS_ASKED = (env.FORMS || "LTE").split(",");
const CELLS_ASKED = (env.CELLS || "J1").split(",");
const RUNS = Number(env.RUNS || 9), FIRST = Number(env.FIRST || 0);
const OUT = env.OUT || "jump.jsonl";
const RELAY_CPU = env.RELAY_CPU || "3";
// claude/delivery lab/delivery/plan.mjs CELLS: one-way delay ms, kbit/s, queue packets; LTE without its blackout.
const ge = (mean) => { const r = 100 / 3.5, m = mean / 100; return ["--loss-model", "ge", "--ge-p", (m * r / (1 - m)).toFixed(5), "--ge-r", r.toFixed(4)]; };
const FORMS = {
  // rule.md: the host's policer-10 (tbf 10 Mbit/s, 32 kB) on a 120 ms round trip, and a shaper at the same rate.
  POL10: ["--delay-ms", "60", "--rate-kbit", "53000", "--queue-pkts", "1000", "--police-kbit", "10000", "--police-burst", "32768"],
  SH10: ["--delay-ms", "60", "--rate-kbit", "10000", "--queue-ms", "120"],
  CLEAN: ["--delay-ms", "1", "--rate-kbit", "90000", "--queue-pkts", "300"],
  LTE: ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"],
  LOSS: ["--delay-ms", "20", "--rate-kbit", "20000", "--queue-pkts", "200", ...ge(1)],
  // Loss-free deep FIFOs, 46 ms idle round trip: where row 211 measured uncapped asks first's fill above shared's.
  DEEP103: ["--delay-ms", "23", "--rate-kbit", "103000", "--queue-ms", "360"],
  DEEP18: ["--delay-ms", "23", "--rate-kbit", "18000", "--queue-ms", "800"],
  // FRAME-SIZE-SCALE: a long fat path, ~1.9 MB a round trip, so frames in flight pass one for a DBT view.
  LONG: ["--delay-ms", "150", "--rate-kbit", "50000", "--queue-ms", "300", "--loss", "0.1"],
  // The October jitter form: lab/scripts/controller_browser_cells.sh jitter20 (RTT 80, 20 Mbit/s, 200 packets).
  JIT: ["--delay-ms", "40", "--rate-kbit", "20000", "--queue-pkts", "200", "--jitter-ms", "20", "--jitter-mode", "ordered"],
};
// Units: [label, server].
const UNITS = (env.ARMS || "AB,R").split(",").map((u) => ({ AB: ["AB", "bbr"], R: ["R", "restart"], BB: ["BB", "bound"], CU: ["CU", "cubic"] })[u]);
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;
// J1, J3: a jump during the view's fill, `afterMs` after frame 0 is shown; F: the fill alone; X: the exact frame on
// request (`l`) once the view is filled, timed to its paint; K: under `?window=v0`, a jump to the last frame once the
// decoded part is held and the keep part runs.
// P (POLICER-CAUSE): frame 0 shown, the page fetched straight from the static host so only the session crosses the relay.
const CELLS = { P: { first: true }, J1: { to: N - 1, afterMs: 300 }, J3: { to: 20, afterMs: 300 }, F: {}, X: { exact: true, afterMs: 500 }, K: { to: N - 1, afterMs: 0, keep: true } };
const RUN = path.join(TREE, "target/asks-first-run");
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

// The change touches no client file: one static host, a pair of servers per arm.
const cert = JSON.parse(readFileSync(path.join(TREE, "client/dev-transport.json"))).cert_sha256;
for (const [name, port] of [["lossy", 5433], ["exact", 5434]]) {
  writeFileSync(path.join(RUN, `${name}-transport.json`), JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: cert }));
}
const certArgs = ["--cert-pem", path.join(TREE, "server/dev-cert/cert.pem"), "--key-pem", path.join(TREE, "server/dev-cert/key.pem")];
// Each arm's [lossy, exact] ports.
const PORTS = { bbr: [4453, 4454], restart: [4513, 4514], bound: [4553, 4554], cubic: [4563, 4564] };
const ARGS = { bbr: ["--congestion", "bbr"], restart: ["--congestion", "cubic-restart"], bound: ["--congestion", "bbr-bound"], cubic: ["--congestion", "cubic"] };
const EXTRA = (env.EXTRA || "").split(" ").filter(Boolean);
const LOG = (arm) => path.join(RUN, `${arm}-${PORTS[arm][0]}.log`);
const TRACE = (arm, port) => path.join(RUN, `${arm}-${port}.cc.jsonl`);
const LOSSES = (arm, port) => path.join(RUN, `${arm}-${port}.loss.jsonl`);
const DROPS = env.DROPS || path.join(RUN, "drops");
mkdirSync(DROPS, { recursive: true });
const used = new Set(UNITS.map(([, arm]) => arm));
const servers = Object.entries(PORTS).filter(([arm]) => used.has(arm)).flatMap(([arm, [lossy, exact]]) => [[lossy, ID], [exact, EXACT]].map(([port, id]) =>
  run("taskset", ["-c", "0-2", env.BIN, "--port", String(port), "--series", path.join(DIR, `${id}.sbnd`), ...ARGS[arm], ...EXTRA, ...certArgs], TREE,
    path.join(RUN, `${arm}-${port}.log`), { RUST_LOG: "series_server::transport::link=debug", WTPACS_CC_TRACE: TRACE(arm, port), WTPACS_LOSS_TRACE: LOSSES(arm, port) })));
const hosts = [run("taskset", ["-c", "0-2", "python3", "server/dev-server.py", "--port", "8765",
  "--metadata", path.join(DIR, `${ID}.metadata.json`), "--transport", path.join(RUN, "lossy-transport.json"),
  "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`), "--exact-transport", path.join(RUN, "exact-transport.json")],
  TREE, path.join(RUN, "host.log"))];
await Promise.all([...servers.map((s) => ready(s, /transport=/)), ...hosts.map((h) => ready(h, /port=87/))]);

/** Every "session path" line's counters in a log slice, one object per session (the view's and the exact frame's). */
function pathStats(text) {
  return text.replace(/\x1b\[[0-9;]*m/g, "").split("\n").filter((l) => /session path/.test(l))
    .map((l) => Object.fromEntries([...l.matchAll(/\b([a-z_]+)=(\d+)\b/g)].map(([, k, v]) => [k, Number(v)])));
}

/** A controller trace slice: rows, the largest window, the smallest, and the gaps over 1 s between ACK batches (C6). */
function ccSummary(text) {
  const rows = text.split("\n").filter(Boolean).map((l) => JSON.parse(l));
  const gaps = [];
  for (let k = 1; k < rows.length; k++) {
    if (rows[k].conn === rows[k - 1].conn && rows[k].t_us - rows[k - 1].t_us > 1_000_000) gaps.push(Math.round((rows[k].t_us - rows[k - 1].t_us) / 1000));
  }
  const w = rows.map((r) => r.window);
  return { rows: rows.length, windowMax: Math.max(0, ...w), windowMin: rows.length ? Math.min(...w) : null, gapsOver1s: gaps };
}

/** A loss trace slice: congestion events, how many persistent (C3), bytes lost, and the smallest window after one. */
function lossSummary(text) {
  const rows = text.split("\n").filter(Boolean).map((l) => JSON.parse(l));
  return { events: rows.length, persistent: rows.filter((r) => r.persistent).length, lostBytes: rows.reduce((a, r) => a + r.lost_bytes, 0),
    windowAfterMin: rows.length ? Math.min(...rows.map((r) => r.window_after)) : null };
}

/** The relay's drop log for one visit: drops by cause, their bytes, and the longest run of drops with no gap over 2 ms. */
function dropSummary(file) {
  const out = {};
  let run = 0, longest = 0, last = null;
  for (const line of readFileSync(file).toString().split("\n").filter(Boolean)) {
    const [ns, cause, bytes] = line.split(" ");
    out[cause] ??= { n: 0, bytes: 0 };
    out[cause].n++; out[cause].bytes += Number(bytes);
    run = last != null && Number(ns) - last <= 2e6 ? run + 1 : 1;
    longest = Math.max(longest, run);
    last = Number(ns);
  }
  return { ...out, longestRun: longest };
}

/** The view worker's events as the page hears them, on the page's clock. */
function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, exact: m.exact, have: m.have, total: m.total, fillMs: m.fillMs, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

const size = (f) => { try { return statSync(f).size; } catch { return 0; } };
async function sessionOf(log, from) {
  for (let waited = 0; waited < 40000; waited += 200) {
    const text = readFileSync(log).subarray(from).toString();
    if (/session path/.test(text)) return readSession(text);
    await new Promise((ok) => setTimeout(ok, 200));
  }
  return { ...readSession(readFileSync(log).subarray(from).toString()), ended: false };
}

async function visit(unit, form, cell) {
  const [label, arm] = unit;
  const [lossy, exact] = PORTS[arm];
  const logFrom = size(LOG(arm));
  const traceFrom = [lossy, exact].map((p) => size(TRACE(arm, p)));
  const lossFrom = [lossy, exact].map((p) => size(LOSSES(arm, p)));
  const dropLog = path.join(DROPS, `${new Date().toISOString().replace(/[:.]/g, "")}-${label}-${form}-${cell}.txt`);
  const relay = run("taskset", ["-c", RELAY_CPU, "chrt", "-f", "50", "python3", path.join(TREE, "lab/scripts/link_impair.py"), "--self-timing",
    "--udp", `5433:${lossy}`, "--udp", `5434:${exact}`, "--tcp", "9700:8765", "--drop-log", dropLog, ...FORMS[form]], TREE);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const browser = await chromium.launch();
  const row = { label, form, cell, id: ID };
  const { to, afterMs, exact: wantExact, keep, first } = CELLS[cell];
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.goto(`http://127.0.0.1:${first ? 8765 : 9700}/?view=worker${keep ? "&window=v0" : ""}`, { waitUntil: "commit" });
    // The clock's start: frame 0 shown for a jump during the fill, the view filled (a progress event with fillMs) else.
    const during = (to != null && !keep) || !!first;
    const waitFor = (during) => page.waitForFunction((during) => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const s = during ? e.find((x) => x.type === "shown" && x.i === 0) : e.find((x) => x.type === "progress" && x.fillMs != null);
      return s && { t: s.t, fillMs: s.fillMs ?? null };
    }, during, { timeout: 180000, polling: 20 }).then((h) => h.jsonValue());
    const started = await waitFor(during);
    if (started.error) throw new Error(started.error);
    row.firstShown = await page.evaluate(() => globalThis.__events.find((x) => x.type === "shown")?.t);
    if (first) {
      row.firstMs = started.t;
    } else if (to == null) {
      row.fillMs = started.fillMs;
      if (wantExact) {
        await page.waitForTimeout(afterMs);
        const t0 = await page.evaluate(() => performance.now());
        await page.keyboard.press("l");
        const x = await page.waitForFunction((t0) => {
          const e = globalThis.__events;
          const bad = e.find((x) => x.type === "failed" && x.t >= t0);
          if (bad) return { error: `${bad.scope}: ${bad.reason}` };
          const s = e.find((x) => x.type === "shown" && x.exact === true && x.t >= t0);
          return s && { exactMs: s.t - t0 };
        }, t0, { timeout: 180000, polling: 5 }).then((h) => h.jsonValue());
        if (x.error) throw new Error(x.error);
        row.exactMs = x.exactMs;
      }
    } else {
    const path = [to];
    const r = await page.evaluate(async ({ start, afterMs, path, dwell }) => {
      await new Promise((ok) => setTimeout(ok, start + afterMs - performance.now()));
      const el = document.getElementById("slice");
      const go = async (to) => {
        const t0 = performance.now();
        el.value = String(to);
        el.dispatchEvent(new Event("input"));
        for (;;) {
          await new Promise((ok) => setTimeout(ok, 2));
          const e = globalThis.__events;
          const bad = e.find((x) => x.type === "failed" && x.t >= t0);
          if (bad) return { error: `${bad.scope}: ${bad.reason}` };
          const s = e.find((x) => x.type === "shown" && x.i === to && x.t >= t0);
          if (s) return { jumpMs: s.t - t0, issuedAt: t0, withheld: e.some((x) => x.type === "withheld" && x.i === to && x.t >= t0) };
          if (performance.now() - t0 > 60000) return { error: `${to}: no paint in 60 s` };
        }
      };
      if (path.length === 1) return go(path[0]);
      const steps = [];
      for (const to of path) {
        const s = await go(to);
        if (s.error) return s;
        steps.push(Math.round(s.jumpMs));
        await new Promise((ok) => setTimeout(ok, dwell));
      }
      return { steps };
    }, { start: started.t, afterMs, path, dwell: 0 });
    if (r.error) throw new Error(r.error);
    Object.assign(row, r);
    const filled = await waitFor(false);
    row.fillMs = filled.fillMs;
    // The fill's clock runs once; under K the jump's own window is timed from the jump to its last frame held.
    if (keep) row.refillMs = await page.waitForFunction((t0) => {
      const s = globalThis.__events.find((x) => x.type === "progress" && x.t >= t0 && x.have === x.total);
      return s && s.t - t0;
    }, r.issuedAt, { timeout: 180000, polling: 20 }).then((h) => h.jsonValue());
    }
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    // Leaving the page closes its session through the relay, so the server logs the session's end without its idle timeout.
    await browser.contexts()[0]?.pages()[0]?.goto("about:blank").catch(() => {});
    await new Promise((ok) => setTimeout(ok, 300));
    await browser.close();
  }
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  row.server = await sessionOf(LOG(arm), logFrom);
  row.path = pathStats(readFileSync(LOG(arm)).subarray(logFrom).toString());
  row.cc = [lossy, exact].map((p, k) => ccSummary(readFileSync(TRACE(arm, p)).subarray(traceFrom[k]).toString()));
  row.losses = [lossy, exact].map((p, k) => lossSummary(readFileSync(LOSSES(arm, p)).subarray(lossFrom[k]).toString()));
  row.drops = dropSummary(dropLog);
  row.dropLog = path.basename(dropLog);
  row.void = /VOID/.test(tally);
  row.relay = tally.match(/self-timing[^\n]*/)?.[0];
  row.udp = tally.match(/udp :\d+ [^\n]*/g);
  return row;
}

for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const form of FORMS_ASKED) for (const cell of CELLS_ASKED) {
    let prev = null;
    for (const unit of order(UNITS, k)) {
      const row = { round: k, prev, t: new Date().toISOString(), ...(await visit(unit, form, cell)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      process.stderr.write(`${k} ${form} ${cell} ${row.label}: fill ${row.fillMs?.toFixed?.(0)} jump ${row.jumpMs?.toFixed?.(0)} exact ${row.exactMs?.toFixed?.(0)} ms ${row.void ? "VOID " : ""}${row.error ?? ""}\n`);
      prev = row.label;
    }
  }
}
stopAll();
process.exit(0);
