// MODES-ONE-RUN: docs/design/modes.md §6's cells, arms interleaved by lab/order.mjs, a fresh browser a visit, through one
// relay that carries both planes. Built from lab/window-v0/jump.mjs; one JSON row a visit, appended as it lands.
//
//   PARENT=tree DIR=demo-series ID=dbts_b1-q8-g1 FORMS=LTE,LOSS,CLEAN CELLS=RT,B ARMS=P,AA,F,V RUNS=15 OUT=rows.jsonl \
//     NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/modes/run.mjs
import { spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const PARENT = env.PARENT, DIR = env.DIR, ID = env.ID;
const FORMS_ASKED = (env.FORMS || "LTE").split(",");
const CELLS_ASKED = (env.CELLS || "RT").split(",");
const RUNS = Number(env.RUNS || 9), FIRST = Number(env.FIRST || 0);
const OUT = env.OUT || "modes.jsonl";
const RELAY_CPU = env.RELAY_CPU || "3";
const ge = (mean) => { const r = 100 / 3.5, m = mean / 100; return ["--loss-model", "ge", "--ge-p", (m * r / (1 - m)).toFixed(5), "--ge-r", r.toFixed(4)]; };
// lab/window-v0/jump.mjs's FORMS: one-way delay ms, kbit/s, queue packets; LTE without its blackout.
const FORMS = {
  CLEAN: ["--delay-ms", "1", "--rate-kbit", "90000", "--queue-pkts", "300"],
  LTE: ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"],
  LOSS: ["--delay-ms", "20", "--rate-kbit", "20000", "--queue-pkts", "200", ...ge(1)],
};
const ARMS = { P: ["P", ""], AA: ["AA", ""], F: ["F", "&fill=0"], V: ["V", "&window=v0"], H: ["H", "&headfirst=1"] };
const UNITS = (env.ARMS || "P,AA,F,V").split(",").map((a) => ARMS[a]);
const { order } = await import(path.join(PARENT, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;
const FPS = meta.frameTimeMs ? 1000 / meta.frameTimeMs : meta.cineRate ?? 10;
// §6.3: a reader's step period, the last step's cap, the burst's pace.
const STEP_MS = 106, CAP_MS = 5000, BURST_STEP_MS = 40, BURST_REST_MS = 405, CINE_MS = 20000;
// HEAD-FIRST-AGAINST-P's stall: a held slice not shown before the reader leaves it (the last one given a further grace), a cine gap.
const STALL_GRACE_MS = 10000, CINE_STALL_MS = 1000;
const RUN = path.join(PARENT, "target/modes-run");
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

const cert = JSON.parse(readFileSync(path.join(PARENT, "client/dev-transport.json"))).cert_sha256;
for (const [name, port] of [["lossy", 5433], ["exact", 5434]]) {
  writeFileSync(path.join(RUN, `${name}-transport.json`), JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: cert }));
}
const SERVER = path.join(PARENT, "target/release/series-server");
const certArgs = ["--cert-pem", path.join(PARENT, "server/dev-cert/cert.pem"), "--key-pem", path.join(PARENT, "server/dev-cert/key.pem")];
const servers = [
  run("taskset", ["-c", "0-2", SERVER, "--port", "4433", "--series", path.join(DIR, `${ID}.sbnd`), ...certArgs], PARENT, path.join(RUN, "lossy.log")),
  run("taskset", ["-c", "0-2", SERVER, "--port", "4434", "--series", path.join(DIR, `${EXACT}.sbnd`), ...certArgs], PARENT, path.join(RUN, "exact.log")),
];
// Arm H's page from its own tree (lab/modes/headfirst.patch on P), `H_TREE`; the servers are P's for every arm.
const HOSTS = { P: [PARENT, 8765], ...(env.H_TREE && { H: [env.H_TREE, 8766] }) };
const hosts = Object.entries(HOSTS).map(([name, [root, port]]) => run("taskset", ["-c", "0-2", "python3", "server/dev-server.py", "--port", String(port),
  "--metadata", path.join(DIR, `${ID}.metadata.json`), "--transport", path.join(RUN, "lossy-transport.json"),
  "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`), "--exact-transport", path.join(RUN, "exact-transport.json")],
  root, path.join(RUN, `host-${name}.log`)));
await Promise.all([...servers.map((s) => ready(s, /transport=/)), ...hosts.map((h) => ready(h, /port=87/))]);

/** The view worker's events as the page hears them, on the epoch clock the workers share. */
function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.timeOrigin + performance.now(), type: m.type, i: m.i, quality: m.quality, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

/** In the page: each step at its due time on the epoch clock, `wait` steps held until their slice is shown or the cap. */
async function drive({ plan, cap }) {
  const now = () => performance.timeOrigin + performance.now();
  const el = document.getElementById("slice");
  const sleepUntil = (t) => new Promise((ok) => setTimeout(ok, Math.max(0, t - now())));
  const shownAfter = (i, t) => globalThis.__events.find((x) => x.type === "shown" && x.i === i && x.t >= t);
  const steps = [];
  let shift = 0;
  for (const { to, at, hold } of plan) {
    await sleepUntil(at + shift);
    const t = now();
    el.value = String(to);
    el.dispatchEvent(new Event("input"));
    steps.push({ to, at: t });
    if (hold) {
      while (!shownAfter(to, t) && now() - t < cap) await new Promise((ok) => setTimeout(ok, 2));
      shift = Math.max(shift, now() - at);
    }
  }
  await sleepUntil(now() + 50);
  return steps;
}

/** §6.3's step wait: to the slice's first `shown` after the step, else (passed) to the next step; a pass's last step capped. */
function waits(steps, events, last) {
  return steps.map((s, k) => {
    const shown = events.find((x) => x.type === "shown" && x.i === s.to && x.t >= s.at)?.t;
    const end = last(k) ? s.at + CAP_MS : steps[k + 1].at;
    return shown !== undefined && shown < end ? { ms: shown - s.at, passed: false } : { ms: end - s.at, passed: true };
  });
}
const total = (ws) => Math.round(ws.reduce((a, w) => a + w.ms, 0));
const passed = (ws) => ws.filter((w) => w.passed).length;

function readingPlan(cell, start) {
  if (cell === "RT") {
    const r = Array.from({ length: 37 }, (_, k) => ({ to: k + 1, at: start + k * STEP_MS, hold: k === 36 }));
    const t0 = start + 37 * STEP_MS;
    const t = Array.from({ length: 15 }, (_, k) => ({ to: 36 - k, at: t0 + k * STEP_MS, hold: k === 14 }));
    return [...r, ...t];
  }
  const plan = [];
  for (let b = 0; b < 4; b++) for (let j = 0; j < 8; j++) {
    plan.push({ to: b * 8 + j + 1, at: start + b * (7 * BURST_STEP_MS + BURST_REST_MS) + j * BURST_STEP_MS, hold: b === 3 && j === 7 });
  }
  return plan;
}

/** C: each frame due from `play`, painted on time when its `shown` lands by its due time plus one period. */
function cineScore(events, playAt, from, to) {
  const period = 1000 / FPS;
  let due = 0, onTime = 0, late = 0;
  for (let k = 0; playAt + k * period < playAt + to; k++) {
    const t = playAt + k * period;
    if (t < playAt + from) continue;
    due += 1;
    const s = events.find((x) => x.type === "shown" && x.i === k % N && x.t >= t - period / 2 && x.t <= t + 2 * period);
    if (s && s.t <= t + period) onTime += 1;
    else if (s) late += 1;
  }
  return { due, onTime, skipped: due - onTime - late, late };
}

async function visit([label, query], form, cell) {
  const relay = run("taskset", ["-c", RELAY_CPU, "chrt", "-f", "50", "python3", path.join(PARENT, "lab/scripts/link_impair.py"), "--self-timing",
    "--udp", "5433:4433", "--udp", "5434:4434", "--tcp", `9700:${(HOSTS[label] ?? HOSTS.P)[1]}`, ...FORMS[form]], PARENT);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const browser = await chromium.launch();
  const row = { label, form, cell, id: ID };
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.goto(`http://127.0.0.1:9700/?view=worker${query}`, { waitUntil: "commit" });
    const first = await page.waitForFunction(() => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const s = e.find((x) => x.type === "shown");
      return s && { t: s.t, origin: performance.timeOrigin };
    }, null, { timeout: 180000, polling: 10 }).then((h) => h.jsonValue());
    if (first.error) throw new Error(first.error);
    row.firstPicture = Math.round(first.t - first.origin);
    if (cell === "RT" || cell === "B") {
      const plan = readingPlan(cell, first.t + (cell === "RT" ? 500 : 3000));
      const steps = await page.evaluate(drive, { plan, cap: CAP_MS });
      const rest = plan.at(-1).to;
      await page.waitForFunction(([i, t]) => globalThis.__events.some((x) => x.type === "shown" && x.i === i && x.t >= t), [rest, steps.at(-1).at],
        { timeout: STALL_GRACE_MS, polling: 10 }).catch(() => {});
      const events = await page.evaluate(() => globalThis.__events);
      const bad = events.find((x) => x.type === "failed");
      if (bad) throw new Error(`${bad.scope}: ${bad.reason}`);
      if (cell === "RT") {
        const ws = waits(steps, events, (k) => k === 36 || k === 51);
        const [r, t] = [ws.slice(0, 37), ws.slice(37)];
        Object.assign(row, { rMs: total(r), rPassed: passed(r), tMs: total(t), tPassed: passed(t) });
      } else {
        const ws = waits(steps, events, (k) => k === 31);
        const ends = ws.filter((_, k) => k % 8 === 7);
        Object.assign(row, { bMs: total(ends), bPassed: passed(ws), bEndsPassed: passed(ends) });
      }
      row.steps = steps.map((s) => Math.round(s.at - steps[0].at));
      row.stall = plan.map((p, k) => ({ ...p, at: steps[k].at, until: k + 1 < steps.length ? steps[k + 1].at : Infinity }))
        .filter((p) => p.hold && !events.some((x) => x.type === "shown" && x.i === p.to && x.t >= p.at && x.t < p.until)).map((p) => p.to);
    } else if (cell === "C") {
      const playAt = await page.evaluate(() => {
        document.getElementById("cine").click();
        return performance.timeOrigin + performance.now();
      });
      await page.waitForTimeout(CINE_MS + 500);
      const events = await page.evaluate(() => globalThis.__events);
      const bad = events.find((x) => x.type === "failed");
      if (bad) throw new Error(`${bad.scope}: ${bad.reason}`);
      row.fps = FPS;
      row.c1 = cineScore(events, playAt, 0, CINE_MS / 2);
      row.c2 = cineScore(events, playAt, CINE_MS / 2, CINE_MS);
      const shown = [playAt, ...events.filter((x) => x.type === "shown" && x.t >= playAt).map((x) => x.t), playAt + CINE_MS];
      row.longestGapMs = Math.round(Math.max(...shown.slice(1).map((t, k) => t - shown[k])));
      row.stall = row.longestGapMs > CINE_STALL_MS ? [row.longestGapMs] : [];
    } else if (cell === "X") {
      const r = await page.evaluate(async (after) => {
        const now = () => performance.timeOrigin + performance.now();
        const el = document.getElementById("lossless");
        await new Promise((ok) => setTimeout(ok, Math.max(0, after - now())));
        while (el.hidden && now() - after < 30000) await new Promise((ok) => setTimeout(ok, 5));
        if (el.hidden) return { error: "lossless button hidden 30 s after first picture + 1 s" };
        const press = now();
        el.click();
        for (;;) {
          const s = globalThis.__events.find((x) => x.type === "shown" && x.i === 0 && x.quality === "lossless" && x.t >= press);
          if (s) return { pressDelay: Math.round(press - after), xMs: Math.round(s.t - press) };
          const bad = globalThis.__events.find((x) => x.type === "failed" && x.t >= press);
          if (bad) return { error: `${bad.scope}: ${bad.reason}` };
          if (now() - press > 60000) return { error: "no lossless paint in 60 s" };
          await new Promise((ok) => setTimeout(ok, 2));
        }
      }, first.t + 1000);
      if (r.error) throw new Error(r.error);
      Object.assign(row, r);
    }
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.close();
  }
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  row.void = /VOID/.test(tally);
  row.udp = tally.match(/udp :\d+ [^\n]*/g);
  return row;
}

for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const form of FORMS_ASKED) for (const cell of CELLS_ASKED) {
    let prev = null;
    for (const unit of order(UNITS, k)) {
      const row = { round: k, prev, t: new Date().toISOString(), ...(await visit(unit, form, cell)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      process.stderr.write(`${k} ${form} ${cell} ${row.label}: first ${row.firstPicture} r ${row.rMs}/${row.rPassed} t ${row.tMs}/${row.tPassed} b ${row.bMs}/${row.bPassed} c ${JSON.stringify(row.c1 ?? "")} x ${row.xMs} ${row.void ? "VOID " : ""}${row.error ?? ""}\n`);
      prev = row.label;
    }
  }
}
stopAll();
process.exit(0);
