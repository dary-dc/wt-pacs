// Lists only against today, on the product's viewer through one relay a visit: today as deployed from its own tree
// (TODAY), lists only from this one at two send windows. docs/transport/evidence/lists-only-against-today.md
//
//   TODAY=release-tree DIR=series-dir ARMS=T,L6,L2 CELLS=JUMP,RUN LINKS=r40,c725 RUNS=4 OUT=rows.jsonl \
//     NODE_PATH=$(npm root -g) node lab/want-message/against-today.mjs
//   PAIR=demo-series-dir VIEW=id instead of DIR: an AV1 view and its exact series under --root, for the press cells.
import { spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, symlinkSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const BASE = path.resolve(import.meta.dirname, "../.."), TODAY = env.TODAY, DIR = env.DIR, PAIR = env.PAIR;
const CELLS_ASKED = (env.CELLS || "JUMP").split(",");
const LINKS_ASKED = (env.LINKS || "r40").split(",");
const RUNS = Number(env.RUNS || 4), FIRST = Number(env.FIRST || 0);
const OUT = env.OUT || "rows.jsonl";
const CPU = env.CPU || "0-2", RELAY_CPU = env.RELAY_CPU || "3";
// One way half the round trip, each way at the rate: docs/transport/link-conditions.md §By where the server is.
const LINKS = {
  r40: ["--delay-ms", "20", "--rate-kbit", "20000", "--queue-pkts", "170"],
  r150: ["--delay-ms", "75", "--rate-kbit", "20000", "--queue-pkts", "170"],
  c725: ["--delay-ms", "13", "--rate-kbit", "103000", "--queue-ms", "725"],
  c55: ["--delay-ms", "27.5", "--rate-kbit", "103000", "--queue-ms", "725"],
  f230: ["--delay-ms", "5", "--rate-kbit", "230000", "--queue-ms", "200"],
  f140: ["--delay-ms", "70", "--rate-kbit", "230000", "--queue-ms", "200"],
};
const RATE_BPS = Object.fromEntries(Object.entries(LINKS).map(([l, a]) => [l, 1000 * Number(a[a.indexOf("--rate-kbit") + 1])]));
const UNITS = (env.ARMS || "T,L6,L2").split(",");
const STEP_MS = Number(env.STEP_MS || 15000);
const { order } = await import(path.join(BASE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const metaPath = PAIR ? path.join(PAIR, `${env.VIEW}.metadata.json`) : path.join(DIR, "metadata.json");
const meta = JSON.parse(readFileSync(metaPath));
const N = meta.frameCount;
const DEPLOYED = ["--initial-window-bytes", "240000"];
/** An arm's tree and its server's flags: T today as deployed, L6 and L2 lists only at a send window W of 6 and 2 MiB. */
const ARMS = {
  T: [TODAY, ["--congestion", "bbr-bound", ...DEPLOYED]],
  L6: [BASE, ["--congestion", "bbr-bound", ...DEPLOYED, "--send-window-bytes", String(6 << 20)]],
  L2: [BASE, ["--congestion", "bbr-bound", ...DEPLOYED, "--send-window-bytes", String(2 << 20)]],
};
const up = (from, to) => Array.from({ length: to - from }, (_, k) => from + 1 + k);
// `afterMs` after the opening's fill (`fromFirst`: after the first picture); one step each `dwell` ms after its frame is
// shown. A step that is a list is a burst: its frames `gap` ms apart, the step's wait taken from its last.
const CELLS = {
  JUMP: { afterMs: 500, path: [N - 1], dwell: 0 },
  BURST: { afterMs: 3000, path: Array.from({ length: 6 }, (_, b) => up(5 * b, 5 * b + 5)), dwell: 100, gap: 30 },
  SMALL: { fromFirst: true, afterMs: 1000, path: [N - 1, ...Array.from({ length: 15 }, (_, k) => N - 2 - k)], dwell: 100, whole: true },
  // A step 215 ms is a quarter of the median frame's time at 20 Mbit/s: docs/design/evidence/list-every-gesture.md §10.
  NORMAL: { afterMs: 3000, path: up(0, 12), dwell: 100 },
  RUN: { afterMs: 3000, path: [up(0, 24)], dwell: 100, gap: 215 },
  FLICK: { afterMs: 3000, path: [up(0, 24)], dwell: 100, gap: 16 },
  JUMPS: { afterMs: 3000, path: [30, 25, 35], dwell: 100 },
  "TURN-CLOCK": { afterMs: 3000, path: [[...up(0, 24), ...up(16, 23).reverse()]], dwell: 100, gap: 215 },
  // A scroll during the opening's fill, where today sends frames twice.
  "OPEN-SCROLL": { fromFirst: true, afterMs: 300, path: [up(0, 8)], dwell: 100, gap: 215 },
  // With no store, frame 0 is let go once the view moves past its memory window, and asked again on the return.
  RETURN: { afterMs: 3000, path: [N - 1, 0], dwell: 100, query: `&opts=${encodeURIComponent(JSON.stringify({ cache: null }))}` },
  // The lossless press on the frame in view (PAIR only): at rest, and during the opening's fill. Judged: press to "✓ Lossless".
  PRESS: { afterMs: 3000, path: [], dwell: 0, press: true },
  "PRESS-FILL": { fromFirst: true, afterMs: 300, path: [], dwell: 0, press: true },
};
const RUN = path.join(BASE, "target/against-today");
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

// A server for each tree and flags in use, a static host for each tree, all on one certificate.
const cert = path.join(BASE, "server/dev-cert");
const sha = JSON.parse(readFileSync(path.join(BASE, "client/dev-transport.json"))).cert_sha256;
// Under --root a series is dialled by its id's bytes in hex, as scripts/demo-pair.sh lays them.
const hex = (id) => Buffer.from(id).toString("hex");
const exactId = PAIR && meta.exactSeries;
if (PAIR) {
  mkdirSync(path.join(RUN, "root/id"), { recursive: true });
  for (const id of [env.VIEW, exactId]) rmSync(path.join(RUN, `root/id/${hex(id)}.sbnd`), { force: true }), symlinkSync(path.resolve(PAIR, `${id}.sbnd`), path.join(RUN, `root/id/${hex(id)}.sbnd`));
}
writeFileSync(path.join(RUN, "transport.json"), JSON.stringify({ wt_url: `https://127.0.0.1:5433/${PAIR ? `id/${hex(env.VIEW)}` : ""}`, cert_sha256: sha }));
const keyOf = (arm) => `${ARMS[arm][0] === TODAY ? "today" : "list"}-${ARMS[arm][1].join("_")}`;
const SERVERS = Object.fromEntries([...new Set(UNITS.map(keyOf))].map((key, k) => [key, 4450 + k]));
const HOSTS = Object.fromEntries([...new Set(UNITS.map((a) => ARMS[a][0]))].map((tree, k) => [tree, 8765 + k]));
const serverLog = (key) => path.join(RUN, `server-${key}.log`);
for (const arm of UNITS) {
  const [tree, flags] = ARMS[arm], key = keyOf(arm);
  if (kids.some((c) => c.key === key)) continue;
  writeFileSync(serverLog(key), "");
  const s = run("taskset", ["-c", CPU, path.join(tree, "target/release/series-server"), "--port", String(SERVERS[key]), ...(PAIR ? ["--root", path.join(RUN, "root")] : ["--series", path.join(DIR, "series.sbnd")]),
    "--cert-pem", path.join(cert, "cert.pem"), "--key-pem", path.join(cert, "key.pem"), ...flags], tree, serverLog(key), { RUST_LOG: env.SERVER_LOG || "info,wtransport::driver::worker=debug" });
  s.key = key;
}
const hosts = Object.entries(HOSTS).map(([tree, port]) => run("taskset", ["-c", CPU, "python3", "server/dev-server.py", "--port", String(port), "--metadata", metaPath,
  "--transport", path.join(RUN, "transport.json"), ...(PAIR ? ["--exact-metadata", path.join(PAIR, `${exactId}.metadata.json`)] : [])], tree, path.join(RUN, `host-${port}.log`)));
await Promise.all([...kids.filter((c) => c.key).map((s) => ready(s, /transport=/)), ...hosts.map((h) => ready(h, /port=87/))]);

/** The view worker's events as the page hears them; its telemetry reply kept apart. */
function watch() {
  globalThis.__events = [];
  globalThis.__quality = [];
  addEventListener("DOMContentLoaded", () => {
    const el = document.getElementById("quality");
    new MutationObserver(() => globalThis.__quality.push({ t: performance.now(), text: el.hidden ? "" : el.textContent }))
      .observe(el, { childList: true, characterData: true, subtree: true, attributes: true });
  });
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
// Each message the page writes up `[epoch ms, bytes, op, resend]`, so a visit shows whether it sent the list and named a frame again.
const UP = `if (!globalThis.__up) {
  globalThis.__up = [];
  const write = WritableStreamDefaultWriter.prototype.write;
  const text = new TextDecoder();
  WritableStreamDefaultWriter.prototype.write = function (chunk) {
    if (chunk?.byteLength < 4096) globalThis.__up.push([Math.round(performance.timeOrigin + performance.now()), chunk.byteLength, ...[/"op":"(\\w+)"/, /"resend":\\[([\\d,]+)\\]/].map((re) => text.decode(chunk).match(re)?.[1] ?? null)]);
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

/** The downloader's frames taken and messages sent so far. */
const telemetry = (page) => page.evaluate(async () => {
  globalThis.__telemetry = null;
  globalThis.__view.postMessage({ kind: "telemetry", id: 1e9 });
  for (let k = 0; k < 500 && !globalThis.__telemetry; k++) await new Promise((ok) => setTimeout(ok, 10));
  const m = globalThis.__telemetry;
  const v = m?.value ?? m?.result ?? m;
  return v && JSON.parse(JSON.stringify({ arrivals: v.arrivals, sent: v.sent, allViewableMs: v.allViewableMs }));
});

/** Once the session that began past `from` in the server's log has ended: up to 90 s, as a session whose browser was killed
 *  ends at the idle timeout. */
async function sessionEnded(log, from) {
  for (let k = 0; k < 900 && !readFileSync(log, "utf8").slice(from).includes("session path"); k++) await new Promise((ok) => setTimeout(ok, 100));
}

/** The server->client link's idle spans `[from, to]` (epoch ms) of 2 ms or more, from each datagram's queued bytes (it
 *  included) as it was queued: the link empties `bytes × 8 / rate` after. */
function idleSpans(file, anchor, rateBps) {
  const spans = [];
  let empty = null;
  for (const l of readFileSync(file, "utf8").split("\n").filter(Boolean)) {
    const [ns, bytes] = l.split(" ");
    const t = anchor.epoch + Number(BigInt(ns) - anchor.mono) / 1e6;
    if (empty != null && t - empty >= 2) spans.push([Math.round(empty), Math.round(t)]);
    empty = t + (Number(bytes) * 8 * 1000) / rateBps;
  }
  return spans;
}

/** `l` on the frame in view, to "✓ Lossless" written (the page writes it only once the exact frame's digest matched). */
async function press(page) {
  const t0 = await page.evaluate(() => performance.now());
  await page.keyboard.press("l");
  for (;;) {
    const q = await page.evaluate((t0) => globalThis.__quality.filter((e) => e.t >= t0), t0);
    const done = q.find((e) => /^✓ Lossless/.test(e.text)), failed = q.find((e) => /failed/.test(e.text));
    if (done) return { pressMs: Math.round(done.t - t0), pressAt: Math.round(await page.evaluate((t) => performance.timeOrigin + t, t0)), labels: q.map((e) => e.text) };
    if (failed) return { pressError: failed.text, labels: q.map((e) => e.text) };
    if ((await page.evaluate(() => performance.now())) - t0 > STEP_MS) return { pressError: `no lossless in ${STEP_MS / 1000} s`, labels: q.map((e) => e.text) };
    await new Promise((ok) => setTimeout(ok, 5));
  }
}

async function visit(arm, link, cell) {
  const c = CELLS[cell];
  const [tree, flags] = ARMS[arm], key = keyOf(arm), query = c.query ?? "";
  const log = serverLog(key);
  const dropLog = path.join(RUN, "drops.log"), queueLog = path.join(RUN, "queue.log");
  const relay = run("taskset", ["-c", RELAY_CPU, "python3", path.join(BASE, "lab/scripts/link_impair.py"), "--self-timing", "--drop-log", dropLog,
    "--queue-log", queueLog, "--udp", `5433:${SERVERS[key]}`, "--tcp", `9700:${HOSTS[tree]}`, ...LINKS[link]], BASE);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const anchor = { mono: process.hrtime.bigint(), epoch: Date.now() };
  const logFrom = readFileSync(log, "utf8").length;
  const browser = await chromium.launch();
  const row = { arm, link, cell, fixture: env.FIXTURE || (PAIR ? env.VIEW : "dbts_b1"), frames: N, tree: tree === TODAY ? "today" : "list", flags, query, gestures: c.path };
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.addInitScript(UP);
    page.on("worker", (w) => {
      w.evaluate(UP).catch(() => {});
      if (HANDS_ON.test(w.url())) w.evaluate(LANDED).catch(() => {});
    });
    await page.goto(`http://127.0.0.1:9700/?view=worker${query}`, { waitUntil: "commit" });
    row.pageAt = Math.round(await page.evaluate(() => performance.timeOrigin));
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
    if (c.press && !r.error) Object.assign(row, await press(page));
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
  // Before the relay goes, so the browser's close reaches the server and its path line is this visit's.
  await sessionEnded(log, logFrom);
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  Object.assign(row, serverSide(log, logFrom));
  row.drops = drops(dropLog, anchor);
  row.idle = idleSpans(queueLog, anchor, RATE_BPS[link]);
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
        process.stderr.write(`${k} ${link} ${cell} ${arm}: first ${row.firstPicture} steps ${row.steps?.join(" ")} dials ${row.dials} ${row.pressMs != null ? `press ${row.pressMs} ` : ""}${row.void ? "VOID " : ""}${row.pressError ?? ""}${row.stepError ?? ""}${row.error ?? ""}\n`);
        prev = arm;
      }
    }
  }
}
stopAll();
process.exit(0);
