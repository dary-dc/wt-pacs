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
const ARMS = { A: "", C: opts({ wantOnWire: true }), "C+": opts({ wantOnWire: "lessArriving" }), "A+": "", "A-bound": "" };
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
};
const RUN = path.join(BASE, "target/want-message");
mkdirSync(RUN, { recursive: true });
const kids = [];
const run = (cmd, args, cwd, log, env) => {
  const c = spawn(cmd, args, { cwd, env: { ...process.env, ...env }, stdio: ["ignore", "pipe", "pipe"], detached: true });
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
// One server for today's window, one a link for the arms with `+`, one under `bbr-bound` for `A-bound`: the same binary.
const SERVERS = { "": 4433, ...Object.fromEntries(LINKS_ASKED.map((l, k) => [l, 4434 + k])), bound: 4434 + LINKS_ASKED.length };
const serverKey = (arm, link) => (arm.endsWith("+") ? link : arm === "A-bound" ? "bound" : "");
const serverLog = (key) => path.join(RUN, `server${key && "-" + key}.log`);
const servers = Object.entries(SERVERS).map(([key, port]) => {
  writeFileSync(serverLog(key), "");
  const lever = key === "bound" ? ["--congestion", "bbr-bound"] : key ? ["--send-window-bytes", String(WINDOW[key])] : [];
  return run("taskset", ["-c", CPU, path.join(BASE, "target/release/series-server"), "--port", String(port), "--series", path.join(DIR, "series.sbnd"),
    "--cert-pem", path.join(BASE, "server/dev-cert/cert.pem"), "--key-pem", path.join(BASE, "server/dev-cert/key.pem"), ...lever], BASE, serverLog(key), { RUST_LOG: "series_server::transport::link=debug" });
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

/** Run in the downloader and its decoders as each starts, so the steps' frames, long after, are all heard: each frame
 *  handed to the view, with its last byte's time (epoch ms). A script fetched through a route loses its local address space and its dial. */
const LANDED = `globalThis.__landed = [];
for (const [o, k] of [[MessagePort.prototype, "postMessage"], [globalThis, "postMessage"]]) {
  const f = o[k];
  o[k] = function (m, ...rest) {
    if (m?.kind === "frame") globalThis.__landed.push({ i: m.index, ask: m.stamps?.ask, lastByte: m.stamps?.lastByte, bytes: m.wireBytes });
    return f.call(this, m, ...rest);
  };
}
`;
const HANDS_ON = /\/(downloader|decoder)\.js/;
const landed = async (page) => (await Promise.all(page.workers().filter((w) => HANDS_ON.test(w.url())).map((w) => w.evaluate(() => globalThis.__landed).catch(() => null)))).flat();

/** The server's asks as it began writing each, and its path line, from its log past `from`. */
function serverSide(log, from) {
  const lines = readFileSync(log, "utf8").slice(from).replace(/\x1b\[[0-9;]*m/g, "").split("\n");
  const field = (l, key) => Number(l.match(new RegExp(` ${key}=(\\d+)`))?.[1]);
  const asks = lines.filter((l) => l.includes("ask written")).map((l) => ({ i: field(l, "frame"), t: Date.parse(l.split(" ")[0]), cwnd: field(l, "cwnd") }));
  const p = lines.find((l) => l.includes("session path"));
  const path = p && Object.fromEntries(["rtt_us", "cwnd", "sent", "lost", "congestion_events"].map((k) => [k, field(p, k)]));
  return { asks, path };
}

/** The relay's server->client drops, `CLOCK_MONOTONIC` ns made epoch ms by an anchor taken beside it. */
function drops(file, anchor) {
  return readFileSync(file, "utf8").split("\n").filter(Boolean).map((l) => {
    const [ns, cause, size] = l.split(" ");
    return { t: Math.round(anchor.epoch + Number(BigInt(ns) - anchor.mono) / 1e6), cause, size: Number(size) };
  });
}

/** The downloader's frames taken and messages sent so far. */
const telemetry = (page) => page.evaluate(async () => {
  globalThis.__telemetry = null;
  globalThis.__view.postMessage({ kind: "telemetry", id: 1e9 });
  for (let k = 0; k < 500 && !globalThis.__telemetry; k++) await new Promise((ok) => setTimeout(ok, 10));
  const m = globalThis.__telemetry;
  const v = m?.value ?? m?.result ?? m;
  return v && JSON.parse(JSON.stringify({ arrivals: v.arrivals, sent: v.sent }));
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
  const key = serverKey(arm, link);
  const log = serverLog(key);
  const dropLog = path.join(RUN, "drops.log");
  const relay = run("taskset", ["-c", RELAY_CPU, "python3", path.join(BASE, "lab/scripts/link_impair.py"), "--self-timing", "--drop-log", dropLog,
    "--udp", `5433:${SERVERS[key]}`, "--tcp", "9700:8765", ...LINKS[link]], BASE);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const anchor = { mono: process.hrtime.bigint(), epoch: Date.now() };
  const logFrom = readFileSync(log, "utf8").length;
  const browser = await chromium.launch();
  const row = { arm, link, cell, sendWindow: WINDOW[key] ?? null, congestion: key === "bound" ? "bbr-bound" : "bbr" };
  const c = CELLS[cell];
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    page.on("worker", (w) => HANDS_ON.test(w.url()) && w.evaluate(LANDED).catch(() => {}));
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
          if (e.some((x) => x.type === "shown" && x.i === to && x.t >= t0)) return { ms: performance.now() - t0, at: performance.timeOrigin + t0 };
          if (performance.now() - t0 > 60000) return { error: `${to}: no paint in 60 s` };
        }
      };
      const steps = [], stepAt = [];
      for (const to of path) {
        const s = await go(to);
        if (s.error) return s;
        steps.push(Math.round(s.ms));
        stepAt.push(Math.round(s.at));
        await new Promise((ok) => setTimeout(ok, dwell));
      }
      return { steps, stepAt };
    }, { path: c.path, dwell: c.dwell });
    if (r.error) throw new Error(r.error);
    row.steps = r.steps;
    row.stepAt = r.stepAt;
    await page.waitForTimeout(1000);
    row.telemetry = await telemetry(page);
    row.landed = (await landed(page)).map((f) => ({ ...f, ask: f.ask && Math.round(f.ask), lastByte: f.lastByte ? Math.round(f.lastByte) : null }));
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.close();
  }
  // Before the relay goes, so the browser's close reaches the server and the session's tally is this visit's.
  row.written = await written(log, logFrom);
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  Object.assign(row, serverSide(log, logFrom));
  row.drops = drops(dropLog, anchor);
  row.void = /VOID/.test(tally);
  row.relayTally = tally.match(/udp :\d+ client->server[^\n]*/)?.[0];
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
