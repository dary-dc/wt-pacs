// The decoded store's cells: arms C, AA (C again), D1, D3, DW and M over movements 1-6, one fresh profile a visit.
// The protocol: docs/client/evidence/cache-options.md §8.6; the commands, lab/decoded-store/README.md.
//
//   TREE=<the tip's checkout> DIR=demo-series GS=1,8 RUNS=12 STEADY_S=600 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/decoded-store/run.mjs
import { execFileSync, spawn } from "node:child_process";
import { appendFileSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const env = process.env;
const HERE = path.dirname(fileURLToPath(import.meta.url));
const TREE = path.resolve(env.TREE || "."), DIR = path.resolve(env.DIR || "demo-series"), SET = env.SET || "dbts_b1";
const GS = (env.GS || "1,8").split(","), ARMS = (env.ARMS || "C,AA,D1,D3,DW,M").split(",");
const RUNS = Number(env.RUNS || 12), FIRST = Number(env.FIRST || 0), OUT = env.OUT || "rows.jsonl";
const STEADY_MS = 1000 * Number(env.STEADY_S || 600), REOPEN_AT = 25;
const READ_MS = 150, FAST_MS = 100, QUIET_MS = 3000;
const LTE = ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"];
/** The phone: its Chrome over adb's forwarded DevTools port, the page served over `adb reverse`; no relay. */
const CDP = env.CDP, HOST = env.HOST || "127.0.0.1", ADB = env.ADB || "adb";
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");
const { patched } = await import(path.join(HERE, "patch.mjs"));
const read = (f) => readFileSync(path.join(TREE, f), "utf8");
const SOURCES = Object.fromEntries(["client/view/controller.js", "client/view/store.js", "client/view/view-worker.js", "client/viewer/viewer.js"].map((f) => [f, read(f)]));
const LAB = { "lab/decoded-store/arm.js": readFileSync(path.join(HERE, "arm.js"), "utf8"), "lab/decoded-store/reader.js": readFileSync(path.join(HERE, "reader.js"), "utf8") };

const RUN = path.join(TREE, "target/decoded-store");
mkdirSync(RUN, { recursive: true });
// A worker's worker (DW's reader) is not routed, so the host serves the arm's files from the tree.
mkdirSync(path.join(TREE, "lab/decoded-store"), { recursive: true });
for (const [f, body] of Object.entries(LAB)) writeFileSync(path.join(TREE, f), body);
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
  const take = (d) => { out += d; if (re.test(out)) ok(); };
  c.stdout.on("data", take);
  c.stderr.on("data", take);
  c.once("exit", (code) => no(new Error(`exited ${code}: ${out}`)));
});
const sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));

// One server pair and one static host per G, as lab/revisit-cost/run.mjs: the view on 44x3, its exact series on 44x4.
const cert = JSON.parse(read("client/dev-transport.json")).cert_sha256;
const certArgs = ["--cert-pem", path.join(TREE, "server/dev-cert/cert.pem"), "--key-pem", path.join(TREE, "server/dev-cert/key.pem")];
const SERIES = {};
for (const [k, g] of GS.entries()) {
  const id = `${SET}-q8-g${g}`, meta = JSON.parse(readFileSync(path.join(DIR, `${id}.metadata.json`)));
  const [view, exact, host, relayed] = [4433 + 10 * k, 4434 + 10 * k, 8770 + k, 9700 + k];
  for (const [name, port] of [["view", view + 1000], ["exact", exact + 1000]]) {
    writeFileSync(path.join(RUN, `${id}-${name}.json`), JSON.stringify({ wt_url: `https://${HOST}:${CDP ? port - 1000 : port}/`, cert_sha256: cert }));
  }
  const servers = [[view, id], [exact, meta.exactSeries]].map(([port, s]) =>
    run(path.join(TREE, "target/release/series-server"), ["--port", String(port), "--series", path.join(DIR, `${s}.sbnd`), ...certArgs], path.join(RUN, `${s}.log`)));
  const web = run("python3", ["server/dev-server.py", "--port", String(host), "--metadata", path.join(DIR, `${id}.metadata.json`),
    "--transport", path.join(RUN, `${id}-view.json`), "--exact-metadata", path.join(DIR, `${meta.exactSeries}.metadata.json`),
    "--exact-transport", path.join(RUN, `${id}-exact.json`)], path.join(RUN, `host-${id}.log`));
  await Promise.all([...servers.map((s) => ready(s, /transport=/)), ready(web, /port=87/)]);
  SERIES[g] = { id, n: meta.frameCount, g: Number(g), udp: [[view + 1000, view], [exact + 1000, exact]], host, relayed };
}

