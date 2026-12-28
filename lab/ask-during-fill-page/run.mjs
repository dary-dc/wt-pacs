// The page's asks during its fill, base server against fix, seeded pairs behind one emulated link:
// docs/transport/evidence/fill-frame-asked-in-the-page.md §Protocol.
//   BASE_BIN=... FIX_BIN=... SERIES=dir/g1024.sbnd META=dir/metadata.json SERIES_BYTES=N PAIRS=12 OUT=rows.jsonl \
//   NODE_PATH=$(npm root -g) node lab/ask-during-fill-page/run.mjs
// Both binaries built with --features telemetry; one fresh server, link and browser context a visit.
import { execFileSync, spawn } from "node:child_process";
import { appendFileSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { createSocket } from "node:dgram";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "../..");
const env = process.env;
const PAIRS = Number(env.PAIRS || 12), FIRST = Number(env.FIRST_PAIR || 0), SEED = Number(env.SEED || 20261228);
const LINK = (env.LINK || "--rate-kbit 20000 --delay-ms 46 --queue-ms 92 --self-timing").split(" ");
const STEP_MS = 40, UP = 16, DOWN = 12, HOLD_MS = 60_000, WHOLE_MS = 240_000;
const T = mkdtempSync(path.join(tmpdir(), "ask-during-fill-page-"));
const children = new Set();
process.on("exit", () => children.forEach((c) => c.exitCode === null && c.kill("SIGKILL")));
const { chromium } = createRequire(import.meta.url)("playwright");

execFileSync("bash", ["-c", `source client/contract/browser_env.sh && make_test_cert ${T} && echo "$CERT_HASH" > ${T}/hash`], { cwd: ROOT });
const certHash = readFileSync(`${T}/hash`, "utf8").trim();
const frameCount = JSON.parse(readFileSync(env.META, "utf8")).frameCount;
const [sport, lport, cport] = [41000, 41001, 41002].map((p) => p + 10 * (process.pid % 300));
writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${lport}/`, cert_sha256: certHash }));

/** Mulberry32: the pair's order from its seed alone. */
const rng = (seed) => () => {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const orderOf = (pair) => (rng(SEED + pair)() < 0.5 ? ["base", "fix"] : ["fix", "base"]);

function start(cmd, args, extra = {}) {
  const child = spawn(cmd, args, { env: { ...env, ...extra } });
  children.add(child);
  child.once("exit", () => children.delete(child));
  return child;
}

const until = (child, re, what) =>
  new Promise((resolve, reject) => {
    let out = "";
    const on = (d) => (out += d) && re.test(out) && resolve(out.match(re));
    child.stdout?.on("data", on);
    child.stderr?.on("data", on);
    child.once("exit", (c) => reject(new Error(`${what} exited ${c}: ${out.slice(-400)}`)));
  });

const stop = (child) => new Promise((r) => (child.exitCode !== null ? r() : (child.once("exit", r), child.kill("SIGTERM"))));

const host = start("python3", [`${ROOT}/server/dev-server.py`, "--port", "0", "--metadata", env.META, "--transport", `${T}/transport.json`]);
const [, staticPort] = await until(host, /port=(\d+)/, "the static host");
const browser = await chromium.launch();

// The view worker's events, read beside the page's own listeners.
const watch = () => {
  globalThis.__events = [];
  const W = globalThis.Worker;
  globalThis.Worker = class extends W {
    constructor(...a) {
      super(...a);
      this.addEventListener("message", ({ data }) => {
        if (data?.kind === "event" && ["shown", "step"].includes(data.type)) globalThis.__events.push([data.type, data.i, performance.now(), data.held ?? null]);
      });
    }
  };
};

/** One visit: UP steps right from frame 0, held on the last until shown; DOWN steps left, held likewise; then the series whole. */
async function visit(arm, pair) {
  const log = `${T}/${arm}-${pair}.server.log`;
  const telemetry = `${T}/${arm}-${pair}.telemetry.json`, pathRows = `${T}/${arm}-${pair}.path.jsonl`;
  const server = start("bash", ["-c", `exec ${env[arm === "base" ? "BASE_BIN" : "FIX_BIN"]} --port ${sport} --bind 127.0.0.1 --series ${env.SERIES} --cert-pem ${T}/cert.pem --key-pem ${T}/key.pem > ${log} 2>&1`], {
    WTPACS_TELEMETRY: "1", WTPACS_TELEMETRY_PATH: telemetry, WTPACS_PATH_TELEMETRY: "1", WTPACS_PATH_TELEMETRY_MS: "50", WTPACS_PATH_TELEMETRY_PATH: pathRows,
    RUST_LOG: "series_server=info,series_server::transport::link=debug", NO_COLOR: "1",
  });
  for (let i = 0; i < 100 && !/transport=/.test(read(log)); i++) await sleep(100);
  const link = start("python3", [`${ROOT}/lab/scripts/link_impair.py`, "--udp", `${lport}:${sport}`, "--control-port", String(cport), ...LINK]);
  let tally = "";
  link.stdout.on("data", (d) => (tally += d));
  await until(link, /READY/, "the link");

  const context = await browser.newContext({ viewport: { width: 412, height: 915 } });
  await context.addInitScript(watch);
  const tab = await context.newPage();
  const row = { pair, arm, at: new Date().toISOString() };
  try {
    await tab.goto(`http://127.0.0.1:${staticPort}/`);
    await tab.waitForFunction(() => /first picture/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
    await sleep(500);
    row.hold = await tab.evaluate(async ([up, down, stepMs, holdMs]) => {
      const key = (k) => dispatchEvent(new KeyboardEvent("keydown", { key: k }));
      const shown = (i, since) => globalThis.__events.find(([t, j, at]) => t === "shown" && j === i && at >= since);
      const hold = async (i, since) => {
        while (!shown(i, since) && performance.now() - since < holdMs) await new Promise((r) => setTimeout(r, 10));
        const s = shown(i, since);
        return s ? Math.round(s[2] - since) : null;
      };
      const stroke = async (k, n) => {
        for (let s = 0; s < n; s++) {
          key(k);
          if (s < n - 1) await new Promise((r) => setTimeout(r, stepMs));
        }
        return performance.now();
      };
      const up16 = await hold(up, await stroke("ArrowRight", up));
      const down4 = await hold(up - down, await stroke("ArrowLeft", down));
      return { [`at${up}`]: up16, [`at${up - down}`]: down4 };
    }, [UP, DOWN, STEP_MS, HOLD_MS]);
    const whole = new RegExp(`received ${frameCount},`);
    row.whole = await tab.waitForFunction((re) => new RegExp(re).test(document.getElementById("status").textContent), whole.source, { timeout: WHOLE_MS }).then(() => true, () => false);
    row.status = await tab.evaluate(() => document.getElementById("status").textContent.slice(0, 300));
    row.steps = await tab.evaluate(() => globalThis.__events.filter(([t]) => t === "step").map(([, i, at, held]) => [i, Math.round(at), held]));
  } catch (e) {
    row.error = String(e?.message ?? e).slice(0, 300);
  }
  await context.close();
  await stop(server);
  await quit(link);
  row.link_tally = tally.split("\n").filter((l) => l && !/READY/.test(l));
  return { ...row, ...harvest(log, telemetry, pathRows) };
}

