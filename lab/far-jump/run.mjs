// The far jump's wait split by its frames' stamps, viewer against viewer, through one relay that carries both planes.
// docs/client/evidence/far-jump-two-modes.md §3; from the keep-ahead depth's rig, its cells kept.
//
//   BASE=tree STAMPS=tree [FIX=tree] DIR=demo-series ARMS=N,D CELLS=JUMP RUNS=8 OUT=rows.jsonl \
//     NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/far-jump/run.mjs
import { spawn } from "node:child_process";
import dgram from "node:dgram";
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const BASE = env.BASE, DIR = env.DIR, ID = env.ID || "dbts_b1-q8-g8";
const CELLS_ASKED = (env.CELLS || "SCROLL,SIL17,SIL30,JUMP,RETURN").split(",");
const RUNS = Number(env.RUNS || 8), FIRST = Number(env.FIRST || 0);
const OUT = env.OUT || "rows.jsonl";
const RELAY_CPU = env.RELAY_CPU || "3";
const CONTROL = 9800;
// One way 20 ms, 20 Mbit/s each way, a 100 ms queue at that rate, no loss.
const LINK = ["--delay-ms", "20", "--rate-kbit", "20000", "--queue-pkts", "170", "--control-port", String(CONTROL)];
// [tree, query, the server's controller]. D is N with stamps.patch: one lab call, made after the cell.
const ARMS = {
  N: ["base", "", "bbr"], N2: ["base", "", "bbr"], D: ["stamps", "", "bbr"],
  C: ["base", "", "cubic-restart"], B: ["base", "", "bbr-bound"],
};
const DROPS = env.DROPS;
const UNITS = (env.ARMS || Object.keys(ARMS).join(",")).split(",").map((a) => [a, ...ARMS[a]]);
const { order } = await import(path.join(BASE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;
const up = (from, to) => Array.from({ length: to - from }, (_, k) => from + 1 + k);
// `afterMs` after the decode part is held; one step each `dwell` ms after its frame is shown; `cut` [step, ms]: a silence
// of ms at the relay once that step is shown.
const CELLS = {
  SCROLL: { afterMs: 3000, path: up(0, N - 1), dwell: 100 },
  SIL17: { afterMs: 3000, path: up(0, N - 1), dwell: 300, cut: [8, 1700] },
  SIL30: { afterMs: 3000, path: up(0, N - 1), dwell: 300, cut: [8, 3000] },
  JUMP: { afterMs: 500, path: [N - 1], dwell: 0 },
  RETURN: { afterMs: 3000, path: [...up(0, 30), 3], dwell: 100 },
};
const RUN = path.join(BASE, "target/far-jump");
mkdirSync(RUN, { recursive: true });
if (env.DROPS) mkdirSync(env.DROPS, { recursive: true });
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

// No arm changes a server file: one pair of servers, one static host per tree.
const cert = JSON.parse(readFileSync(path.join(BASE, "client/dev-transport.json"))).cert_sha256;
for (const [name, port] of [["lossy", 5433], ["exact", 5434]]) {
  writeFileSync(path.join(RUN, `${name}-transport.json`), JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: cert }));
}
const SERVER = path.join(BASE, "target/release/series-server");
const certArgs = ["--cert-pem", path.join(BASE, "server/dev-cert/cert.pem"), "--key-pem", path.join(BASE, "server/dev-cert/key.pem")];
// A server pair per controller the arms name, the lossy series' then the exact one's.
const PAIRS = { bbr: [4433, 4434], "cubic-restart": [4443, 4444], "bbr-bound": [4453, 4454] };
const servers = [...new Set(UNITS.map((u) => u[3]))].flatMap((cc) => [[`${ID}.sbnd`, PAIRS[cc][0], "lossy"], [`${EXACT}.sbnd`, PAIRS[cc][1], "exact"]]
  .map(([file, port, name]) => run("taskset", ["-c", "0-2", SERVER, "--port", String(port), "--congestion", cc, "--series", path.join(DIR, file), ...certArgs],
    BASE, path.join(RUN, `${name}-${cc}.log`))));
