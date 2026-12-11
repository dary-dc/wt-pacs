// READ-AHEAD-O1: the presets read-ahead, window and on demand on the release's ranked streams, through the relay of
// lab/window-v0/jump.mjs; every arm's clock starts at frame 0 shown. lab/read-ahead/README.md
//
//   TREE=tree DIR=demo-series ID=dbts_b1-q8-g8 FORMS=LTE CELLS=J1,RT,S,X RUNS=5 OUT=rows.jsonl \
//     NODE_PATH=$(npm root -g) taskset -c 0-2 node run.mjs
// TREE's server is built with lab/ranked-deep-cause/log.patch, so each visit's frames written are read into its row;
// SERVER_BIN replaces it (the intervention: an ask at a fill's rank).
import { spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const TREE = env.TREE, DIR = env.DIR, ID = env.ID || "dbts_b1-q8-g8";
const FORMS_ASKED = (env.FORMS || "LTE").split(",");
const CELLS_ASKED = (env.CELLS || "J1").split(",");
const RUNS = Number(env.RUNS || 5), FIRST = Number(env.FIRST || 0);
const OUT = env.OUT || "rows.jsonl";
const RELAY_CPU = env.RELAY_CPU || "3";
const ge = (mean) => { const r = 100 / 3.5, m = mean / 100; return ["--loss-model", "ge", "--ge-p", (m * r / (1 - m)).toFixed(5), "--ge-r", r.toFixed(4)]; };
// lab/window-v0/jump.mjs's forms and lab/ranked-deep-cause/run.mjs's DEEP18.
const FORMS = {
  CLEAN: ["--delay-ms", "1", "--rate-kbit", "90000", "--queue-pkts", "300"],
  LTE: ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"],
  LOSS: ["--delay-ms", "20", "--rate-kbit", "20000", "--queue-pkts", "200", ...ge(1)],
  DEEP18: ["--delay-ms", "23", "--rate-kbit", "18000", "--queue-ms", "800"],
};
// Arms are presets; AA is read-ahead again, the noise rule's A/A arm.
const QUERY = { F: "&preset=on-demand", P: "&preset=window", V: "&preset=read-ahead", AA: "&preset=read-ahead" };
const ARMS = (env.ARMS || "P,AA,V,F").split(",");
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { readSession } = await import(path.join(TREE, "lab/ranked-deep-cause/session.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;
// Pace of lab/modes/run.mjs (claude/modes-one) for RT, of lab/window-v0/jump.mjs for S. Times in ms after frame 0 shown.
const STEP_MS = 106, CAP_MS = 5000, DWELL_MS = 300;
// K1: the far jump at KAFTER's ms for the form ("LTE:2000,..."), set past window's decode part so read-ahead's keep part runs.
const KAFTER = Object.fromEntries((env.KAFTER || "").split(",").filter(Boolean).map((p) => p.split(":")).map(([f, ms]) => [f, Number(ms)]));
const CELLS = { J1: { afterMs: 500 }, K1: { afterMs: KAFTER }, RT: { afterMs: 500 }, S: { afterMs: 500 }, X: { afterMs: 1000 }, FILL: {} };
const RUN = path.join(TREE, "target/read-ahead");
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
for (const [name, port] of [["lossy", 5433], ["exact", 5434]]) {
  writeFileSync(path.join(RUN, `${name}-transport.json`), JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: cert }));
}
const certArgs = ["--cert-pem", path.join(TREE, "server/dev-cert/cert.pem"), "--key-pem", path.join(TREE, "server/dev-cert/key.pem")];
const LOG = { lossy: path.join(RUN, "lossy.log"), exact: path.join(RUN, "exact.log") };
const servers = [[4433, ID, "lossy"], [4434, EXACT, "exact"]].map(([port, id, name]) =>
  run("taskset", ["-c", "0-2", env.SERVER_BIN ?? path.join(TREE, "target/release/series-server"), "--port", String(port), "--series", path.join(DIR, `${id}.sbnd`), ...certArgs],
    TREE, LOG[name], { RUST_LOG: "series_server::transport::link=debug" }));
const host = run("taskset", ["-c", "0-2", "python3", "server/dev-server.py", "--port", "8765",
  "--metadata", path.join(DIR, `${ID}.metadata.json`), "--transport", path.join(RUN, "lossy-transport.json"),
  "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`), "--exact-transport", path.join(RUN, "exact-transport.json")],
  TREE, path.join(RUN, "host.log"));
await Promise.all([...servers.map((s) => ready(s, /transport=/)), ready(host, /port=87/)]);

/** The view worker's events as the page hears them, on the page's clock. */
function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, exact: m.exact, fillMs: m.fillMs, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

/** Steps the slider by `plan` ({ to, at } on the page's clock); `hold` waits for the step's paint, `dwell` paces from it. */
async function drive({ plan, cap, dwell }) {
  const el = document.getElementById("slice");
  const steps = [];
  let shift = 0;
  for (const { to, at, hold } of plan) {
    const due = dwell == null ? at + shift : performance.now();
    await new Promise((ok) => setTimeout(ok, Math.max(0, due - performance.now())));
    const t = performance.now();
    el.value = String(to);
    el.dispatchEvent(new Event("input"));
    steps.push({ to, at: t });
    if (hold || dwell != null) {
      while (!globalThis.__events.some((x) => x.type === "shown" && x.i === to && x.t >= t) && performance.now() - t < cap) {
        await new Promise((ok) => setTimeout(ok, 2));
      }
      shift = Math.max(shift, performance.now() - (dwell == null ? at : t));
      if (dwell != null) await new Promise((ok) => setTimeout(ok, dwell));
    }
  }
  return steps;
}

/** Each step's wait: to its first `shown`, else (passed) to the next step; a pass's last step capped. */
function waits(steps, events, last) {
  return steps.map((s, k) => {
    const shown = events.find((x) => x.type === "shown" && x.i === s.to && x.t >= s.at)?.t;
    const end = last(k) ? s.at + CAP_MS : steps[k + 1].at;
    return shown !== undefined && shown < end ? { ms: shown - s.at, passed: false } : { ms: end - s.at, passed: true };
  });
}
const total = (ws) => Math.round(ws.reduce((a, w) => a + w.ms, 0));
const passed = (ws) => ws.filter((w) => w.passed).length;

/** RT: lab/modes/run.mjs's reading, 37 steps forward one frame each, then 15 back. */
function readingPlan(start) {
  const r = Array.from({ length: 37 }, (_, k) => ({ to: k + 1, at: start + k * STEP_MS, hold: k === 36 }));
  const t0 = start + 37 * STEP_MS;
  return [...r, ...Array.from({ length: 15 }, (_, k) => ({ to: 36 - k, at: t0 + k * STEP_MS, hold: k === 14 }))];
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

async function visit(label, form, cell) {
  const from = { lossy: size(LOG.lossy), exact: size(LOG.exact) };
  const relay = run("taskset", ["-c", RELAY_CPU, "chrt", "-f", "50", "python3", path.join(TREE, "lab/scripts/link_impair.py"), "--self-timing",
    "--udp", "5433:4433", "--udp", "5434:4434", "--tcp", "9700:8765", ...FORMS[form]], TREE);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const browser = await chromium.launch();
  const row = { label, preset: QUERY[label].split("=")[1], form, cell, id: ID };
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.goto(`http://127.0.0.1:9700/?view=worker${QUERY[label]}`, { waitUntil: "commit" });
    // The one clock every preset has: frame 0 shown.
    const first = await page.waitForFunction(() => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const s = e.find((x) => x.type === "shown" && x.i === 0);
      return s && { t: s.t };
    }, null, { timeout: 180000, polling: 10 }).then((h) => h.jsonValue());
    if (first.error) throw new Error(first.error);
    row.firstShown = Math.round(first.t);
    const after = CELLS[cell].afterMs;
    const start = first.t + (typeof after === "object" ? after[form] : after ?? 0);
    if (cell === "FILL") {
      // The decode part held: the first progress event carrying fillMs.
      row.fillAfterFirst = await page.waitForFunction((t0) => {
        const s = globalThis.__events.find((x) => x.fillMs != null);
        return s && s.t - t0;
      }, first.t, { timeout: 120000, polling: 10 }).then((h) => h.jsonValue());
    } else if (cell === "J1" || cell === "K1" || cell === "S") {
      if (Number.isNaN(start)) throw new Error(`no KAFTER for ${form}`);
      const plan = cell !== "S" ? [{ to: N - 1, at: start, hold: true }]
        : [...[...Array(N).keys()].slice(1), ...[...Array(N - 1).keys()].reverse()].map((to, k) => ({ to, at: k ? 0 : start }));
      const steps = await page.evaluate(drive, { plan, cap: 60000, dwell: cell === "S" ? DWELL_MS : null });
      const events = await page.evaluate(() => globalThis.__events);
      const ms = steps.map((s) => events.find((x) => x.type === "shown" && x.i === s.to && x.t >= s.at)?.t - s.at);
      if (ms.some((m) => !(m >= 0))) throw new Error(`no paint for ${steps.find((_, k) => !(ms[k] >= 0)).to}`);
      if (cell !== "S") row.jumpMs = ms[0];
      else Object.assign(row, { steps: ms.map(Math.round), sMs: Math.round(ms.reduce((a, m) => a + m, 0)) });
    } else if (cell === "RT") {
      const plan = readingPlan(start);
      const steps = await page.evaluate(drive, { plan, cap: CAP_MS, dwell: null });
      await page.waitForTimeout(500);
      const events = await page.evaluate(() => globalThis.__events);
      const ws = waits(steps, events, (k) => k === 36 || k === 51);
      const [r, t] = [ws.slice(0, 37), ws.slice(37)];
      Object.assign(row, { rMs: total(r), rPassed: passed(r), tMs: total(t), tPassed: passed(t) });
    } else if (cell === "X") {
      const r = await page.evaluate(async (start) => {
        const el = document.getElementById("lossless");
        await new Promise((ok) => setTimeout(ok, Math.max(0, start - performance.now())));
        while (el.hidden && performance.now() - start < 30000) await new Promise((ok) => setTimeout(ok, 5));
        if (el.hidden) return { error: "lossless button hidden 30 s after frame 0 + 1 s" };
        const press = performance.now();
        el.click();
        for (;;) {
          const s = globalThis.__events.find((x) => x.type === "shown" && x.exact === true && x.t >= press);
          if (s) return { pressDelay: Math.round(press - start), xMs: s.t - press, xFrame: s.i };
          const bad = globalThis.__events.find((x) => x.type === "failed" && x.t >= press);
          if (bad) return { error: `${bad.scope}: ${bad.reason}` };
          if (performance.now() - press > 60000) return { error: "no exact paint in 60 s" };
          await new Promise((ok) => setTimeout(ok, 2));
        }
      }, start);
      if (r.error) throw new Error(r.error);
      Object.assign(row, r);
    }
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    // Leaving the page closes its sessions through the relay, so each server logs its session's end.
    await browser.contexts()[0]?.pages()[0]?.goto("about:blank").catch(() => {});
    await new Promise((ok) => setTimeout(ok, 300));
    await browser.close();
  }
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  const { written, ...server } = await sessionOf(LOG.lossy, from.lossy);
  row.server = { ...server, written: cell === "J1" || cell === "K1" ? written : undefined };
  row.void = /VOID/.test(tally);
  row.udp = tally.match(/udp :\d+ [^\n]*/g);
  return row;
}

for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const form of FORMS_ASKED) for (const cell of CELLS_ASKED) {
    let prev = null;
    for (const label of order(ARMS, k)) {
      const row = { round: k, prev, t: new Date().toISOString(), ...(await visit(label, form, cell)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      const m = row.jumpMs ?? row.sMs ?? row.rMs ?? row.xMs ?? row.fillAfterFirst;
      process.stderr.write(`${k} ${form} ${cell} ${label}: ${m?.toFixed?.(0)} ms ${row.void ? "VOID " : ""}${row.error ?? ""}\n`);
      prev = label;
    }
  }
}
stopAll();
process.exit(0);
