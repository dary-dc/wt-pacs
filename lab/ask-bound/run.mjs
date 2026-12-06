// An ask during a fill: today's shared stream against ranked streams and against the send window that follows cwnd,
// one lab-levers server binary with each arm's flags, the worker view, one relay for both planes. Each visit's row
// carries the lossy server's count of frames written twice and quinn's packets. lab/asks-first/run.mjs on
// claude/release-asks-first, one binary in place of two. docs/client/evidence/ask-during-a-fill.md §Ranked streams' extra bytes.
//
//   BIN=target/release/series-server TREE=… DIR=demo-series ID=dbts_b1-q8-g8 FORMS=LTE,LOSS CELLS=J1,J3,F ARMS=P,AA,R,W \
//     RUNS=9 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node run.mjs
import { spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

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
};
// Units: [label, server]. AA is P's server again, the noise rule's A/A arm.
const UNITS = (env.ARMS || "P,AA,R,W").split(",").map((u) => ({ P: ["P", "shared"], AA: ["AA", "shared"], R: ["R", "ranked"], W: ["W", "cwnd"] })[u]);
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;
// J1, J3: a jump during the view's fill, `afterMs` after frame 0 is shown; F: the fill alone; X: the exact frame on
// request (`l`) once the view is filled, timed to its paint.
const CELLS = { J1: { to: N - 1, afterMs: 300 }, J3: { to: 20, afterMs: 300 }, F: {}, X: { exact: true, afterMs: 500 } };
const RUN = path.join(TREE, "target/asks-first-run");
mkdirSync(RUN, { recursive: true });
const kids = [];
const run = (cmd, args, cwd, log) => {
  const c = spawn(cmd, args, { cwd, stdio: ["ignore", "pipe", "pipe"], detached: true });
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
const PORTS = { shared: [4433, 4434], ranked: [4443, 4444], cwnd: [4453, 4454] };
const ARGS = { shared: [], ranked: ["--stream-mode", "per-frame-asks-first"], cwnd: ["--send-window-follows-cwnd"] };
const LOGS = {};
const used = new Set(UNITS.map(([, arm]) => arm));
// The lossy server logs each frame it writes (link.rs, debug); the exact server is every arm's own, unchanged.
const servers = Object.entries(PORTS).filter(([arm]) => used.has(arm)).flatMap(([arm, [lossy, exact]]) => [[lossy, ID, ARGS[arm]], [exact, EXACT, []]].map(([port, id, args]) => {
  const log = path.join(RUN, `${arm}-${port}.log`);
  if (port === lossy) LOGS[arm] = log;
  writeFileSync(log, "");
  return run("env", ["RUST_LOG=series_server::transport::link=debug", "taskset", "-c", "0-2", env.BIN, "--port", String(port), "--series", path.join(DIR, `${id}.sbnd`), ...args, ...certArgs], TREE, log);
}));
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
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, exact: m.exact, have: m.have, fillMs: m.fillMs, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

/** A visit's frames written by the lossy server: how many, how many twice or more, their bytes; quinn's packets. */
function written(log) {
  log = log.replace(/\x1b\[[0-9;]*m/g, "");
  const seen = new Map(), size = new Map();
  for (const m of log.matchAll(/frame=(\d+) bytes=(\d+) ask=(true|false) frame written/g)) {
    seen.set(+m[1], (seen.get(+m[1]) ?? 0) + 1);
    size.set(+m[1], +m[2]);
  }
  const twice = [...seen].filter(([, n]) => n > 1);
  const path = log.match(/sent=(\d+) lost=(\d+)/);
  return {
    framesWritten: [...seen.values()].reduce((a, b) => a + b, 0),
    writtenTwice: twice.reduce((a, [, n]) => a + n - 1, 0),
    bytesTwice: twice.reduce((a, [i, n]) => a + (n - 1) * size.get(i), 0),
    twiceFrames: twice.map(([i]) => i),
    quinnSent: path ? +path[1] : null,
    quinnLost: path ? +path[2] : null,
  };
}

async function visit(unit, form, cell) {
  const [label, arm] = unit;
  const [lossy, exact] = PORTS[arm];
  const logFrom = readFileSync(LOGS[arm]).length;
  const relay = run("taskset", ["-c", RELAY_CPU, "chrt", "-f", "50", "python3", path.join(TREE, "lab/scripts/link_impair.py"), "--self-timing",
    "--udp", `5433:${lossy}`, "--udp", `5434:${exact}`, "--tcp", "9700:8765", ...FORMS[form]], TREE);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const browser = await chromium.launch();
  const row = { label, form, cell, id: ID };
  const { to, afterMs, exact: wantExact } = CELLS[cell];
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.goto("http://127.0.0.1:9700/?view=worker", { waitUntil: "commit" });
    // The clock's start: frame 0 shown for a jump during the fill, the view filled (a progress event with fillMs) else.
    const during = to != null;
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
    }
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.close();
  }
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  row.void = /VOID/.test(tally);
  row.relay = tally.match(/self-timing[^\n]*/)?.[0];
  row.udp = tally.match(/udp :\d+ [^\n]*/g);
  // The session's report lands as it closes, after the browser does.
  await new Promise((ok) => setTimeout(ok, 500));
  Object.assign(row, written(readFileSync(LOGS[arm]).subarray(logFrom).toString()));
  return row;
}

for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const form of FORMS_ASKED) for (const cell of CELLS_ASKED) {
    let prev = null;
    for (const unit of order(UNITS, k)) {
      const row = { round: k, prev, t: new Date().toISOString(), ...(await visit(unit, form, cell)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      process.stderr.write(`${k} ${form} ${cell} ${row.label}: fill ${row.fillMs?.toFixed?.(0)} jump ${row.jumpMs?.toFixed?.(0)} ms twice ${row.writtenTwice} sent ${row.quinnSent} ${row.void ? "VOID " : ""}${row.error ?? ""}\n`);
      prev = row.label;
    }
  }
}
stopAll();
process.exit(0);