const HOSTS = { base: [BASE, 8765], ...(env.STAMPS ? { stamps: [env.STAMPS, 8766] } : {}), ...(env.FIX ? { fix: [env.FIX, 8767] } : {}) };
const hosts = Object.entries(HOSTS).map(([name, [root, port]]) => run("taskset", ["-c", "0-2", "python3", "server/dev-server.py", "--port", String(port),
  "--metadata", path.join(DIR, `${ID}.metadata.json`), "--transport", path.join(RUN, "lossy-transport.json"),
  "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`), "--exact-transport", path.join(RUN, "exact-transport.json")],
  root, path.join(RUN, `host-${name}.log`)));
await Promise.all([...servers.map((s) => ready(s, /transport=/)), ...hosts.map((h) => ready(h, /port=87/))]);
const control = dgram.createSocket("udp4");

/** The view worker's events as the page hears them, on the page's clock; its telemetry reply kept apart. */
function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      const worker = this;
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event") globalThis.__view = worker;
        if (m?.id === 1e9) return void (globalThis.__telemetry = m);
        if (m?.id === 1e9 + 1) return void (globalThis.__stamps = m);
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, fillMs: m.fillMs, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

async function visit([label, tree, query, cc], cell, round) {
  const drops = DROPS && path.join(DROPS, `${round}-${cell}-${label}.txt`);
  const relay = run("taskset", ["-c", RELAY_CPU, "chrt", "-f", "50", "python3", path.join(BASE, "lab/scripts/link_impair.py"), "--self-timing",
    "--udp", `5433:${PAIRS[cc][0]}`, "--udp", `5434:${PAIRS[cc][1]}`, "--tcp", `9700:${HOSTS[tree][1]}`, ...LINK, ...(drops ? ["--drop-log", drops] : [])], BASE);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const browser = await chromium.launch();
  // The drop log's clock is CLOCK_MONOTONIC in ns, as process.hrtime's: the offset puts it on the page's epoch ms.
  const row = { label, cell, id: ID, cc, monoLessEpochMs: Number(process.hrtime.bigint()) / 1e6 - Date.now() };
  const c = CELLS[cell];
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.exposeFunction("__cut", (ms) => control.send(`blackout ${ms}`, CONTROL, "127.0.0.1"));
    await page.goto(`http://127.0.0.1:9700/?view=worker${query}`, { waitUntil: "commit" });
    const started = await page.waitForFunction(() => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const s = e.find((x) => x.type === "progress" && x.fillMs != null);
      return s && { t: s.t, fillMs: s.fillMs };
    }, null, { timeout: 180000, polling: 20 }).then((h) => h.jsonValue());
    if (started.error) throw new Error(started.error);
    row.fillMs = started.fillMs;
    const r = await page.evaluate(async ({ start, afterMs, path, dwell, cut }) => {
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
          if (e.some((x) => x.type === "shown" && x.i === to && x.t >= t0)) return { ms: performance.now() - t0, at: performance.timeOrigin + t0 };
          if (performance.now() - t0 > 60000) return { error: `${to}: no paint in 60 s` };
        }
      };
      const steps = [];
      let lastAt;
      for (const [k, to] of path.entries()) {
        const s = await go(to);
        if (s.error) return s;
        steps.push(Math.round(s.ms));
        lastAt = s.at;
        if (cut && k === cut[0]) await globalThis.__cut(cut[1]);
        await new Promise((ok) => setTimeout(ok, dwell));
      }
      return { steps, lastAt, origin: performance.timeOrigin };
    }, { start: started.t, afterMs: c.afterMs, path: c.path, dwell: c.dwell, cut: c.cut ?? null });
    if (r.error) throw new Error(r.error);
    row.steps = r.steps;
    row.stepAt = r.lastAt;
    await page.waitForTimeout(1000);
    row.arrivals = await page.evaluate(async () => {
      globalThis.__view.postMessage({ kind: "telemetry", id: 1e9 });
      for (let k = 0; k < 500 && !globalThis.__telemetry; k++) await new Promise((ok) => setTimeout(ok, 10));
      const m = globalThis.__telemetry;
      return m && JSON.parse(JSON.stringify(m.value?.arrivals ?? m.result?.arrivals ?? m.arrivals ?? m));
    });
    if (tree === "stamps") {
      row.stamps = await page.evaluate(async () => {
        globalThis.__view.postMessage({ kind: "stamps", id: 1e9 + 1 });
        for (let k = 0; k < 500 && !globalThis.__stamps; k++) await new Promise((ok) => setTimeout(ok, 10));
        return globalThis.__stamps?.value ?? null;
      });
    }
    row.events = await page.evaluate(() => globalThis.__events.filter((x) => x.type !== "progress" || x.fillMs != null).map((x) => ({ ...x, t: performance.timeOrigin + x.t })));
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.close();
  }
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  row.void = /VOID/.test(tally);
  row.blackout = /BLACKOUT/.test(tally);
  row.relay = tally.match(/self-timing[^\n]*/)?.[0];
  row.udp = tally.match(/udp :5433 [^\n]*/)?.[0];
  return row;
}

for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const cell of CELLS_ASKED) {
    let prev = null;
    for (const unit of order(UNITS, k)) {
      const row = { round: k, prev, t: new Date().toISOString(), ...(await visit(unit, cell, k)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      const sum = row.steps?.reduce((a, b) => a + b, 0);
      process.stderr.write(`${k} ${cell} ${row.label}: fill ${row.fillMs?.toFixed?.(0)} sum ${sum} last ${row.steps?.at(-1)} MB ${((row.arrivals?.bytes ?? 0) / 1e6).toFixed(1)} ${row.void ? "VOID " : ""}${row.error ?? ""}\n`);
      prev = row.label;
    }
  }
}
stopAll();
process.exit(0);
