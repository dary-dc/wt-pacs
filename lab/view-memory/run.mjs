// The viewer under a memory limit, the memory window varied: a fresh browser a visit in its own memory cgroup, a
// load beside it; the cells interleaved. docs/client/evidence/memory-window-by-device.md §3
//
//   DIR=demo-series ID=dbts_b_max-q8-g1 LIMITS=512,1024,2048,4096 WINDOWS=64,128,256,512,1024 RUNS=3 OUT=rows.jsonl \
//     NODE_PATH=$(npm root -g) node lab/view-memory/run.mjs
//   CGROUP=/sys/fs/cgroup/memory/... the cgroup v1 memory directory the visits' groups are made under (default: this shell's)
import { spawn } from "node:child_process";
import { appendFileSync, chmodSync, mkdirSync, readFileSync, rmdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { order } from "../order.mjs";

const env = process.env;
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const DIR = path.resolve(env.DIR || "demo-series"), ID = env.ID || "dbts_b_max-q8-g1";
const LIMITS = (env.LIMITS || "512,1024,2048,4096").split(",").map(Number);
const WINDOWS = (env.WINDOWS || "64,128,256,512,1024").split(",").map(Number);
const RUNS = Number(env.RUNS || 3), FIRST = Number(env.FIRST || 0), OUT = env.OUT || "rows.jsonl";
/** The load beside the browser, as a share of the limit: memory another app holds, touched once and kept. */
const LOAD_SHARE = Number(env.LOAD_SHARE || 0.25);
const CINE_MS = 8000;
const CG_ROOT = env.CGROUP || path.join("/sys/fs/cgroup/memory", readFileSync("/proc/self/cgroup", "utf8").match(/^\d+:memory:(.*)$/m)[1]);
const RUN = path.join(ROOT, "target/view-memory");
mkdirSync(RUN, { recursive: true });

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;

const kids = [];
const run = (cmd, args, log) => {
  const c = spawn(cmd, args, { cwd: ROOT, stdio: ["ignore", "pipe", "pipe"], detached: true });
  if (log) { c.stdout.on("data", (d) => appendFileSync(log, d)); c.stderr.on("data", (d) => appendFileSync(log, d)); }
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

const cert = JSON.parse(readFileSync(path.join(ROOT, "client/dev-transport.json"))).cert_sha256;
for (const [name, port] of [["lossy", 4433], ["exact", 4434]]) {
  writeFileSync(path.join(RUN, `${name}-transport.json`), JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: cert }));
}
const certArgs = ["--cert-pem", "server/dev-cert/cert.pem", "--key-pem", "server/dev-cert/key.pem"];
const SERVER = path.join(ROOT, "target/release/series-server");
await Promise.all([
  ready(run(SERVER, ["--port", "4433", "--series", path.join(DIR, `${ID}.sbnd`), ...certArgs], path.join(RUN, "lossy.log")), /transport=/),
  ready(run(SERVER, ["--port", "4434", "--series", path.join(DIR, `${EXACT}.sbnd`), ...certArgs], path.join(RUN, "exact.log")), /transport=/),
  ready(run("python3", ["server/dev-server.py", "--port", "8765", "--metadata", path.join(DIR, `${ID}.metadata.json`),
    "--transport", path.join(RUN, "lossy-transport.json"), "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`),
    "--exact-transport", path.join(RUN, "exact-transport.json")], path.join(RUN, "host.log")), /port=8765/),
]);

const { chromium } = createRequire(import.meta.url)("playwright");
const cg = (name, file) => path.join(CG_ROOT, name, file);
const read = (name, file) => readFileSync(cg(name, file), "utf8").trim();
const mib = (bytes) => Math.round(Number(bytes) / 2 ** 20);

