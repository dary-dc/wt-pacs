// Today's messages against the want on the wire, viewer against viewer, through one relay a visit: the far jump's rig
// (lab/far-jump/run.mjs) with two links, one series and the server's written tally. docs/transport/evidence/want-on-the-wire.md
//
//   BASE=tree DIR=series-dir ARMS=A,C,C+,A+,A*,A*+,I CELLS=JUMP,RETURN,SCROLL,BURST,G8 LINKS=r40,r150 RUNS=4 OUT=rows.jsonl \
//     NODE_PATH=$(npm root -g) node lab/want-message/run.mjs
// A* is A at its best: `askDepth` the ADR's D_min for the link and the series' frames. I is the list unheld, on a server
// that skips the frames still open. docs/design/evidence/list-without-a-hold.md
// I-bound is I under `bbr-bound`. QUEUED=1 keeps the relay's bytes queued beside each frame begun (`begins`).
// The bounded list's trial (docs/design/evidence/list-with-a-bound.md §5), each under `bbr-bound`: A4 today's asks at
// depth 4, A839 at the depth by the link, L the list on a server skipping open frames that begins a frame only under cwnd,
// B A839 on a server with that bound (on a tree without PR 839, A*-bound stands for A839 and B is A at depth 4 bounded); A839-bbr and L-bbr the same under `bbr`. SMALL wants FRAMES=600 FRAME_BYTES=50000 SIDE=400.
// R is A* with past asks uncounted on `--rank-by-want`, LR is L with `--rank-by-want --reset-unwanted`, its want naming the frames arriving so that they can be raised (§5's amendment).
import { spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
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
  // The gestures' thin upstream: docs/design/evidence/list-every-gesture.md §10.
  "r40-thin": ["--delay-ms", "20", "--rate-kbit", "20000", "--rate-up-kbit", "256", "--queue-pkts", "170"],
  // The cellular median with its 725 ms buffer: docs/transport/controllers.md §The specifications.
  c725: ["--delay-ms", "13", "--rate-kbit", "103000", "--queue-ms", "725"],
};
// The send window, in bytes, an arm with `+` is served with on each link: the addendum's.
const WINDOW = JSON.parse(env.WINDOW || '{"r40": 162500, "r150": 1750000}');
const opts = (o) => `&opts=${encodeURIComponent(JSON.stringify(o))}`;
const UNITS = (env.ARMS || "A,C").split(",");
const STEP_MS = Number(env.STEP_MS || 60000);
const { order } = await import(path.join(BASE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, "metadata.json")));
const N = meta.frameCount;
const sizes = readdirSync(path.join(DIR, "frames")).map((f) => statSync(path.join(DIR, "frames", f)).size).sort((a, b) => a - b);
const FRAME = sizes[sizes.length >> 1];
const RTT_MS = Object.fromEntries(Object.entries(LINKS).map(([l, a]) => [l, 2 * Number(a[a.indexOf("--delay-ms") + 1])]));
const RATE_BPS = Object.fromEntries(Object.entries(LINKS).map(([l, a]) => [l, 1000 * Number(a[a.indexOf("--rate-kbit") + 1])]));
/** docs/adr/client-window-depth.md: D = ⌈U(1 + RTT/Tf)⌉, U 0.95, Tf the median frame's time on the link. */
const dMin = (link) => Math.ceil(0.95 * (1 + RTT_MS[link] / ((FRAME * 8 * 1000) / RATE_BPS[link])));
/** The page's lab options and the server an arm is served by: "" today's window, a link's name its held window, "open" the skipping server, "bound" `bbr-bound`. */
const ARMS = {
  A: () => [{}, ""],
  C: () => [{ wantOnWire: true }, ""],
  "C+": (link) => [{ wantOnWire: "lessArriving" }, link],
  "A+": (link) => [{}, link],
  "A*": (link) => [{ askDepth: dMin(link) }, ""],
  "A*+": (link) => [{ askDepth: dMin(link) }, link],
  I: () => [{ wantOnWire: "lessArriving" }, "open"],
  "I-bound": () => [{ wantOnWire: "lessArriving" }, "open-bound"],
  "A-bound": () => [{}, "bound"],
  A4: () => [{ askDepth: 4 }, "bound"],
  A839: () => [{}, "bound"],
  "A*-bound": (link) => [{ askDepth: dMin(link) }, "bound"],
  L: () => [{ wantOnWire: "lessArriving" }, "open-bound-cwnd"],
  B: () => [{}, "bound-cwnd"],
  "A839-bbr": () => [{}, ""],
  "L-bbr": () => [{ wantOnWire: "lessArriving" }, "open-cwnd"],
  R: (link) => [{ askDepth: dMin(link), uncountPastAsks: true }, "rank"],
  LR: () => [{ wantOnWire: true }, "open-bound-cwnd-rank"],
  // The gestures' trial (docs/design/evidence/list-every-gesture.md §10): what ships as built, and three lists on LR's server.
  S: () => [{}, ""],
  W: () => [{ wantOnWire: true }, "open-bound-cwnd-rank"],
  LA: () => [{ wantOnWire: "lessArriving" }, "open-bound-cwnd-rank"],
  N: () => [{ wantOnWire: "newOnly" }, "open-bound-cwnd-rank"],
  // W on the binary at BEFORE, built without the response's rank: docs/design/evidence/list-opening-redials.md.
  // The product (docs/design/evidence/list-under-cubic.md): its page as served, T today's asks, B the bound alone under
  // them (`--bound-asks`), L the list (`?list=1`); under `cubic-restart`, and T-bbr, B-bbr under `bbr`.
  T: () => [null, "p"],
  B: () => [null, "p-bound"],
  L: () => [null, "p", "&list=1"],
  "T-bbr": () => [null, "p-bbr"],
  "B-bbr": () => [null, "p-bbr-bound"],
  "W-before": () => [{ wantOnWire: true }, "open-bound-cwnd-rank@before"],
  "R-before": (link) => [{ askDepth: dMin(link), uncountPastAsks: true }, "rank@before"],
};
const up = (from, to) => Array.from({ length: to - from }, (_, k) => from + 1 + k);
// `afterMs` after the decode part is held; one step each `dwell` ms after its frame is shown. A step that is a list is a
// burst: its frames `gap` ms apart, the step's wait taken from its last.
const CELLS = {
  JUMP: { afterMs: 500, path: [N - 1], dwell: 0 },
  RETURN: { afterMs: 3000, path: [...up(0, 30), 3], dwell: 100 },
  SCROLL: { afterMs: 3000, path: up(0, N - 1), dwell: 100 },
  BURST: { afterMs: 3000, path: Array.from({ length: 6 }, (_, b) => up(5 * b, 5 * b + 5)), dwell: 100, gap: 30 },
  G8: { afterMs: 3000, path: [...up(0, 30), 3], dwell: 100, page: { groupLength: 8 } },
  // From the first picture, while the series still arrives; the visit then waits for every frame viewable.
  SMALL: { fromFirst: true, afterMs: 1000, path: [N - 1, ...Array.from({ length: 15 }, (_, k) => N - 2 - k)], dwell: 100, whole: true },
  // The gestures' trial, docs/design/evidence/list-every-gesture.md §10: a step 215 ms is a quarter of the median frame's time at 20 Mbit/s.
  NORMAL: { afterMs: 3000, path: up(0, 12), dwell: 100 },
  RUN: { afterMs: 3000, path: [up(0, 24)], dwell: 100, gap: 215 },
  FLICK: { afterMs: 3000, path: [up(0, 24)], dwell: 100, gap: 16 },
  JUMPS: { afterMs: 3000, path: [30, 25, 35], dwell: 100 },
  TURN: { afterMs: 3000, path: [up(0, 24), up(17, 23).reverse()], dwell: 100, gap: 215 },
  // One gesture 0→24→17, no wait at 24, so every arm turns at the same moment: list-every-gesture.md §10, TURN-CLOCK.
  "TURN-CLOCK": { afterMs: 3000, path: [[...up(0, 24), ...up(16, 23).reverse()]], dwell: 100, gap: 215 },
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
// One server for today's window, one a link for the arms with `+`, one that skips open frames, one under `bbr-bound`: the same binary.
const SERVERS = { p: 4450, "p-bound": 4451, "p-bbr": 4452, "p-bbr-bound": 4453, "": 4433, open: 4439, bound: 4440, "open-bound": 4441, "bound-cwnd": 4442, "open-bound-cwnd": 4443, "open-cwnd": 4444, rank: 4445, "open-bound-cwnd-rank": 4446, "open-bound-cwnd-rank@before": 4447, "rank@before": 4448, ...Object.fromEntries(LINKS_ASKED.map((l, k) => [l, 4434 + k])) };
const LEVERS = {
  p: ["--congestion", "cubic-restart"], "p-bound": ["--congestion", "cubic-restart", "--bound-asks"],
  "p-bbr": ["--congestion", "bbr"], "p-bbr-bound": ["--congestion", "bbr", "--bound-asks"],
  open: ["--want-skips-open"], bound: ["--congestion", "bbr-bound"], "open-bound": ["--want-skips-open", "--congestion", "bbr-bound"],
  "bound-cwnd": ["--congestion", "bbr-bound", "--begin-under-cwnd"], "open-bound-cwnd": ["--want-skips-open", "--congestion", "bbr-bound", "--begin-under-cwnd"],
  "open-cwnd": ["--want-skips-open", "--begin-under-cwnd"],
  rank: ["--congestion", "bbr-bound", "--rank-by-want"],
  "open-bound-cwnd-rank": ["--want-skips-open", "--congestion", "bbr-bound", "--begin-under-cwnd", "--rank-by-want", "--reset-unwanted"],
};
const KEYS = new Set(UNITS.map((a) => ARMS[a](LINKS_ASKED[0])[1]).concat(UNITS.flatMap((a) => LINKS_ASKED.map((l) => ARMS[a](l)[1]))));
const serverLog = (key) => path.join(RUN, `server${key && "-" + key}.log`);
const servers = Object.entries(SERVERS).filter(([key]) => KEYS.has(key)).map(([key, port]) => {
  writeFileSync(serverLog(key), "");
  const lever = LEVERS[key.replace(/@before$/, "")] ?? (key ? ["--send-window-bytes", String(WINDOW[key])] : []);
  const bin = key.endsWith("@before") ? env.BEFORE : path.join(BASE, "target/release/series-server");
  return run("taskset", ["-c", CPU, bin, "--port", String(port), "--series", path.join(DIR, "series.sbnd"),
    "--cert-pem", path.join(BASE, "server/dev-cert/cert.pem"), "--key-pem", path.join(BASE, "server/dev-cert/key.pem"), ...lever], BASE, serverLog(key), { RUST_LOG: env.SERVER_LOG || "info,series_server::transport::link=debug,wtransport::driver::worker=debug" });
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
// Each message the page writes up `[epoch ms, bytes, op]`, so a visit shows whether it sent the list.
const UP = `if (!globalThis.__up) {
  globalThis.__up = [];
  const write = WritableStreamDefaultWriter.prototype.write;
  const text = new TextDecoder();
  WritableStreamDefaultWriter.prototype.write = function (chunk) {
    if (chunk?.byteLength < 4096) globalThis.__up.push([Math.round(performance.timeOrigin + performance.now()), chunk.byteLength, text.decode(chunk).match(/"op":"(\\w+)"/)?.[1] ?? null]);
    return write.call(this, chunk);
  };
}
`;
const messagesUp = async (page) => (await Promise.all([page, ...page.workers()].map((w) => w.evaluate(() => globalThis.__up).catch(() => null)))).flat().filter(Boolean);
const HANDS_ON = /\/(downloader|decoder)\.js/;
const landed = async (page) => (await Promise.all(page.workers().filter((w) => HANDS_ON.test(w.url())).map((w) => w.evaluate(() => globalThis.__landed).catch(() => null)))).flat();

/** The server's asks as it began writing each, and its path line, from its log past `from`. */
function serverSide(log, from) {
  const lines = readFileSync(log, "utf8").slice(from).replace(/\x1b\[[0-9;]*m/g, "").split("\n");
  const field = (l, key) => Number(l.match(new RegExp(` ${key}=(\\d+)`))?.[1]);
  const asks = lines.filter((l) => l.includes("ask written")).map((l) => ({ i: field(l, "frame"), t: Date.parse(l.split(" ")[0]), cwnd: field(l, "cwnd") }));
  const p = lines.find((l) => l.includes("session path"));
  const path = p && Object.fromEntries(["rtt_us", "cwnd", "sent", "lost", "congestion_events"].map((k) => [k, field(p, k)]));
  const skipped = lines.filter((l) => l.includes("want skipped an open frame")).map((l) => field(l, "frame"));
  const passedDelivered = lines.filter((l) => l.includes("want skipped a frame delivered")).map((l) => field(l, "frame"));
  const begins = lines.filter((l) => l.includes("frame begun")).map((l) => [Date.parse(l.split(" ")[0]), field(l, "frame"), field(l, "unsent"), field(l, "cwnd")]);
  const dials = lines.filter((l) => l.includes("wtransport::driver::worker: Started")).length;
  return { asks, path, skipped, passedDelivered, begins, dials };
}

/** The relay's server->client drops as bursts `[first, last, count, bytes]` (epoch ms, from `CLOCK_MONOTONIC` ns by an
 *  anchor taken beside it), a burst ending at a gap over 5 ms; a visit drops tens of thousands. */
function drops(file, anchor) {
  const bursts = [];
  for (const l of readFileSync(file, "utf8").split("\n").filter(Boolean)) {
    const [ns, , size] = l.split(" ");
    const t = Math.round(anchor.epoch + Number(BigInt(ns) - anchor.mono) / 1e6);
    const b = bursts.at(-1);
    if (b && t - b[1] <= 5) (b[1] = t, b[2]++, (b[3] += Number(size)));
    else bursts.push([t, t, 1, Number(size)]);
  }
  return bursts;
}

/** Each begin `[t, frame, unsent, cwnd]` with the relay's server->client bytes queued at its last enqueue before `t`. */
function queuedAt(file, anchor, begins) {
  const at = readFileSync(file, "utf8").split("\n").filter(Boolean).map((l) => l.split(" "))
    .map(([ns, bytes]) => [anchor.epoch + Number(BigInt(ns) - anchor.mono) / 1e6, Number(bytes)]);
  let k = 0;
  return begins.map((b) => {
    while (k < at.length && at[k][0] <= b[0]) k++;
    return [...b, k ? at[k - 1][1] : 0];
  });
}

/** The downloader's frames taken and messages sent so far. */
const telemetry = (page) => page.evaluate(async () => {
  globalThis.__telemetry = null;
  globalThis.__view.postMessage({ kind: "telemetry", id: 1e9 });
  for (let k = 0; k < 500 && !globalThis.__telemetry; k++) await new Promise((ok) => setTimeout(ok, 10));
  const m = globalThis.__telemetry;
  const v = m?.value ?? m?.result ?? m;
  return v && JSON.parse(JSON.stringify({ arrivals: v.arrivals, sent: v.sent, allViewableMs: v.allViewableMs }));
});

/** The server's tally of each session that ended past `from` in its log, once one has: up to 90 s, as a session whose browser
 *  was killed ends at the idle timeout. */
async function written(log, from, product) {
  for (let k = 0; k < 900; k++) {
    const lines = readFileSync(log, "utf8").slice(from).replace(/\x1b\[[0-9;]*m/g, "").split("\n").filter((l) => l.includes("session written"));
    // The product keeps no tally: its session's end is its path line.
    if (product && readFileSync(log, "utf8").slice(from).includes("session path")) return [];
    const field = (l, key) => Number(l.match(new RegExp(` ${key}=(\\d+)`))?.[1]);
    if (lines.length) return lines.map((l) => ({ frames: field(l, "frames"), bytes: field(l, "bytes"), framesTwice: field(l, "frames_twice"), bytesTwice: field(l, "bytes_twice"), aheadUnwritten: field(l, "ahead_unwritten") }));
    await new Promise((ok) => setTimeout(ok, 100));
  }
  return null;
}

async function visit(arm, link, cell) {
  const c = CELLS[cell];
  const [armOpts, key, query = ""] = ARMS[arm](link);
  const lab = armOpts && { ...armOpts, ...c.page };
  const log = serverLog(key);
  const dropLog = path.join(RUN, "drops.log"), queueLog = path.join(RUN, "queue.log");
  const relay = run("taskset", ["-c", RELAY_CPU, "python3", path.join(BASE, "lab/scripts/link_impair.py"), "--self-timing", "--drop-log", dropLog,
    ...(env.QUEUED ? ["--queue-log", queueLog] : []), "--udp", `5433:${SERVERS[key]}`, "--tcp", "9700:8765", ...LINKS[link]], BASE);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const anchor = { mono: process.hrtime.bigint(), epoch: Date.now() };
  const logFrom = readFileSync(log, "utf8").length;
  // NETLOG=dir keeps Chromium's net log a visit, for a debug visit; no counted row needs it.
  const browser = await chromium.launch(env.NETLOG ? { args: [`--log-net-log=${path.join(env.NETLOG, `${arm}-${link}-${cell}-${Date.now()}.json`)}`] } : {});
  const lever = LEVERS[key.replace(/@before$/, "")] ?? [];
  const row = { arm, link, cell, fixture: env.FIXTURE || "dbts_b1", frames: N, opts: lab, sendWindow: WINDOW[key] ?? null, skipsOpen: lever.includes("--want-skips-open"), congestion: lever.includes("--congestion") ? lever[lever.indexOf("--congestion") + 1] : "the server's default", boundAsks: lever.includes("--bound-asks"), query, underCwnd: lever.includes("--begin-under-cwnd"), gestures: c.path };
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    // CONSOLE=path keeps the page's console, a visit after another, for a debug visit; no counted row needs it.
    if (env.CONSOLE) page.on("console", (m) => appendFileSync(env.CONSOLE, `${new Date().toISOString()} ${arm} ${m.text()}\n`));
    await page.addInitScript(watch);
    await page.addInitScript(UP);
    page.on("worker", (w) => {
      w.evaluate(UP).catch(() => {});
      if (HANDS_ON.test(w.url())) w.evaluate(LANDED).catch(() => {});
    });
    // `opts` on every lab arm, `{}` included, so every one pays the lab levers' load: docs/design/evidence/list-with-a-bound.md §9.
    // A product arm's page is the one served, with its query only.
    await page.goto(`http://127.0.0.1:9700/?view=worker${lab ? opts(lab) : ""}${query}`, { waitUntil: "commit" });
    const started = await page.waitForFunction((fromFirst) => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const first = e.find((x) => x.type === "shown");
      const s = fromFirst ? first : e.find((x) => x.type === "progress" && x.fillMs != null);
      return s && { t: s.t, fillMs: s.fillMs ?? null, firstPicture: first.t };
    }, c.fromFirst ?? false, { timeout: 180000, polling: 20 }).then((h) => h.jsonValue());
    if (started.error) throw new Error(started.error);
    row.fillMs = started.fillMs;
    row.firstPicture = Math.round(started.firstPicture);
    await page.evaluate(({ start, afterMs }) => new Promise((ok) => setTimeout(ok, start + afterMs - performance.now())), { start: started.t, afterMs: c.afterMs });
    row.before = await telemetry(page);
    row.gesturesAt = Math.round(await page.evaluate(() => performance.timeOrigin + performance.now()));
    const r = await page.evaluate(async ({ path, dwell, gap, stepMs }) => {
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
          if (performance.now() - t0 > stepMs) return { error: `${to}: no paint in ${stepMs / 1000} s` };
        }
      };
      const steps = [], stepAt = [];
      for (const step of path) {
        const burst = [step].flat();
        for (const to of burst.slice(0, -1)) {
          el.value = String(to);
          el.dispatchEvent(new Event("input"));
          await new Promise((ok) => setTimeout(ok, gap));
        }
        const s = await go(burst.at(-1));
        if (s.error) return { steps, stepAt, error: s.error };
        steps.push(Math.round(s.ms));
        stepAt.push(Math.round(s.at));
        await new Promise((ok) => setTimeout(ok, dwell));
      }
      return { steps, stepAt };
    }, { path: c.path, dwell: c.dwell, gap: c.gap ?? 0, stepMs: STEP_MS });
    // A step never shown is a result, not a failed visit: the steps before it and the visit's tallies are kept.
    if (r.error) row.stepError = r.error;
    row.steps = r.steps;
    row.stepAt = r.stepAt;
    await page.waitForTimeout(1000);
    // Every frame viewable, up to 120 s: the fill's time.
    for (let k = 0; c.whole && row.allViewableMs == null && k < 1200; k++) row.allViewableMs = (await telemetry(page))?.allViewableMs ?? (await page.waitForTimeout(100), null);
    row.telemetry = await telemetry(page);
    row.shown = await page.evaluate(() => [...new Set(globalThis.__events.filter((e) => e.type === "shown").map((e) => e.i))]);
    row.events = await page.evaluate(() => globalThis.__events.reduce((n, e) => ((n[e.type] = (n[e.type] ?? 0) + 1), n), {}));
    row.up = await messagesUp(page);
    row.landed = (await landed(page)).map((f) => ({ ...f, ask: f.ask && Math.round(f.ask), lastByte: f.lastByte ? Math.round(f.lastByte) : null }));
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.close();
  }
  // Before the relay goes, so the browser's close reaches the server and the session's tally is this visit's.
  row.written = await written(log, logFrom, !lab);
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  Object.assign(row, serverSide(log, logFrom));
  row.drops = drops(dropLog, anchor);
  if (env.QUEUED) row.begins = queuedAt(queueLog, anchor, row.begins);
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
