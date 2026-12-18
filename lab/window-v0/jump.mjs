// WINDOW-V0-TIMED: ask-model.md §12.6's jump cells, the parent against keep-ahead (?window=v0), in the worker view,
// through one relay that carries both planes. docs/client/evidence/ask-model.md §12.14.
//
//   PARENT=tree V0=tree DIR=demo-series ID=dbts_b1-q8-g8 FORMS=LTE CELLS=J1 RUNS=21 OUT=jump.jsonl \
//     NODE_PATH=$(npm root -g) taskset -c 0-2 node jump.mjs
import { spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const PARENT = env.PARENT, V0 = env.V0, DIR = env.DIR, ID = env.ID || "dbts_b1-q8-g8";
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
};
// Units: [label, tree, query]. AA is the parent again, the noise rule's A/A arm; N the head under its default preset.
// METRICS=1 adds ?metrics=1 and records, after each step of S's forward pass, the panel's frames decoded ahead.
const METRICS = env.METRICS === "1" ? "&metrics=1" : "";
// TREES="X=tree,...": arm X, another tree under its default, served by its own static host.
const TREES = Object.fromEntries((env.TREES || "").split(",").filter(Boolean).map((t) => t.split("=")));
const UNITS = (env.ARMS || "P,V").split(",").map((u) => ({
  P: ["P", "parent", ""], AA: ["AA", "parent", ""], V: ["V", "v0", "&window=v0"], F: ["F", "parent", "&fill=0"], N: ["N", "v0", ""],
})[u] ?? (TREES[u] && [u, u, ""])).map(([label, tree, query]) => [label, tree, query + METRICS]);
const { order } = await import(path.join(V0, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;
// §12.6: the frame jumped to, and ms after the decode part's fill (on demand: after frame 0 is shown); S, a pass to
// the last frame and back, one step each `DWELL_MS` after its frame is shown (WINDOW-WHOLE-GROUPS-MEASURE's pace).
const DWELL_MS = Number(env.DWELL_MS || 300);
const up = (from, to) => Array.from({ length: to - from }, (_, k) => from + 1 + k);
const down = (from, to) => up(to, from).reverse().map((i) => i - 1);
/** From frame 0, `count` legs of `len` steps, back and forth. */
const legs = (len, count) => Array.from({ length: count }, (_, k) => (k % 2 ? down(len, 0) : up(0, len))).flat();
// Paths from frame 0, one step each `dwell` ms after its frame is shown; `stops`, a longer wait after the step at that index.
const CELLS = {
  J1: { to: N - 1, afterMs: 500 }, J2: { to: N - 1, afterMs: 15000 }, J3: { to: 20, afterMs: 2000 }, S: { afterMs: 500, scroll: true },
  F300: { afterMs: 500, path: [...up(0, N - 1), ...down(N - 1, 0)], dwell: 300 },
  F40: { afterMs: 500, path: [...up(0, N - 1), ...down(N - 1, 0)], dwell: 40 },
  L12: { afterMs: 500, path: legs(12, 6), dwell: 40 },
  L20: { afterMs: 500, path: legs(20, 6), dwell: 40 },
  STOP: { afterMs: 500, path: [...up(0, 24), ...down(24, 0)], dwell: 40, stops: { 23: 3000 } },
};
const RUN = path.join(V0, "target/window-v0-jump");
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

// PR 468 touches no server file: one pair of servers, one static host per tree.
const cert = JSON.parse(readFileSync(path.join(V0, "client/dev-transport.json"))).cert_sha256;
for (const [name, port] of [["lossy", 5433], ["exact", 5434]]) {
  writeFileSync(path.join(RUN, `${name}-transport.json`), JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: cert }));
}
const SERVER = path.join(V0, "target/release/series-server");
const certArgs = ["--cert-pem", path.join(V0, "server/dev-cert/cert.pem"), "--key-pem", path.join(V0, "server/dev-cert/key.pem")];
const servers = [
  run("taskset", ["-c", "0-2", SERVER, "--port", "4433", "--series", path.join(DIR, `${ID}.sbnd`), ...certArgs], V0, path.join(RUN, "lossy.log")),
  run("taskset", ["-c", "0-2", SERVER, "--port", "4434", "--series", path.join(DIR, `${EXACT}.sbnd`), ...certArgs], V0, path.join(RUN, "exact.log")),
];
const HOSTS = { parent: [PARENT, 8765], v0: [V0, 8766], ...Object.fromEntries(Object.entries(TREES).map(([u, root], k) => [u, [root, 8767 + k]])) };
const hosts = Object.entries(HOSTS).map(([name, [root, port]]) => run("taskset", ["-c", "0-2", "python3", "server/dev-server.py", "--port", String(port),
  "--metadata", path.join(DIR, `${ID}.metadata.json`), "--transport", path.join(RUN, "lossy-transport.json"),
  "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`), "--exact-transport", path.join(RUN, "exact-transport.json")],
  root, path.join(RUN, `host-${name}.log`)));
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
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, have: m.have, fillMs: m.fillMs, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

async function visit(unit, form, cell) {
  const [label, tree, query] = unit;
  const relay = run("taskset", ["-c", RELAY_CPU, "chrt", "-f", "50", "python3", path.join(V0, "lab/scripts/link_impair.py"), "--self-timing",
    "--udp", "5433:4433", "--udp", "5434:4434", "--tcp", `9700:${HOSTS[tree][1]}`, ...FORMS[form]], V0);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const browser = await chromium.launch();
  const row = { label, form, cell, id: ID };
  const { to, afterMs } = CELLS[cell];
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.goto(`http://127.0.0.1:9700/?view=worker${query}`, { waitUntil: "commit" });
    const onDemand = query.includes("fill=0");
    // The clock's start: the decode part filled (a progress event with fillMs), or on demand frame 0 shown.
    const started = await page.waitForFunction((onDemand) => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const s = onDemand ? e.find((x) => x.type === "shown" && x.i === 0) : e.find((x) => x.type === "progress" && x.fillMs != null);
      return s && { t: s.t, fillMs: s.fillMs ?? null };
    }, onDemand, { timeout: 180000, polling: 20 }).then((h) => h.jsonValue());
    if (started.error) throw new Error(started.error);
    row.firstShown = await page.evaluate(() => globalThis.__events.find((x) => x.type === "shown")?.t);
    // REQUESTS=1: each static fetch's start and end on the page's clock, to see where an opening waits.
    if (env.REQUESTS === "1") row.res = await page.evaluate(() => performance.getEntriesByType("resource").map((r) => [r.name.replace(/^https?:..[^/]+/, ""), Math.round(r.startTime), Math.round(r.responseEnd)]));
    row.fillMs = started.fillMs;
    row.decodePartAt = started.t;
    const path = CELLS[cell].path ?? (CELLS[cell].scroll ? [...Array(N).keys()].slice(1).concat([...Array(N - 1).keys()].reverse()) : [to]);
    const r = await page.evaluate(async ({ start, afterMs, path, dwell, stops }) => {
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
      const ahead = [];
      const panel = document.getElementById("metrics");
      for (const [k, to] of path.entries()) {
        const s = await go(to);
        if (s.error) return s;
        steps.push(Math.round(s.jumpMs));
        await new Promise((ok) => setTimeout(ok, stops[k] ?? dwell));
        if (panel && !panel.hidden && k < path.length / 2) ahead.push(Number(panel.textContent.match(/window: (\d+) ahead/)?.[1] ?? NaN));
      }
      return { steps, ahead };
    }, { start: started.t, afterMs, path, dwell: CELLS[cell].dwell ?? DWELL_MS, stops: CELLS[cell].stops ?? {} });
    if (CELLS[cell].path) row.path = path;
    if (r.error) throw new Error(r.error);
    Object.assign(row, r);
    await page.waitForTimeout(1000);
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.close();
  }
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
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
      process.stderr.write(`${k} ${form} ${cell} ${row.label}: fill ${row.fillMs?.toFixed?.(0)} jump ${row.jumpMs?.toFixed?.(0)} ms ${row.void ? "VOID " : ""}${row.error ?? ""}\n`);
      prev = row.label;
    }
  }
}
stopAll();
process.exit(0);
