// WINDOW-SIZE: the reader's wait stepping and scrolling back, against the memory window's size in frames.
// The protocol: docs/client/evidence/window-size.md §2, the phone's §4.
//
//   TREE=. DIR=demo-series SET=dbts_b1 GS=1,8,16 WS=8,15,30,50 RUNS=6 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/window-size/run.mjs
//   a phone: CDP=http://127.0.0.1:9222 HOST=<this machine's Wi-Fi address>, adb reverse of 8770 + k a G, UDP 4433 + 10 k and 4434 + 10 k open;
//     ANDROID_SERIAL=<serial> where adb sees more than one device
//   the sliding arm (§4): GS=1 ARMS=S-transfer,S-transfer,S-shared, W 30 (SLIDE_W), PASSES=10 passes of 0 → 49 → 0
import { execFileSync, spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { byPid, statusKb } from "./meminfo.mjs";
import { cpuByPid, visitRenderer } from "./renderer.mjs";
import { served } from "./served.mjs";

const env = process.env;
const CDP = env.CDP, HOST = env.HOST || "127.0.0.1";
const TREE = path.resolve(env.TREE || "."), DIR = path.resolve(env.DIR || "demo-series"), SET = env.SET || "dbts_b1";
const GS = (env.GS || "1,8,16").split(","), WS = (env.WS || "8,15,30,50").split(",").map(Number);
const RUNS = Number(env.RUNS || 6), FIRST = Number(env.FIRST || 0), OUT = env.OUT || "rows.jsonl";
const ARMS = env.ARMS?.split(","), SLIDE_W = Number(env.SLIDE_W || 30), PASSES = Number(env.PASSES || 10);
if (ARMS && (ARMS.some((a) => !["S-transfer", "S-shared"].includes(a)) || GS.join() !== "1")) throw new Error("ARMS: S-transfer or S-shared, at GS=1");
const WALK_DWELL_MS = 150, SCROLL_DWELL_MS = 100, QUIET_MS = 3000, BLANK_MS = 5000;
/** The reader walks forward to HOME, steps back BACK slices once, returns, then scrolls back to 0. */
const HOME = 35, BACK = 10;
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const CONTROLLER = readFileSync(path.join(TREE, "client/view/controller.js"), "utf8");

const RUN = path.join(TREE, "target/window-size");
mkdirSync(RUN, { recursive: true });
const kids = [];
const run = (cmd, args, log) => {
  const c = spawn(cmd, args, { cwd: TREE, stdio: ["ignore", "pipe", "pipe"], detached: true });
  if (log) for (const s of [c.stdout, c.stderr]) s.on("data", (d) => appendFileSync(log, d));
  kids.push(c);
  return c;
};
process.on("exit", () => { for (const c of kids) try { process.kill(-c.pid, "SIGKILL"); } catch {} });
const ready = (c, re) => new Promise((ok, no) => {
  let out = "";
  const read = (d) => { out += d; if (re.test(out)) ok(); };
  c.stdout.on("data", read);
  c.stderr.on("data", read);
  c.once("exit", (code) => no(new Error(`exited ${code}: ${out}`)));
});

const cert = JSON.parse(readFileSync(path.join(TREE, "client/dev-transport.json"))).cert_sha256;
const certArgs = ["--cert-pem", path.join(TREE, "server/dev-cert/cert.pem"), "--key-pem", path.join(TREE, "server/dev-cert/key.pem")];
const SERIES = {};
for (const [k, g] of GS.entries()) {
  const id = `${SET}-q8-g${g}`, meta = JSON.parse(readFileSync(path.join(DIR, `${id}.metadata.json`)));
  const [view, exact, host] = [4433 + 10 * k, 4434 + 10 * k, 8770 + k];
  for (const [name, port] of [["view", view], ["exact", exact]]) {
    writeFileSync(path.join(RUN, `${id}-${name}.json`), JSON.stringify({ wt_url: `https://${HOST}:${port}/`, cert_sha256: cert }));
  }
  const servers = [[view, id], [exact, meta.exactSeries]].map(([port, s]) =>
    run(path.join(TREE, "target/release/series-server"), ["--port", String(port), "--series", path.join(DIR, `${s}.sbnd`), ...certArgs], path.join(RUN, `${s}.log`)));
  const web = run("python3", ["server/dev-server.py", "--port", String(host), "--metadata", path.join(DIR, `${id}.metadata.json`),
    "--transport", path.join(RUN, `${id}-view.json`), "--exact-metadata", path.join(DIR, `${meta.exactSeries}.metadata.json`),
    "--exact-transport", path.join(RUN, `${id}-exact.json`)], path.join(RUN, `host-${id}.log`));
  await Promise.all([...servers.map((s) => ready(s, /transport=/)), ready(web, /port=87/)]);
  const sample = meta.channels === 3 || meta.bitsStored <= 8 ? 1 : 2;
  SERIES[g] = { id, n: meta.frameCount, host, frameBytes: meta.width * meta.height * (meta.channels ?? 1) * sample };
}

const phone = CDP && (await chromium.connectOverCDP(CDP));
const system = phone && (await phone.newBrowserCDPSession());

const adb = (...a) => {
  try {
    return execFileSync("adb", ["shell", ...a], { maxBuffer: 1 << 26, stdio: ["ignore", "pipe", "pipe"] }).toString();
  } catch (e) {
    throw new Error(`adb ${a.join(" ")}: ${String(e.stderr || e.message).trim().split("\n")[0]}`);
  }
};
const celsius = () => Number(/temperature: (\d+)/.exec(adb("dumpsys", "battery"))[1]) / 10;
const renderers = async () =>
  (await system.send("SystemInfo.getProcessInfo")).processInfo.filter((p) => p.type === "renderer").map((p) => p.id);
/** Each renderer's CPU seconds through adb: Android's /proc hides them from the browser (hidepid), not from the shell user. */
const renderersCpu = async () => cpuByPid(adb("cat", ...(await renderers()).map((pid) => `/proc/${pid}/stat`), "2>/dev/null;", "true"));
/** Milliseconds until renderer `pid` leaves the process list, polled for 15 s; null if it stays, so the next visit may share it. */
async function exited(pid) {
  for (const t0 = Date.now(); Date.now() - t0 < 15000; await new Promise((ok) => setTimeout(ok, 250))) {
    if (!(await renderers()).includes(pid)) return Date.now() - t0;
  }
  return null;
}

/** The view worker's events as the page hears them, on now()'s clock. */
function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") {
          globalThis.__events.push({ t: performance.timeOrigin + performance.now(), type: m.type, i: m.i, fillMs: m.fillMs, about: m.about, scope: m.scope, reason: m.reason, decoded: m.decoded, delivered: m.delivered });
        }
        return fn.call(this, e);
      });
    },
  });
}

