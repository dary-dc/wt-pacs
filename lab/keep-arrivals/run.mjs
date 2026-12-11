// KEEP-ARRIVALS-BUILD's reading: per jump, the frames thrown away unread and the bytes asked again, per preset and link
// form, through the relay of lab/window-v0/jump.mjs. TREE carries lab/keep-arrivals/count.patch. lab/keep-arrivals/README.md
//
//   TREE=tree DIR=demo-series ID=dbts_b1-q8-g8 FORMS=LTE CELLS=J1,J3 RUNS=3 OUT=rows.jsonl \
//     NODE_PATH=$(npm root -g) taskset -c 0-2 node run.mjs
import { spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const TREE = env.TREE, DIR = env.DIR, ID = env.ID || "dbts_b1-q8-g8";
const FORMS_ASKED = (env.FORMS || "LTE").split(",");
const CELLS_ASKED = (env.CELLS || "J1,J3").split(",");
const RUNS = Number(env.RUNS || 3), FIRST = Number(env.FIRST || 0);
const OUT = env.OUT || "rows.jsonl";
const ge = (mean) => { const r = 100 / 3.5, m = mean / 100; return ["--loss-model", "ge", "--ge-p", (m * r / (1 - m)).toFixed(5), "--ge-r", r.toFixed(4)]; };
// lab/window-v0/jump.mjs's forms, and lab/ranked-deep-cause/run.mjs's DEEP18.
const FORMS = {
  CLEAN: ["--delay-ms", "1", "--rate-kbit", "90000", "--queue-pkts", "300"],
  LTE: ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"],
  LOSS: ["--delay-ms", "20", "--rate-kbit", "20000", "--queue-pkts", "200", ...ge(1)],
  DEEP18: ["--delay-ms", "23", "--rate-kbit", "18000", "--queue-ms", "800"],
};
// ARMS: presets, or with TREES="P=tree,N=tree" arms "P:read-ahead,AA:read-ahead,N:read-ahead" (AA: P again, the A/A arm).
const ARMS = (env.ARMS || "on-demand,window,read-ahead,whole-series").split(",");
const TREES = Object.fromEntries((env.TREES || "").split(",").filter(Boolean).map((t) => t.split("=")));
TREES.AA ??= TREES.P;
const portOf = Object.fromEntries(Object.keys(TREES).map((u, k) => [u, 8766 + k]));
portOf.AA = portOf.P;
const QUERY = { "on-demand": "&fill=0", window: "", "read-ahead": "&window=v0", "whole-series": "&preset=whole-series" };
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;
const CELLS = { J1: { to: N - 1, afterMs: 500 }, J3: { to: 20, afterMs: 2000 } };
const RUN = path.join(TREE, "target/keep-arrivals");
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

const cert = JSON.parse(readFileSync(path.join(TREE, "client/dev-transport.json"))).cert_sha256;
for (const [name, port] of [["lossy", 5433], ["exact", 5434]]) {
  writeFileSync(path.join(RUN, `${name}-transport.json`), JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: cert }));
}
const SERVER = path.join(TREE, "target/release/series-server");
const certArgs = ["--cert-pem", path.join(TREE, "server/dev-cert/cert.pem"), "--key-pem", path.join(TREE, "server/dev-cert/key.pem")];
const servers = [
  run("taskset", ["-c", "0-2", SERVER, "--port", "4433", "--series", path.join(DIR, `${ID}.sbnd`), ...certArgs], TREE, path.join(RUN, "lossy.log")),
  run("taskset", ["-c", "0-2", SERVER, "--port", "4434", "--series", path.join(DIR, `${EXACT}.sbnd`), ...certArgs], TREE, path.join(RUN, "exact.log")),
];
const serve = (root, port) => run("taskset", ["-c", "0-2", "python3", "server/dev-server.py", "--port", String(port),
  "--metadata", path.join(DIR, `${ID}.metadata.json`), "--transport", path.join(RUN, "lossy-transport.json"),
  "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`), "--exact-transport", path.join(RUN, "exact-transport.json")],
  root, path.join(RUN, `host-${port}.log`));
const hosts = [serve(TREE, 8765), ...Object.entries(TREES).filter(([u]) => u !== "AA").map(([u, root]) => serve(root, portOf[u]))];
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
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, fillMs: m.fillMs, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

async function visit(unit, form, cell) {
  const [tree, arm] = unit.includes(":") ? unit.split(":") : [null, unit];
  const relay = run("taskset", ["-c", "3", "chrt", "-f", "50", "python3", path.join(TREE, "lab/scripts/link_impair.py"), "--self-timing",
    "--udp", "5433:4433", "--udp", "5434:4434", "--tcp", `9700:${portOf[tree] ?? 8765}`, ...FORMS[form]], TREE);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const browser = await chromium.launch();
  const row = { arm: unit, form, cell, id: ID };
  const { to, afterMs } = CELLS[cell];
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    const workers = [];
    page.on("worker", (w) => workers.push(w));
    await page.addInitScript(watch);
    await page.goto(`http://127.0.0.1:9700/?view=worker${QUERY[arm]}`, { waitUntil: "commit" });
    const onDemand = arm === "on-demand";
    const started = await page.waitForFunction((onDemand) => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const s = onDemand ? e.find((x) => x.type === "shown" && x.i === 0) : e.find((x) => x.type === "progress" && x.fillMs != null);
      return s && { t: s.t };
    }, onDemand, { timeout: 180000, polling: 20 }).then((h) => h.jsonValue());
    if (started.error) throw new Error(started.error);
    const r = await page.evaluate(async ({ start, afterMs, to }) => {
      await new Promise((ok) => setTimeout(ok, start + afterMs - performance.now()));
      const el = document.getElementById("slice");
      const t0 = performance.now();
      el.value = String(to);
      el.dispatchEvent(new Event("input"));
      for (;;) {
        await new Promise((ok) => setTimeout(ok, 2));
        const e = globalThis.__events;
        const bad = e.find((x) => x.type === "failed" && x.t >= t0);
        if (bad) return { error: `${bad.scope}: ${bad.reason}` };
        if (e.some((x) => x.type === "shown" && x.i === to && x.t >= t0)) return { jumpAt: performance.timeOrigin + t0, jumpMs: performance.now() - t0 };
        if (performance.now() - t0 > 60000) return { error: `${to}: no paint in 60 s` };
      }
    }, { start: started.t, afterMs, to });
    if (r.error) throw new Error(r.error);
    Object.assign(row, r);
    // What is still on the wire lands, or is dropped, after the jump's paint.
    await page.waitForTimeout(Number(env.SETTLE_MS || 8000));
    row.workers = [];
    for (const w of workers) row.workers.push(await w.evaluate(() => globalThis.__arrivals ?? null).catch(() => null));
    row.workers = row.workers.filter(Boolean);
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.close();
  }
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  row.void = /VOID/.test(tally);
  row.relay = tally.match(/self-timing[^\n]*/)?.[0];
  return row;
}

for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const form of FORMS_ASKED) for (const cell of CELLS_ASKED) {
    for (const arm of order(ARMS, k)) {
      const row = { round: k, t: new Date().toISOString(), ...(await visit(arm, form, cell)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      process.stderr.write(`${k} ${form} ${cell} ${arm}: jump ${row.jumpMs?.toFixed?.(0)} ms, ${row.workers?.map((w) => w.length).join("/")} records ${row.void ? "VOID " : ""}${row.error ?? ""}\n`);
    }
  }
}
stopAll();
process.exit(0);
