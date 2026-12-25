// Today's messages against the want on the wire, viewer against viewer, through one relay a visit: the far jump's rig
// (lab/far-jump/run.mjs) with two links, one series and the server's written tally. docs/transport/evidence/want-on-the-wire.md
//
//   BASE=tree DIR=series-dir ARMS=A,C,C+,A+ CELLS=JUMP,RETURN,SCROLL LINKS=r40,r150 RUNS=4 OUT=rows.jsonl \
//     NODE_PATH=$(npm root -g) node lab/want-message/run.mjs
import { spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const BASE = env.BASE, DIR = env.DIR;
const CELLS_ASKED = (env.CELLS || "JUMP,RETURN,SCROLL").split(",");
const LINKS_ASKED = (env.LINKS || "r40,r150").split(",");
const RUNS = Number(env.RUNS || 4), FIRST = Number(env.FIRST || 0);
const OUT = env.OUT || "rows.jsonl";
const CPU = env.CPU || "0-2", RELAY_CPU = env.RELAY_CPU || "3";
// One way half the round trip, 20 Mbit/s each way, a queue of 100 ms at that rate, no loss.
const LINKS = {
  r40: ["--delay-ms", "20", "--rate-kbit", "20000", "--queue-pkts", "170"],
  r150: ["--delay-ms", "75", "--rate-kbit", "20000", "--queue-pkts", "170"],
};
// The send window, in bytes, an arm with `+` is served with on each link: the addendum's.
const WINDOW = JSON.parse(env.WINDOW || '{"r40": 162500, "r150": 1750000}');
const opts = (o) => `&opts=${encodeURIComponent(JSON.stringify(o))}`;
// `A4` is today's fixed depth; `A` and `L`, the depth by the link (docs/client/evidence/ask-depth-by-link.md on claude/ask-depth-by-link).
// `F4`, `F2`, `F1`: the depth by the link with its floor at 4, 2, 1 once timed (docs/client/evidence/ask-depth-by-link.md §The floor).
const ARMS = { A: "", L: "", A4: opts({ askDepth: 4 }), F4: opts({ askFloor: 4 }), F2: opts({ askFloor: 2 }), F1: opts({ askFloor: 1 }), C: opts({ wantOnWire: true }), "C+": opts({ wantOnWire: "lessArriving" }), "A+": "" };
const UNITS = (env.ARMS || "A,C").split(",");
const { order } = await import(path.join(BASE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, "metadata.json")));
const N = meta.frameCount;
const up = (from, to) => Array.from({ length: to - from }, (_, k) => from + 1 + k);
// `afterMs` after the decode part is held; one step each `dwell` ms after its frame is shown.
const CELLS = {
  JUMP: { afterMs: 500, path: [N - 1], dwell: 0 },
  RETURN: { afterMs: 3000, path: [...up(0, 30), 3], dwell: 100 },
  SCROLL: { afterMs: 3000, path: up(0, N - 1), dwell: 100 },
  // The far jump, then down its window at once: the window is asked as asks, and their depth sets its wait.
  DOWN: { afterMs: 3000, path: Array.from({ length: 15 }, (_, k) => N - 1 - k), dwell: 0 },
  // A scroll up a third of the series, then the far jump: what the jump waits behind while the depth's frames are owed.
  "SCROLL-JUMP": { afterMs: 3000, path: [...up(0, 16), N - 1], dwell: 100 },
};
const RUN = path.join(BASE, "target/want-message");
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

// One static host for every arm.
const cert = JSON.parse(readFileSync(path.join(BASE, "client/dev-transport.json"))).cert_sha256;
writeFileSync(path.join(RUN, "transport.json"), JSON.stringify({ wt_url: "https://127.0.0.1:5433/", cert_sha256: cert }));
// One server for today's window and one a link for the arms with `+`, the same binary.
const SERVERS = { "": 4433, ...Object.fromEntries(LINKS_ASKED.map((l, k) => [l, 4434 + k])) };
const serverLog = (key) => path.join(RUN, `server${key && "-" + key}.log`);
const servers = Object.entries(SERVERS).map(([key, port]) => {
  writeFileSync(serverLog(key), "");
  const lever = key ? ["--send-window-bytes", String(WINDOW[key])] : [];
  return run("taskset", ["-c", CPU, path.join(BASE, "target/release/series-server"), "--port", String(port), "--series", path.join(DIR, "series.sbnd"),
    "--cert-pem", path.join(BASE, "server/dev-cert/cert.pem"), "--key-pem", path.join(BASE, "server/dev-cert/key.pem"), ...lever], BASE, serverLog(key));
});
const host = run("taskset", ["-c", CPU, "python3", "server/dev-server.py", "--port", "8765", "--metadata", path.join(DIR, "metadata.json"),
  "--transport", path.join(RUN, "transport.json")], BASE, path.join(RUN, "host.log"));