/** `__walk(path, dwell)`: each step of `path` set on the slider and its paint awaited, then `dwell` ms; throws on a failure or 60 s without the paint. */
function walker() {
  const pause = (ms) => new Promise((ok) => setTimeout(ok, ms));
  const go = async (to) => {
    const el = document.getElementById("slice");
    const t0 = performance.timeOrigin + performance.now();
    el.value = String(to);
    el.dispatchEvent(new Event("input"));
    for (;;) {
      await pause(2);
      const e = globalThis.__events;
      const bad = e.find((x) => x.type === "failed" && x.t >= t0);
      if (bad) throw new Error(`${bad.scope}: ${bad.reason}`);
      const s = e.find((x) => x.type === "shown" && x.i === to && x.t >= t0);
      if (s) return { to, t0, shown: s };
      if (performance.timeOrigin + performance.now() - t0 > 60000) throw new Error(`${to}: no paint in 60 s`);
    }
  };
  globalThis.__walk = async (path, dwell) => {
    const steps = [];
    for (const to of path) {
      steps.push(await go(to));
      await pause(dwell);
    }
    return steps;
  };
}

/** One step's wait from the step to the draw, and whether its frame was decoded before the step (held). */
function wait(step) {
  const a = step.shown.about ?? {}, s = a.stamps ?? {};
  const held = !(s.decodeEnd > step.t0);
  return { to: step.to, total: Math.round(a.drawn - step.t0), held, fromCache: Boolean(s.cacheRead), decode: held ? 0 : Math.round(s.decodeEnd - s.decodeStart) };
}