/** The view worker's events as the page hears them; the arm's own (`lab-*`) kept from the page, which knows none. */
function watch(key) {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      if (fn) globalThis.__view = this;
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind !== "event" || m.type === "renderer") return fn.call(this, e);
        const { kind, ...rest } = m;
        globalThis.__events.push({ t: performance.timeOrigin + performance.now(), ...rest });
        if (!m.type.startsWith("lab-")) return fn.call(this, e);
      });
    },
  });
  // The page's first want, less the frames the decoded store holds: the arm's want rides the dial as C's does.
  globalThis.__labFirst = async (want) => {
    if (!key) return want;
    try {
      const top = await (await navigator.storage.getDirectory()).getDirectoryHandle("decoded-store");
      const held = new Set();
      for await (const name of (await top.getDirectoryHandle(key)).keys()) held.add(Number(name));
      return want.filter((i) => !held.has(i));
    } catch {
      return want;
    }
  };
}

/** One step's wait from its stamps: stalled when its frame arrived after the step; its parts then. */
function split(t0, shown) {
  const a = shown.about ?? {}, s = a.stamps ?? {};
  const out = { to: shown.i, total: a.drawn - t0, stalled: a.arrived > t0 };
  if (!out.stalled) return out;
  const got = s.storeRead || s.cacheRead || s.lastByte;
  return Object.assign(out, {
    src: s.storeRead ? "store" : s.cacheRead ? "cache" : "wire", ask: s.ask - t0, got: got - s.ask,
    queue: s.decodeStart ? s.decodeStart - got : 0, decode: s.decodeStart ? s.decodeEnd - s.decodeStart : 0,
    decodeStart: s.decodeStart || null, decodeEnd: s.decodeEnd || null, paint: a.drawn - a.arrived,
  });
}

/** Page-side: the slider moved through `path`, each step once the last is painted plus `dwell` ms. */
async function steps({ path, dwell }) {
  const el = document.getElementById("slice");
  const out = [];
  for (const to of path) {
    const t0 = performance.timeOrigin + performance.now();
    el.value = String(to);
    el.dispatchEvent(new Event("input"));
    for (;;) {
      await new Promise((ok) => setTimeout(ok, 2));
      const e = globalThis.__events;
      const bad = e.find((x) => x.type === "failed" && x.t >= t0);
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const s = e.find((x) => x.type === "shown" && x.i === to && x.t >= t0);
      if (s) { out.push({ t0, shown: s }); break; }
      if (performance.timeOrigin + performance.now() - t0 > 60000) return { error: `${to}: no paint in 60 s` };
    }
    await new Promise((ok) => setTimeout(ok, dwell));
  }
  return { out };
}

/** CPU seconds and resident MiB of the renderers and the GPU process: /proc here, the phone's over adb. */
function procs() {
  const ticks = 100;
  const rows = CDP
    ? execFileSync(ADB, ["shell", "for p in $(pidof com.android.chrome:sandboxed_process0 com.android.chrome:privileged_process0 2>/dev/null; ps -A -o PID,NAME | awk '/chrome:(sandboxed|privileged)/{print $1}'); do echo $p $(cat /proc/$p/stat | cut -d' ' -f14,15) $(grep VmRSS /proc/$p/status | tr -s ' ' | cut -d' ' -f2) $(cat /proc/$p/cmdline | tr '\\0' ' '); done"], { encoding: "utf8" }).trim().split("\n")
    : readdirSync("/proc").filter((p) => /^\d+$/.test(p)).flatMap((p) => {
      try {
        const cmd = readFileSync(`/proc/${p}/cmdline`, "utf8").replaceAll("\0", " ");
        if (!/--type=(renderer|gpu-process)/.test(cmd)) return [];
        const stat = readFileSync(`/proc/${p}/stat`, "utf8").split(") ")[1].split(" ");
        const rss = readFileSync(`/proc/${p}/status`, "utf8").match(/VmRSS:\s+(\d+)/)[1];
        return [`${p} ${stat[11]} ${stat[12]} ${rss} ${cmd}`];
      } catch { return []; }
    });
  const sum = { renderer: { cpu: 0, rssMiB: 0 }, gpu: { cpu: 0, rssMiB: 0 } };
  for (const r of rows) {
    const [, ut, st, rss, ...cmd] = r.split(" ");
    const kind = /gpu-process|privileged/.test(cmd.join(" ")) ? "gpu" : "renderer";
    sum[kind].cpu += (Number(ut) + Number(st)) / ticks;
    sum[kind].rssMiB += Number(rss) / 1024;
  }
  return sum;
}