/** Chromium started inside the visit's cgroup: a wrapper that joins it, then execs the browser. */
function wrapper(name) {
  const file = path.join(RUN, `chromium-${name}.sh`);
  writeFileSync(file, `#!/bin/sh\necho $$ > ${cg(name, "cgroup.procs")}\nexec ${chromium.executablePath()} "$@"\n`);
  chmodSync(file, 0o755);
  return file;
}

/** Each of the browser's processes in the cgroup, by its type, PSS in MiB. */
function processes(name) {
  const out = {};
  for (const pid of read(name, "cgroup.procs").split("\n").filter(Boolean)) {
    try {
      const cmd = readFileSync(`/proc/${pid}/cmdline`, "utf8");
      const type = cmd.match(/--type=([\w-]+)/)?.[1] ?? (cmd.includes("python") ? "load" : "browser");
      const kind = type === "utility" ? `utility:${cmd.match(/--utility-sub-type=([\w.]+)/)?.[1] ?? "?"}` : type;
      out[kind] = (out[kind] ?? 0) + mib(1024 * Number(readFileSync(`/proc/${pid}/smaps_rollup`, "utf8").match(/^Pss:\s+(\d+)/m)[1]));
    } catch {}
  }
  return out;
}

/** The view worker's events as the page hears them, on the page's clock. */
function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, fillMs: m.fillMs, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