async function visit(g, w, arm) {
  const S = SERIES[g];
  const browser = phone ? null : await chromium.launch();
  const row = { g: Number(g), w, mb: Math.round((S.frameBytes * w) / 1e6), id: S.id, ...(arm && { arm }) };
  let page, renderer, cpuBefore, context;
  try {
    if (phone) cpuBefore = await renderersCpu();
    // A sliding visit's own context, so its renderer is new, where the browser makes one.
    if (phone && arm) context = await phone.newContext().catch(() => null);
    if (arm) row.context = phone ? (context ? "new" : "default") : "new browser";
    page = phone ? await (context ?? phone.contexts()[0]).newPage() : await browser.newPage({ viewport: { width: 1024, height: 768 } });
    if (phone) {
      await page.goto(`http://127.0.0.1:${S.host}/client/viewer/slider.js`);
      await page.evaluate(async () => { const d = await navigator.storage.getDirectory(); for await (const k of d.keys()) await d.removeEntry(k, { recursive: true }); });
      row.deviceMemory = await page.evaluate(() => navigator.deviceMemory ?? null);
    }
    await page.route("**/client/view/controller.js", (r) => r.fulfill({ body: served(CONTROLLER, S.frameBytes, w), contentType: "text/javascript" }));
    await page.addInitScript(watch);
    await page.addInitScript(walker);
    const opts = arm === "S-shared" ? `?opts=${encodeURIComponent(JSON.stringify({ pixels: "shared" }))}` : "";
    await page.goto(`http://127.0.0.1:${S.host}/${opts}`, { waitUntil: "commit" });
    const filled = await page.waitForFunction(() => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const f = e.find((x) => x.type === "progress" && x.fillMs != null);
      return f && { fillMs: f.fillMs };
    }, null, { timeout: 180000, polling: 20 }).then((h) => h.jsonValue());
    if (filled.error) throw new Error(filled.error);
    row.fillMs = Math.round(filled.fillMs);
    if (ARMS) {
      await slide(page, row, renderer = phone && visitRenderer(cpuBefore, await renderersCpu()), cpuBefore);
      return row;
    }
    const r = await page.evaluate(async ({ home, back, walkMs, scrollMs, quietMs }) => {
      const pause = (ms) => new Promise((ok) => setTimeout(ok, ms));
      try {
        await globalThis.__walk([...Array(home).keys()].map((i) => i + 1), walkMs);
        await pause(quietMs);
        const [step] = await globalThis.__walk([home - back], 0);
        await globalThis.__walk([home], 0);
        await pause(quietMs);
        const scroll = await globalThis.__walk([...Array(home).keys()].reverse(), scrollMs);
        return { step, scroll };
      } catch (e) {
        return { error: e.message };
      }
    }, { home: HOME, back: BACK, walkMs: WALK_DWELL_MS, scrollMs: SCROLL_DWELL_MS, quietMs: QUIET_MS });
    if (r.error) throw new Error(r.error);
    row.back = wait(r.step);
    const scroll = r.scroll.map(wait);
    const stalls = scroll.filter((s) => !s.held);
    row.scroll = { steps: scroll.length, stalls: stalls.length, stalledMs: stalls.reduce((a, s) => a + s.total, 0), waits: stalls.map((s) => s.total) };
    if (phone) {
      renderer = visitRenderer(cpuBefore, await renderersCpu());
      row.renderer = renderer;
      row.scrollEnd = byPid(adb("dumpsys", "meminfo"), renderer.pid);
      if (row.scrollEnd.pssKb === null) throw new Error(`adb dumpsys meminfo: no PSS line for renderer pid ${renderer.pid}`);
    }
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    if (phone) {
      try {
        if (renderer) {
          await page.goto("about:blank");
          await new Promise((ok) => setTimeout(ok, BLANK_MS));
          row.blank = byPid(adb("dumpsys", "meminfo"), renderer.pid);
        }
        row.celsius = celsius();
      } catch (e) {
        row.error ??= e.message.split("\n")[0];
      }
    }
    await (phone ? (context ?? page)?.close() : browser.close());
    try {
      if (renderer) row.rendererExitMs = await exited(renderer.pid);
    } catch (e) {
      row.error ??= e.message.split("\n")[0];
    }
  }
  return row;
}