await Promise.all([...servers.map((s) => ready(s, /transport=/)), ready(host, /port=87/)]);

/** The view worker's events as the page hears them; its telemetry reply kept apart. */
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
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, fillMs: m.fillMs, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

/** The downloader's frames taken and messages sent so far. */
const telemetry = (page) => page.evaluate(async () => {
  globalThis.__telemetry = null;
  globalThis.__view.postMessage({ kind: "telemetry", id: 1e9 });
  for (let k = 0; k < 500 && !globalThis.__telemetry; k++) await new Promise((ok) => setTimeout(ok, 10));
  const m = globalThis.__telemetry;
  const v = m?.value ?? m?.result ?? m;
  return v && JSON.parse(JSON.stringify({ arrivals: v.arrivals, sent: v.sent, askDepth: v.askDepth }));
});

/** The server's tally of each session that ended past `from` in its log, once one has: up to 90 s, as a session whose browser
 *  was killed ends at the idle timeout. */
async function written(log, from) {
  for (let k = 0; k < 900; k++) {
    const lines = readFileSync(log, "utf8").slice(from).replace(/\x1b\[[0-9;]*m/g, "").split("\n").filter((l) => l.includes("session written"));
    const field = (l, key) => Number(l.match(new RegExp(` ${key}=(\\d+)`))?.[1]);
    if (lines.length) return lines.map((l) => ({ frames: field(l, "frames"), bytes: field(l, "bytes"), framesTwice: field(l, "frames_twice"), bytesTwice: field(l, "bytes_twice") }));
    await new Promise((ok) => setTimeout(ok, 100));
  }
  return null;
}

async function visit(arm, link, cell) {
  const key = arm.endsWith("+") ? link : "";
  const log = serverLog(key);
  const relay = run("taskset", ["-c", RELAY_CPU, "python3", path.join(BASE, "lab/scripts/link_impair.py"), "--self-timing",
    "--udp", `5433:${SERVERS[key]}`, "--tcp", "9700:8765", ...LINKS[link]], BASE);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const logFrom = readFileSync(log, "utf8").length;
  const browser = await chromium.launch();
  const row = { arm, link, cell, sendWindow: WINDOW[key] ?? null };
  const c = CELLS[cell];
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.goto(`http://127.0.0.1:9700/?view=worker${ARMS[arm]}`, { waitUntil: "commit" });
    const started = await page.waitForFunction(() => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const s = e.find((x) => x.type === "progress" && x.fillMs != null);
      return s && { t: s.t, fillMs: s.fillMs };
    }, null, { timeout: 180000, polling: 20 }).then((h) => h.jsonValue());
    if (started.error) throw new Error(started.error);
    row.fillMs = started.fillMs;
    await page.evaluate(({ start, afterMs }) => new Promise((ok) => setTimeout(ok, start + afterMs - performance.now())), { start: started.t, afterMs: c.afterMs });
    row.before = await telemetry(page);
    const r = await page.evaluate(async ({ path, dwell }) => {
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
          if (e.some((x) => x.type === "shown" && x.i === to && x.t >= t0)) return { ms: performance.now() - t0 };
          if (performance.now() - t0 > 60000) return { error: `${to}: no paint in 60 s` };
        }
      };
      const steps = [];
      for (const to of path) {
        const s = await go(to);
        if (s.error) return s;
        steps.push(Math.round(s.ms));
        await new Promise((ok) => setTimeout(ok, dwell));
      }
      return { steps };
    }, { path: c.path, dwell: c.dwell });
    if (r.error) throw new Error(r.error);
    row.steps = r.steps;
    await page.waitForTimeout(1000);
    row.telemetry = await telemetry(page);
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.close();
  }
  // Before the relay goes, so the browser's close reaches the server and the session's tally is this visit's.
  row.written = await written(log, logFrom);
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  row.void = /VOID/.test(tally);
  row.relay = tally.match(/self-timing[^\n]*/)?.[0];
  return row;
}

for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const link of LINKS_ASKED) {
    for (const cell of CELLS_ASKED) {
      let prev = null;
      for (const arm of order(UNITS, k)) {
        const row = { round: k, prev, t: new Date().toISOString(), ...(await visit(arm, link, cell)) };
        appendFileSync(OUT, JSON.stringify(row) + "\n");
        const w = row.written?.[0];
        process.stderr.write(`${k} ${link} ${cell} ${arm}: fill ${row.fillMs?.toFixed?.(0)} last ${row.steps?.at(-1)} written ${w?.bytes} twice ${w?.bytesTwice} sent ${JSON.stringify(row.telemetry?.sent)} ${row.void ? "VOID " : ""}${row.error ?? ""}\n`);
        prev = arm;
      }
    }
  }
}
stopAll();
process.exit(0);