/** The phone's charge, voltage, temperature and thermal status, read between visits; `charging` voids the charge. */
function battery() {
  if (!CDP) return null;
  const b = execFileSync(ADB, ["shell", "dumpsys battery"], { encoding: "utf8" });
  const t = execFileSync(ADB, ["shell", "dumpsys thermalservice"], { encoding: "utf8" });
  const f = (re, s = b) => Number(s.match(re)?.[1] ?? NaN);
  return { charge: f(/Charge counter: (\d+)/), voltage: f(/voltage: (\d+)/), temperature: f(/temperature: (\d+)/),
    thermal: f(/Thermal Status: (\d+)/, t), charging: /(AC|USB|Wireless) powered: true/.test(b) };
}

/** The phone idles until its battery is within 1 °C of the run's first visit, at most 15 minutes; the wait in ms. */
let startTemperature;
async function cool() {
  if (!CDP) return 0;
  const t = Date.now();
  startTemperature ??= battery().temperature;
  while (Math.abs(battery().temperature - startTemperature) > 10 && Date.now() - t < 900000) await sleep(30000);
  return Date.now() - t;
}

/** The patched sources an arm is served: `arm` C, AA, D1, D3, DW or M; `start` the slice the visit opens at. */
function served(arm, key, start) {
  const d = { D1: { readers: 1 }, D3: { readers: 3 }, DW: { readers: 3, worker: "/lab/decoded-store/reader.js" } }[arm];
  return patched(SOURCES, { arm: d && { ...d, key, module: "/lab/decoded-store/arm.js" }, budgetMiB: arm === "M" ? 1024 : null, start });
}

async function open(S, arm, profile, start) {
  const ctx = CDP ? (await chromium.connectOverCDP(CDP)).contexts()[0] : await chromium.launchPersistentContext(profile, { viewport: { width: 1024, height: 768 } });
  const files = served(arm, S.id, start);
  // The host's own response, its headers kept (a worker's script needs the page's isolation headers), the body replaced.
  await ctx.route("**/{client/view/controller.js,client/view/store.js,client/view/view-worker.js,client/viewer/viewer.js,lab/decoded-store/*.js}", async (r) => {
    const f = new URL(r.request().url()).pathname.slice(1);
    const body = files[f] ?? LAB[f];
    if (body === undefined) return r.continue();
    const original = await r.fetch({ url: f.startsWith("lab/") ? new URL("/client/view/store.js", r.request().url()).href : undefined });
    return r.fulfill({ response: original, status: 200, body, contentType: "text/javascript" });
  });
  const page = await ctx.newPage();
  if (env.DEBUG) for (const ev of ["console", "pageerror"]) page.on(ev, (m) => appendFileSync(env.DEBUG, `${ev} ${m.text?.() ?? m.message}\n`));
  await page.addInitScript(watch, arm.startsWith("D") ? S.id : null);
  const origin = `http://127.0.0.1:${CDP ? S.host : S.relayed}`;
  // The phone keeps one profile: a visit's first open empties its origin's OPFS before the viewer loads.
  if (CDP && !start) {
    await page.goto(`${origin}/client/viewer/slider.js`);
    await page.evaluate(async () => { const r = await navigator.storage.getDirectory(); for await (const k of r.keys()) await r.removeEntry(k, { recursive: true }); });
  }
  await page.goto(`${origin}/`, { waitUntil: "commit" });
  const filled = await page.waitForFunction(() => {
    const e = globalThis.__events ?? [];
    const bad = e.find((x) => x.type === "failed");
    if (bad) return { error: `${bad.scope}: ${bad.reason}` };
    const f = e.find((x) => x.type === "progress" && x.fillMs != null);
    const s = e.find((x) => x.type === "shown");
    return f && s && { fillMs: f.fillMs, firstMs: s.drawnMs, first: s.i };
  }, null, { timeout: 180000, polling: 20 }).then((h) => h.jsonValue());
  if (filled.error) throw new Error(filled.error);
  return { ctx, page, filled };
}

/** The arm's counts, asked of the view worker. */
async function armStats(page) {
  return page.evaluate(async () => {
    const at = globalThis.__events.length;
    globalThis.__view.postMessage({ kind: "armStats" });
    for (let k = 0; k < 500; k++) {
      await new Promise((ok) => setTimeout(ok, 10));
      const e = globalThis.__events.slice(at).find((x) => x.type === "lab-arm");
      if (e) return e.stats;
    }
    return null;
  });
}

/** Every frame the controller took since event `from`: its index and stamps, for decodes in flight. */
const frames = (page, from) => page.evaluate((from) => globalThis.__events.slice(from).filter((e) => e.type === "lab-frame")
  .map(({ k, stamps: s = {} }) => [k, s.decodeStart || null, s.decodeEnd || null, s.storeRead || null, s.cacheRead || null]), from);
const mark = (page) => page.evaluate(() => globalThis.__events.length);

async function movement(page, name, path, dwell) {
  const from = await mark(page);
  const r = await page.evaluate(steps, { path, dwell });
  if (r.error) throw new Error(`${name}: ${r.error}`);
  return { steps: r.out.map((s) => split(s.t0, s.shown)), frames: await frames(page, from), procs: procs() };
}

