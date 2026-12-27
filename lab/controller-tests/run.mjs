// The controller tests: the viewer through one relay, a server per controller, links from recorded traces.
// docs/transport/evidence/controller-tests.md §Protocol.
//
//   TREE=. DIR=demo-series ID=dbts_b1-q8-g8 TRACES=lab/.traces/links ARMS=C,B LINKS=R1,R2,R1D,R2D,DEEP18 \
//     CELLS=J,P RUNS=6 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/controller-tests/run.mjs
//   CANDIDATE_BIN=<a lab-levers series-server from claude/controller-candidate> adds arm Q.
//   ARMS=C,B,Q2,Q3 with a lab-levers target/release/series-server: the BDP cap at g = 2 and 3; SEED sets the seeds' base.
import { spawn } from "node:child_process";
import { appendFileSync, existsSync, mkdirSync, readFileSync, rmSync, statSync, symlinkSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { drainLines, readTally } from "./tally.mjs";

const env = process.env;
const TREE = path.resolve(env.TREE || "."), DIR = path.resolve(env.DIR || "demo-series"), ID = env.ID || "dbts_b1-q8-g8";
const TRACES = path.resolve(env.TRACES || "lab/.traces/links");
const RUNS = Number(env.RUNS || 6), FIRST = Number(env.FIRST || 0), OUT = env.OUT || "rows.jsonl";
const RELAY_CPU = env.RELAY_CPU || "3";
const PAUSE_MS = 12000;
const RUN = path.join(TREE, "target/controller-tests");
mkdirSync(RUN, { recursive: true });

// [trace, from s, length s]: links-from-recordings.md §Protocol's W3 and W4, cut and replayed in a loop.
const WINDOWS = { W3: ["lte-driving-2012.trace", 15, 30], W4: ["5g-lte-driving-2020.trace", 340, 60] };
for (const [w, [file, from, len]] of Object.entries(WINDOWS)) {
  const ms = readFileSync(path.join(TRACES, file), "utf8").split("\n").filter(Boolean).map(Number)
    .filter((t) => t >= from * 1000 && t < (from + len) * 1000).map((t) => t - from * 1000);
  writeFileSync(path.join(RUN, `${w}.trace`), ms.join("\n") + "\n");
}
// The cellular median's idle round trip, 26 ms (controllers.md §Our traffic); queues in bytes at the window's mean rate.
const trace = (w, queueBytes) => ["--delay-ms", "13", "--trace", path.join(RUN, `${w}.trace`), "--queue-bytes", String(queueBytes)];
const PROMOTE = ["--idle-promote", "11.5:260"];
const LINKS = {
  R1: trace("W3", 95000), R1D: trace("W3", 689000), R2: trace("W4", 92500), R2D: trace("W4", 671000),
  R1I: [...trace("W3", 95000), ...PROMOTE], R2I: [...trace("W4", 92500), ...PROMOTE],
  DEEP18: ["--delay-ms", "23", "--rate-kbit", "18000", "--queue-ms", "800"],
  K0: ["--delay-ms", "13", "--rate-kbit", "103000", "--queue-ms", "725"],
  K01: ["--delay-ms", "13", "--rate-kbit", "103000", "--queue-ms", "725", "--loss", "0.1"],
  K1: ["--delay-ms", "13", "--rate-kbit", "103000", "--queue-ms", "725", "--loss", "1"],
  P50: ["--delay-ms", "13", "--rate-kbit", "50000", "--queue-pkts", "20"],
  P30: ["--delay-ms", "13", "--rate-kbit", "30000", "--queue-pkts", "20"],
  WIFI: ["--delay-ms", "5", "--rate-kbit", "30000", "--queue-ms", "240"],
};
// J: a jump to the last frame 300 ms after frame 0 is shown, then the fill. P: the fill, a 12 s pause, the exact frame.
const CELLS = { J: { to: "last", afterMs: 300 }, F: {}, P: { pauseMs: PAUSE_MS } };
// Which cells each link runs: the plan of §Protocol.
const PLAN = { R1: "J", R2: "J", R1D: "J", R2D: "J", DEEP18: "J", R1I: "P", R2I: "P", K01: "F", K1: "F", K0: "F", P50: "F", P30: "F", WIFI: "J" };
const SERVER = path.join(TREE, "target/release/series-server");
const ARMS = {
  C: [SERVER, ["--congestion", "cubic-restart"], 4433], B: [SERVER, ["--congestion", "bbr"], 4443],
  ...(env.CANDIDATE_BIN ? { Q: [env.CANDIDATE_BIN, ["--congestion", "cubic-classify-bound"], 4453] } : {}),
  Q2: [SERVER, ["--congestion", "cubic-bdp2"], 4463], Q3: [SERVER, ["--congestion", "cubic-bdp3"], 4473],
};
const UNITS = (env.ARMS || Object.keys(ARMS).filter((a) => !a.startsWith("Q") || a === "Q").join(",")).split(",");
const SEED = Number(env.SEED || 20261226);
const LINKS_ASKED = (env.LINKS || Object.keys(PLAN).join(",")).split(",");
const CELLS_ASKED = (env.CELLS || "J,P,F").split(",");
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;

const kids = [];
const run = (cmd, args, log) => {
  const c = spawn(cmd, args, { cwd: TREE, stdio: ["ignore", "pipe", "pipe"], detached: true });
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

// scripts/demo-pair.sh's layout: one root holding both series by their ids in hex; the page dials the relay's 5433.
const hex = (id) => Buffer.from(id).toString("hex");
rmSync(path.join(RUN, "root"), { recursive: true, force: true });
mkdirSync(path.join(RUN, "root/id"), { recursive: true });
for (const id of [ID, EXACT]) symlinkSync(path.join(DIR, `${id}.sbnd`), path.join(RUN, `root/id/${hex(id)}.sbnd`));
const cert = JSON.parse(readFileSync(path.join(TREE, "client/dev-transport.json"))).cert_sha256;
writeFileSync(path.join(RUN, "transport.json"), JSON.stringify({ wt_url: `https://127.0.0.1:5433/id/${hex(ID)}`, cert_sha256: cert }));
const certArgs = ["--cert-pem", path.join(TREE, "server/dev-cert/cert.pem"), "--key-pem", path.join(TREE, "server/dev-cert/key.pem")];
const LOG = (arm) => path.join(RUN, `server-${arm}.log`);
const servers = UNITS.map((arm) => run("taskset", ["-c", "0-2", ARMS[arm][0], "--port", String(ARMS[arm][2]), "--root", path.join(RUN, "root"),
  ...ARMS[arm][1], ...certArgs], LOG(arm)));
const host = run("taskset", ["-c", "0-2", "python3", "server/dev-server.py", "--port", "8765", "--metadata", path.join(DIR, `${ID}.metadata.json`),
  "--transport", path.join(RUN, "transport.json"), "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`)], path.join(RUN, "host.log"));
await Promise.all([...servers.map((s) => ready(s, /transport=/)), ready(host, /port=8765/)]);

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
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, exact: m.exact, fillMs: m.fillMs, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

const until = (page, fn, arg, timeout = 180000) => page.waitForFunction(fn, arg, { timeout, polling: 10 }).then((h) => h.jsonValue());
const failedOr = (pick) => `(() => { const e = globalThis.__events ?? []; const bad = e.find((x) => x.type === "failed" && x.t >= (globalThis.__t0 ?? 0));
  if (bad) return { error: bad.scope + ": " + bad.reason }; return (${pick})(e); })()`;

async function visit(arm, link, cell, seed) {
  const relay = run("taskset", ["-c", RELAY_CPU, "chrt", "-f", "50", "python3", path.join(TREE, "lab/scripts/link_impair.py"), "--self-timing",
    "--seed", String(seed), "--udp", `5433:${ARMS[arm][2]}`, "--tcp", "9700:8765", ...LINKS[link]]);
  let tally = "";
  const logFrom = existsSync(LOG(arm)) ? statSync(LOG(arm)).size : 0;
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const browser = await chromium.launch();
  const row = { arm, link, cell, id: ID };
  const c = CELLS[cell];
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.goto("http://127.0.0.1:9700/", { waitUntil: "commit" });
    const shown0 = await until(page, failedOr(`(e) => { const s = e.find((x) => x.type === "shown" && x.i === 0); return s && { t: s.t }; }`));
    if (shown0.error) throw new Error(shown0.error);
    row.firstShownMs = shown0.t;
    if (c.to) {
      const to = N - 1;
      await page.waitForTimeout(Math.max(0, shown0.t + c.afterMs - (await page.evaluate(() => performance.now()))));
      const j = await page.evaluate(async (to) => {
        const el = document.getElementById("slice");
        const t0 = (globalThis.__t0 = performance.now());
        el.value = String(to);
        el.dispatchEvent(new Event("input"));
        for (;;) {
          await new Promise((ok) => setTimeout(ok, 2));
          const e = globalThis.__events;
          const bad = e.find((x) => x.type === "failed" && x.t >= t0);
          if (bad) return { error: `${bad.scope}: ${bad.reason}` };
          if (e.some((x) => x.type === "shown" && x.i === to && x.t >= t0)) return { jumpMs: performance.now() - t0 };
          if (performance.now() - t0 > 60000) return { error: `${to}: no paint in 60 s` };
        }
      }, to);
      if (j.error) throw new Error(j.error);
      row.jumpMs = j.jumpMs;
    }
    const filled = await until(page, failedOr(`(e) => { const s = e.find((x) => x.type === "progress" && x.fillMs != null); return s && { t: s.t, fillMs: s.fillMs }; }`));
    if (filled.error) throw new Error(filled.error);
    row.fillMs = filled.fillMs;
    if (c.pauseMs) {
      await page.waitForTimeout(c.pauseMs);
      const t0 = await page.evaluate(() => (globalThis.__t0 = performance.now()));
      await page.keyboard.press("l");
      const x = await until(page, failedOr(`(e) => { const s = e.find((x) => x.type === "shown" && x.exact === true && x.t >= globalThis.__t0); return s && { t: s.t }; }`), null, 60000);
      if (x.error) throw new Error(x.error);
      row.afterPauseMs = x.t - t0;
    }
    await page.waitForTimeout(500);
    const tel = await page.evaluate(async () => {
      globalThis.__view.postMessage({ kind: "telemetry", id: 1e9 });
      for (let k = 0; k < 500 && !globalThis.__telemetry; k++) await new Promise((ok) => setTimeout(ok, 10));
      const m = globalThis.__telemetry;
      const v = m?.value ?? m?.result ?? m;
      return v && { arrivals: v.arrivals, total: v.total, have: v.have };
    });
    Object.assign(row, tel ?? {});
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.contexts()[0]?.pages()[0]?.goto("about:blank").catch(() => {});
    await new Promise((ok) => setTimeout(ok, 300));
    await browser.close();
  }
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  row.link_tally = readTally(tally);
  row.void = /VOID/.test(tally);
  row.relay = tally.match(/self-timing[^\n]*/)?.[0];
  row.drain = drainLines(readFileSync(LOG(arm)).subarray(logFrom).toString());
  return row;
}

for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const link of order(LINKS_ASKED, k)) {
    if (!CELLS_ASKED.includes(PLAN[link])) continue;
    let prev = null;
    for (const arm of order(UNITS, k + LINKS_ASKED.indexOf(link))) {
      const seed = SEED + k * 100 + LINKS_ASKED.indexOf(link);
      const row = { round: k, prev, seed, t: new Date().toISOString(), ...(await visit(arm, link, PLAN[link], seed)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      const q = row.link_tally;
      process.stderr.write(`${k} ${link} ${PLAN[link]} ${arm}: jump ${row.jumpMs?.toFixed?.(0)} fill ${row.fillMs?.toFixed?.(0)} pause ${row.afterPauseMs?.toFixed?.(0)} sent/received ${q && row.arrivals ? (q.sentBytes / row.arrivals.bytes).toFixed(2) : "?"} q99 ${q?.queueP99Ms} ${row.void ? "VOID " : ""}${row.error ?? ""}\n`);
      prev = arm;
    }
  }
}
stopAll();
process.exit(0);