async function visit(limit, window) {
  const name = `vm-${process.pid}-${limit}-${window}`;
  mkdirSync(path.join(CG_ROOT, name));
  writeFileSync(cg(name, "memory.limit_in_bytes"), String(limit * 2 ** 20));
  writeFileSync(cg(name, "memory.swappiness"), "0");
  const row = { limit, window, id: ID, load: Math.round(limit * LOAD_SHARE), t: new Date().toISOString() };
  const load = run("python3", ["-c", `import os,sys,time
open("${cg(name, "cgroup.procs")}","w").write(str(os.getpid()))
b=bytearray(${Math.round(limit * LOAD_SHARE)}<<20)
for i in range(0,len(b),4096): b[i]=1
print("HELD",flush=True); time.sleep(3600)`]);
  await ready(load, /HELD/);
  const samples = [];
  const sample = (phase) => samples.push({ phase, mib: mib(read(name, "memory.usage_in_bytes")), by: processes(name) });
  let browser;
  try {
    browser = await chromium.launch({ executablePath: wrapper(name) });
    const context = await browser.newContext({ viewport: { width: 1024, height: 768 } });
    let routed = 0;
    await context.route("**/client/view/controller.js", async (r) => {
      const body = (await (await r.fetch()).text()).replace("const VIEW_MEMORY = 256 * 2 ** 20;", `const VIEW_MEMORY = ${window} * 2 ** 20;`);
      if (body.includes(`VIEW_MEMORY = ${window} *`)) routed += 1;
      await r.fulfill({ body, headers: { "content-type": "text/javascript", "cross-origin-resource-policy": "same-origin" } });
    });
    const page = await context.newPage();
    page.on("crash", () => (row.crash ??= { at: samples.at(-1)?.phase ?? "open" }));
    await page.addInitScript(watch);
    await page.goto("http://127.0.0.1:8765/?view=worker", { waitUntil: "commit" });
    const started = await page.waitForFunction(() => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const s = e.find((x) => x.type === "progress" && x.fillMs != null);
      return s && { t: s.t, fillMs: s.fillMs };
    }, null, { timeout: 180000, polling: 50 }).then((h) => h.jsonValue());
    if (started.error) throw new Error(started.error);
    row.fillMs = started.fillMs;
    row.routed = routed;
    await page.waitForTimeout(2000);
    sample("rest");
    row.uaMemory = await page.evaluate(async () => {
      if (!crossOriginIsolated || !performance.measureUserAgentSpecificMemory) return null;
      const m = await performance.measureUserAgentSpecificMemory();
      const by = {};
      for (const b of m.breakdown) {
        const at = b.attribution[0];
        const key = `${b.types.join("+") || "other"}:${at?.scope ?? "-"}:${(at?.url ?? "").split("/").pop()}`;
        by[key] = (by[key] ?? 0) + Math.round(b.bytes / 2 ** 20);
      }
      return { mib: Math.round(m.bytes / 2 ** 20), by };
    }).catch((e) => ({ error: e.message.split("\n")[0] }));
    const steps = (path, dwell) => page.evaluate(async ({ path, dwell }) => {
      const el = document.getElementById("slice");
      const out = [];
      for (const to of path) {
        const t0 = performance.now();
        el.value = String(to);
        el.dispatchEvent(new Event("input"));
        for (;;) {
          await new Promise((ok) => setTimeout(ok, 2));
          const e = globalThis.__events;
          const bad = e.find((x) => x.type === "failed" && x.t >= t0);
          if (bad) return { error: `${bad.scope}: ${bad.reason}`, out };
          if (e.some((x) => x.type === "shown" && x.i === to && x.t >= t0)) break;
          if (performance.now() - t0 > 60000) return { error: `${to}: no paint in 60 s`, out };
        }
        out.push(Math.round(performance.now() - t0));
        await new Promise((ok) => setTimeout(ok, dwell));
      }
      return { out };
    }, { path, dwell });
    const scroll = await steps(Array.from({ length: N - 1 }, (_, k) => k + 1), 100);
    row.scroll = scroll.out;
    sample("scroll");
    if (scroll.error) throw new Error(scroll.error);
    const jump = await steps([N - 6, 0], 1000);
    [row.back5, row.jump] = jump.out;
    sample("jump");
    if (jump.error) throw new Error(jump.error);
    const shownBefore = await page.evaluate(() => globalThis.__events.filter((x) => x.type === "shown").length);
    await page.evaluate(() => document.getElementById("cine").click());
    let peak = 0;
    for (const until = Date.now() + CINE_MS; Date.now() < until;) {
      await page.waitForTimeout(500);
      peak = Math.max(peak, mib(read(name, "memory.usage_in_bytes")));
    }
    await page.evaluate(() => document.getElementById("cine").click());
    sample("cine");
    row.cinePeak = peak;
    row.shownInCine = (await page.evaluate(() => globalThis.__events.filter((x) => x.type === "shown").length)) - shownBefore;
    await page.waitForTimeout(3000);
    sample("after");
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    row.samples = samples;
    row.peak = mib(read(name, "memory.max_usage_in_bytes"));
    row.failcnt = Number(read(name, "memory.failcnt"));
    row.oomKills = Number(read(name, "memory.oom_control").match(/oom_kill (\d+)/)?.[1] ?? 0);
    await browser?.close().catch(() => {});
    process.kill(-load.pid, "SIGKILL");
    await new Promise((ok) => setTimeout(ok, 500));
    for (const pid of read(name, "cgroup.procs").split("\n").filter(Boolean)) try { process.kill(Number(pid), "SIGKILL"); } catch {}
    await new Promise((ok) => setTimeout(ok, 500));
    try { rmdirSync(path.join(CG_ROOT, name)); } catch {}
  }
  return row;
}

const UNITS = LIMITS.flatMap((limit) => WINDOWS.map((window) => [limit, window]));
for (let k = FIRST; k < FIRST + RUNS; k++) {
  let prev = null;
  for (const [limit, window] of order(UNITS, k)) {
    const row = { round: k, prev, ...(await visit(limit, window)) };
    appendFileSync(OUT, JSON.stringify(row) + "\n");
    const s = row.scroll ?? [];
    process.stderr.write(`${k} ${limit}/${window}: fill ${row.fillMs?.toFixed?.(0)} scroll med ${s.toSorted((a, b) => a - b)[s.length >> 1]} back5 ${row.back5} jump ${row.jump} peak ${row.peak} oom ${row.oomKills} ${row.crash ? "CRASH " : ""}${row.error ?? ""}\n`);
    prev = `${limit}/${window}`;
  }
}
process.exit(0);