/** The sliding arm's passes, 0 → n − 1 → 0 at the scroll's pace, each pass's renderer memory, frames decoded and bytes delivered. */
async function slide(page, row, renderer, cpuBefore) {
  const counts = () => page.evaluate(() => {
    const e = globalThis.__events.findLast((x) => x.decoded != null);
    return { decoded: e.decoded, delivered: e.delivered };
  });
  const n = SERIES[1].n, path = [...Array(n - 1).keys()].map((i) => i + 1).concat([...Array(n - 1).keys()].reverse());
  if (renderer) Object.assign(row, { renderer, fresh: !cpuBefore.has(renderer.pid) });
  row.atFill = await counts();
  row.passes = [];
  for (let k = 1, before = row.atFill; k <= PASSES; k++) {
    const t0 = Date.now();
    const steps = (await page.evaluate(({ path, dwell }) => globalThis.__walk(path, dwell), { path, dwell: SCROLL_DWELL_MS })).map(wait);
    const after = await counts(), stalls = steps.filter((s) => !s.held);
    const pass = { pass: k, ms: Date.now() - t0, steps: steps.length, stalls: stalls.length, stalledMs: stalls.reduce((a, s) => a + s.total, 0),
      decoded: after.decoded - before.decoded, delivered: after.delivered - before.delivered };
    if (renderer) Object.assign(pass, byPid(adb("dumpsys", "meminfo"), renderer.pid), statusKb(adb("cat", `/proc/${renderer.pid}/status`)));
    row.passes.push(pass);
    process.stderr.write(`  ${row.arm} pass ${k}: ${pass.decoded} decoded, ${pass.stalls} stalls${renderer ? `, PSS ${pass.pssKb} kB, RSS ${pass.vmRssKb} + swap ${pass.vmSwapKb} kB` : ""}\n`);
    before = after;
  }
}

if (ARMS) {
  for (const [k, arm] of ARMS.entries()) {
    const row = { round: k, t: new Date().toISOString(), ...(await visit("1", SLIDE_W, arm)) };
    appendFileSync(OUT, JSON.stringify(row) + "\n");
    process.stderr.write(`${k} ${arm}: ${row.error ?? `${row.passes.length} passes`}\n`);
  }
  process.exit(0);
}

// Each G's arms: every W, and W 15 again as the A/A, interleaved by a Williams square.
for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const g of GS) {
    let prev = null;
    for (const label of order([...WS.map(String), "AA"], k)) {
      const w = label === "AA" ? 15 : Number(label);
      const row = { round: k, prev, t: new Date().toISOString(), label, ...(await visit(g, w)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      process.stderr.write(`${k} g${g} ${label}: ${row.error ?? `back ${row.back.total} ms${row.back.held ? " held" : ""}, scroll ${row.scroll.stalls} stalls ${row.scroll.stalledMs} ms`}\n`);
      prev = label;
    }
  }
}
process.exit(0);