async function visit(arm, S) {
  const relay = CDP ? null : run("taskset", ["-c", "3", "chrt", "-f", "50", "python3", path.join(TREE, "lab/scripts/link_impair.py"), "--self-timing",
    ...S.udp.flatMap(([from, to]) => ["--udp", `${from}:${to}`]), "--tcp", `${S.relayed}:${S.host}`, ...LTE]);
  let tally = "";
  if (relay) for (const s of [relay.stdout, relay.stderr]) s.on("data", (d) => (tally += d));
  if (relay) await ready(relay, /READY/);
  const profile = mkdtempSync(path.join(os.tmpdir(), "decoded-store-"));
  const row = { arm, g: S.g, id: S.id, cooledMs: await cool(), battery: [battery()] };
  let ctx;
  try {
    const n = S.n, back = [...Array(n - 1).keys()].reverse(), forth = [...Array(n).keys()].slice(1);
    let p = await open(S, arm, profile, 0);
    ctx = p.ctx;
    const page = p.page;
    row.m5 = { ...p.filled, procs: procs() };
    row.walk = (await movement(page, "walk", forth, READ_MS)).frames;
    await sleep(QUIET_MS);
    row.m1 = [];
    for (const to of S.g > 1 ? [16, 20] : [16]) {
      row.m1.push(await movement(page, `m1 ${to}`, [to], 0));
      await movement(page, "back to the end", [n - 1], QUIET_MS);
    }
    const held = arm.startsWith("D") ? await armStats(page) : null;
    row.m2 = await movement(page, "m2", back, READ_MS);
    if (held) row.m2.arm = [held, await armStats(page)];
    await movement(page, "walk", forth, READ_MS);
    await sleep(QUIET_MS);
    row.m3 = await movement(page, "m3", back, FAST_MS);
    const cpu0 = procs(), from = await mark(page), t = Date.now();
    let passes = 0, stalled = 0, fast = 0;
    for (let at = 0; Date.now() - t < STEADY_MS; at = (at + 1) % 2) {
      const minute = Math.floor((Date.now() - t) / 60000), quick = minute % 2 === 1 && fast <= minute >> 1;
      if (quick) fast += 1;
      const m = await page.evaluate(steps, { path: at ? forth : back, dwell: quick ? FAST_MS : READ_MS });
      if (m.error) throw new Error(`m6: ${m.error}`);
      passes += 1;
      stalled += m.out.map((s) => split(s.t0, s.shown)).filter((s) => s.stalled).reduce((sum, s) => sum + s.total, 0);
    }
    const took = await frames(page, from), cpu1 = procs();
    row.m6 = { ms: Date.now() - t, passes, fast, stalledMs: stalled, decodes: took.filter((f) => f[1]).length, storeReads: took.filter((f) => f[3]).length,
      cpu: { renderer: cpu1.renderer.cpu - cpu0.renderer.cpu, gpu: cpu1.gpu.cpu - cpu0.gpu.cpu }, procs: cpu1 };
    row.arm1 = await armStats(page);
    await (CDP ? page.close() : ctx.close());
    ctx = null;
    row.battery.push(battery());
    if (CDP) execFileSync(ADB, ["shell", "am force-stop com.android.chrome; am start -n com.android.chrome/com.google.android.apps.chrome.Main -d about:blank"]), await sleep(5000);
    p = await open(S, arm, profile, REOPEN_AT);
    ctx = p.ctx;
    row.m4 = { ...p.filled, procs: procs() };
    row.arm2 = await armStats(p.page);
    if (CDP) await p.page.close();
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    if (ctx && !CDP) await ctx.close();
    rmSync(profile, { recursive: true, force: true });
  }
  if (relay) await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  row.void = /VOID/.test(tally);
  row.relay = tally.match(/self-timing[^\n]*/)?.[0];
  row.battery.push(battery());
  return row;
}

for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const g of GS) {
    let prev = null;
    for (const arm of order(ARMS, k)) {
      const row = { round: k, prev, t: new Date().toISOString(), ...(await visit(arm === "AA" ? "AA" : arm, SERIES[g])) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      const m1 = row.m1?.map((m) => Math.round(m.steps[0].total)).join("/");
      process.stderr.write(`${k} g${g} ${arm}: ${row.error ?? `fill ${Math.round(row.m5.fillMs)} m1 ${m1} m6 ${row.m6.decodes}d ${row.m6.storeReads}r reopen ${Math.round(row.m4.firstMs)}/${Math.round(row.m4.fillMs)}`}${row.void ? " VOID" : ""}\n`);
      prev = arm;
    }
  }
}
process.exit(0);