/** The server's own rows after it exited: each frame it wrote, its last bytes sent, and the asks its fill's streams answered. */
function harvest(log, telemetry, pathRows) {
  const report = JSON.parse(read(telemetry) || "{}");
  const written = (report.server_frames ?? []).map((r) => r.frame_index);
  const samples = read(pathRows).split("\n").filter(Boolean).map((l) => JSON.parse(l));
  const lines = read(log).split("\n");
  const count = (s) => lines.filter((l) => l.includes(s)).length;
  const twice = new Set(written.filter((i, k) => written.indexOf(i) !== k));
  return {
    written: written.length,
    frames_twice: twice.size,
    writes_again: written.length - new Set(written).size,
    sent_bytes: Math.max(0, ...samples.map((s) => s.sent_bytes ?? 0)),
    asks_written: count("ask written"),
    ranked_up: count("ask ranked up on the fill's stream"),
    answered: count("ask answered by the fill's stream"),
    sessions: count("session path"),
  };
}

function read(f) {
  try {
    return readFileSync(f, "utf8");
  } catch {
    return "";
  }
}
/** The link prints its tally only when told to quit on its control port. */
async function quit(link) {
  const sock = createSocket("udp4");
  sock.send("quit", cport, "127.0.0.1");
  await Promise.race([new Promise((r) => link.once("exit", r)), sleep(5000)]);
  sock.close();
  await stop(link);
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const commit = execFileSync("git", ["rev-parse", "--short=10", "HEAD"], { cwd: ROOT }).toString().trim();
for (let pair = FIRST; pair < FIRST + PAIRS; pair++) {
  let prev = null;
  for (const arm of orderOf(pair)) {
    const row = { ...(await visit(arm, pair)), prev, commit, link: LINK.join(" "), series_bytes: Number(env.SERIES_BYTES) };
    row.over_series = row.series_bytes ? Math.round((row.sent_bytes / row.series_bytes) * 1000) / 1000 : null;
    appendFileSync(env.OUT, JSON.stringify(row) + "\n");
    console.log(pair, arm, row.error ?? "", `twice ${row.frames_twice}`, `x${row.over_series}`, `hold ${JSON.stringify(row.hold)}`, `whole ${row.whole}`);
    prev = arm;
  }
}
await browser.close();
await stop(host);
