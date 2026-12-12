// BBR-FILTER-FIX: lab/ranked-deep-cause/run.mjs with one telemetry + lab-levers build (log.patch applied) for every arm: AB and
// AA the release (`bbr`), AF the same with `--bbr-every-sample`; each server's controller trace sliced per visit by
// trace.mjs. docs/transport/bbr-cost.md §7. BBR-RATE-SAMPLE adds AR (`--bbr-delivery-rate`), R (`cubic-restart`) and
// C (`cubic-classify`), the build with `lab-classify` too (§9). BBR-RATE-SAMPLE-FIX adds AR2: `--bbr-delivery-rate` on a second binary, BIN_AR2.
// BBR-START adds AH: the delivery rate with quinn's own sample leading the first HOLD_ROUNDS rounds (default 10), and AS:
// the delivery rate with the window's target from at least the initial window per round trip for its first 10 rounds, §10.
//
//   BIN=… TREE=… DIR=demo-series FORMS=LOSS,DEEP18,JIT CELLS=J1,J3,K,X ARMS=AB,AA,AF RUNS=5 OUT=rows.jsonl \
//     (ARMS=AB,AA,I12,I38 for the initial-window arms; ARMS=AB,AA,AR,R,C for BBR-RATE-SAMPLE; ARMS=AB,AR,AR2 BIN_AR2=… for its fix;
//     ARMS=AB,AR,AH and AB,AR,AS for BBR-START)
//     NODE_PATH=$(npm root -g) taskset -c 0-2 node run.mjs
import { spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { readSession } from "../ranked-deep-cause/session.mjs";
import { readTrace } from "./trace.mjs";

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
const LINK_BPS = { CLEAN: 11_250_000, LOSS: 2_500_000, DEEP18: 2_250_000, JIT: 2_500_000 };
// Units: [label, server]. AA is the parent again, the noise rule's A/A arm; I12 and I38 the release's `bbr` from 12 000 and
// 38 400 B instead of quinn's 240 000 (BBR-FILTER-FIX-FIX).
const UNITS = (env.ARMS || "AB,AA,AF").split(",").map((u) => ({ AB: ["AB", "bbr"], AA: ["AA", "bbr"], AF: ["AF", "every"], I12: ["I12", "iw12"], I38: ["I38", "iw38"],
  AR: ["AR", "rate"], AR2: ["AR2", "rate2"], AH: ["AH", "hold"], AS: ["AS", "nominal"], R: ["R", "restart"], C: ["C", "classify"] })[u]);
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;
// J1, J3: a jump during the view's fill, `afterMs` after frame 0 is shown; F: the fill alone; X: the exact frame on
// request (`l`) once the view is filled, timed to its paint; K: under `?window=v0`, a jump to the last frame once the
// decoded part is held and the keep part runs.
const CELLS = { J1: { to: N - 1, afterMs: 300 }, J3: { to: 20, afterMs: 300 }, F: {}, X: { exact: true, afterMs: 500 }, K: { to: N - 1, afterMs: 0, keep: true } };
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
const PORTS = { bbr: [4453, 4454], every: [4493, 4494], iw12: [4463, 4464], iw38: [4473, 4474], rate: [4503, 4504], rate2: [4533, 4534], hold: [4543, 4544], nominal: [4553, 4554], restart: [4513, 4514], classify: [4523, 4524] };
const BBR = ["--congestion", "bbr"];
const ARGS = { bbr: BBR, every: [...BBR, "--bbr-every-sample"], iw12: [...BBR, "--initial-window-bytes", "12000"], iw38: [...BBR, "--initial-window-bytes", "38400"],
  rate: [...BBR, "--bbr-delivery-rate"], rate2: [...BBR, "--bbr-delivery-rate"],
  hold: [...BBR, "--bbr-delivery-rate", "--bbr-upstream-sample-rounds", env.HOLD_ROUNDS || "10"],
  nominal: [...BBR, "--bbr-delivery-rate", "--bbr-nominal-start-rounds", "10"], restart: ["--congestion", "cubic-restart"], classify: ["--congestion", "cubic-classify"] };
const BINS = { rate2: env.BIN_AR2 };
const LOG = (arm) => path.join(RUN, `${arm}-${PORTS[arm][0]}.log`);
const TRACE = (arm, port) => path.join(RUN, `${arm}-${port}.cc.jsonl`);
const used = new Set(UNITS.map(([, arm]) => arm));
const servers = Object.entries(PORTS).filter(([arm]) => used.has(arm)).flatMap(([arm, [lossy, exact]]) => [[lossy, ID], [exact, EXACT]].map(([port, id]) =>
  run("taskset", ["-c", "0-2", BINS[arm] ?? env.BIN, "--port", String(port), "--series", path.join(DIR, `${id}.sbnd`), ...ARGS[arm], ...certArgs], TREE,
    path.join(RUN, `${arm}-${port}.log`), { RUST_LOG: "series_server::transport::link=debug", WTPACS_CC_TRACE: TRACE(arm, port) })));
const hosts = [run("taskset", ["-c", "0-2", "python3", "server/dev-server.py", "--port", "8765",
  "--metadata", path.join(DIR, `${ID}.metadata.json`), "--transport", path.join(RUN, "lossy-transport.json"),
  "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`), "--exact-transport", path.join(RUN, "exact-transport.json")],
  TREE, path.join(RUN, "host.log"))];
await Promise.all([...servers.map((s) => ready(s, /transport=/)), ...hosts.map((h) => ready(h, /port=87/))]);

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
  const relay = run("taskset", ["-c", RELAY_CPU, "chrt", "-f", "50", "python3", path.join(TREE, "lab/scripts/link_impair.py"), "--self-timing",
    "--udp", `5433:${lossy}`, "--udp", `5434:${exact}`, "--tcp", "9700:8765", ...FORMS[form]], TREE);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const browser = await chromium.launch();
  const row = { label, form, cell, id: ID };
  const { to, afterMs, exact: wantExact, keep } = CELLS[cell];
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.goto(`http://127.0.0.1:9700/?view=worker${keep ? "&window=v0" : ""}`, { waitUntil: "commit" });
    // The clock's start: frame 0 shown for a jump during the fill, the view filled (a progress event with fillMs) else.
    const during = to != null && !keep;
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
    if (to == null) {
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
        }, t0, { timeout: 60000, polling: 5 }).then((h) => h.jsonValue());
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
  row.trace = [lossy, exact].map((p, k) => readTrace(readFileSync(TRACE(arm, p)).subarray(traceFrom[k]).toString(), LINK_BPS[form]));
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
