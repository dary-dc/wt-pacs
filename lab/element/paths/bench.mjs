// US-ELEMENT-BENCH's runner: the worker decoders (O), the element fed by WebTransport (E) and the element playing the MP4 by URL
// over HTTP/3 (U), each from the same page served by web.mjs; cells and rule in docs/design/us-element-bench.md. Each run a fresh
// browser and one arm, each arm twice a round mirrored; each set a fresh tab unshaped, then a fresh tab on the shaped link.
//
//   NODE_PATH=$(npm root -g) node lab/element/paths/bench.mjs SERIES_DIR OUT.jsonl [--rounds N] [--sets a,b] [--arms O,E,U] [--rate 2mbit]
//   SERIES_DIR as series.sh wrote it, each SET-e8.mp4 beside its view (ingest/coded-frames/mp4.mjs). Root: the shaping is tc on lo.
import { execFileSync } from "node:child_process";
import { appendFileSync, readFileSync, statSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { order } from "../../order.mjs";
import { sawtooth, STEP_MS } from "../../viewer/trace.js";
import { serveWeb, spki } from "./web.mjs";

const [dir, out] = process.argv.slice(2);
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ROUNDS = Number(arg("--rounds", 1));
const SETS = arg("--sets", "uscine_crc1,uscine_crc2,ustrus_1,usb_cine_long").split(",");
const ARMS = { O: {}, E: { play: "element" }, U: { play: "element-url" } };
const arms = arg("--arms", "O,E,U").split(",");
const RATE = arg("--rate", "2mbit");
const loopsOf = (set) => (set === "usb_cine_long" ? 2 : 3);

/** The token bucket on loopback at RATE, or none: every byte the page and the pair move passes it. */
const shape = (on) => {
  try {
    execFileSync("tc", ["qdisc", "del", "dev", "lo", "root"], { stdio: "ignore" });
  } catch {}
  if (on) execFileSync("tc", ["qdisc", "add", "dev", "lo", "root", "tbf", "rate", RATE, "burst", "32kbit", "latency", "400ms"]);
};
const unshape = () => shape(false);
/** Bytes sent on loopback so far: every byte the shaped tab moved, both ways, the page's own files included. */
const loBytes = () => Number(readFileSync("/sys/class/net/lo/statistics/tx_bytes", "utf8"));

/** In the page: every rendering step's time, epoch ms. */
const RAF = () => {
  globalThis.__raf = [];
  const tick = (t) => (globalThis.__raf.push(performance.timeOrigin + t), requestAnimationFrame(tick));
  requestAnimationFrame(tick);
};

/** Every process's CPU seconds (the browser's from DevTools, the servers' from /proc) and PSS in kB, keyed `type:pid`. */
async function usage(cdp, servers) {
  const procs = (await cdp.send("SystemInfo.getProcessInfo")).processInfo.map((p) => ({ key: `${p.type}:${p.id}`, pid: p.id, cpu: p.cpuTime }));
  const tick = 100;
  for (const [type, pids] of Object.entries(servers)) {
    for (const pid of pids) {
      try {
        const f = readFileSync(`/proc/${pid}/stat`, "utf8").split(") ")[1].split(" ");
        procs.push({ key: `${type}:${pid}`, pid, cpu: (Number(f[11]) + Number(f[12])) / tick });
      } catch {}
    }
  }
  for (const p of procs) {
    try {
      p.pss = Number(/^Pss:\s+(\d+)/m.exec(readFileSync(`/proc/${p.pid}/smaps_rollup`, "utf8"))[1]);
    } catch {
      p.pss = null;
    }
  }
  return { at: Date.now(), procs: procs.map(({ key, cpu, pss }) => ({ key, cpu, pss })) };
}

const waitShown = (tab, i, ms) => tab.waitForFunction((i) => globalThis.__paths && (globalThis.__paths.shown()?.i === i || globalThis.__paths.errors.length), i, { timeout: ms });
/** The first rendering step after frame 0 is shown, from navigation start (every arm's one origin) and from the page's `issuedAt`. */
const firstOf = (tab) => tab.evaluate(async () => {
  const p = globalThis.__paths;
  const t = await new Promise((r) => requestAnimationFrame(r));
  return { navigationMs: t, firstRafMs: performance.timeOrigin + t - p.issuedAt, errors: p.errors.map(String) };
});
/** The clip in: every frame held (O) or appended (E), or for U the video buffered whole, which Chromium may never do while paused. */
const clipIn = (tab, ms) => tab.waitForFunction(() => {
  const p = globalThis.__paths;
  const v = document.getElementById("element");
  return p && p.progress().have >= p.progress().total && (!v || (v.readyState >= 3 && v.buffered.length && v.buffered.end(0) >= v.duration - 1e-3));
}, null, { timeout: ms });

/** Playback: `loops` loops of cine from the paused clip, as race.mjs's measure 2, plus the video's own frame counts. */
const play = (tab, loops) => tab.evaluate(async (loops) => {
  const p = globalThis.__paths;
  const v = document.getElementById("element");
  const raf = globalThis.__raf;
  const before = raf.length;
  await new Promise((r) => setTimeout(r, 1000));
  const q0 = v?.getVideoPlaybackQuality();
  const logFrom = (await p.view.cine()).length;
  const started = Date.now();
  p.toggleCine();
  await new Promise((r) => setTimeout(r, (loops * p.n * 1000) / p.cineFps + 400));
  p.toggleCine();
  const q1 = v?.getVideoPlaybackQuality();
  const log = (await p.view.cine()).slice(v ? logFrom : 0);
  return {
    rafBefore: raf.slice(before), started, raf: raf.filter((t) => t >= started - 50), log, fps: p.cineFps, n: p.n, timeOrigin: performance.timeOrigin,
    quality: v ? { total: q1.totalVideoFrames - q0.totalVideoFrames, dropped: q1.droppedVideoFrames - q0.droppedVideoFrames } : null,
  };
}, loops);

/** Paused, from frame 0: every frame forward then back (63 at most each), each from the call to the rendering step that shows it. */
const steps = (tab, n) => tab.evaluate(async (n) => {
  const p = globalThis.__paths;
  const k = Math.min(n - 1, 63);
  const plan = [0, ...Array.from({ length: k }, (_, j) => j + 1), ...Array.from({ length: k }, (_, j) => k - 1 - j)];
  const rows = [];
  for (const [j, i] of plan.entries()) {
    const t0 = Date.now();
    p.show(i);
    const end = await new Promise((resolve) => {
      const look = (t) => {
        const s = p.shown();
        if (s?.i === i && s.drawnMs + p.issuedAt >= t0) return resolve(performance.timeOrigin + t);
        if (Date.now() - t0 > 3000) return resolve(null);
        requestAnimationFrame(look);
      };
      requestAnimationFrame(look);
    });
    rows.push({ kind: j === 0 ? "start" : j <= k ? "forward" : "back", i, ms: end === null ? null : end - t0 });
  }
  return rows;
}, n);

/** Scroll search: the product's wheel handler driven every STEP_MS along the drilling trace; each slice shown and when. */
const scroll = (tab, trace, every) => tab.evaluate(async ({ trace, every }) => {
  const p = globalThis.__paths;
  const canvas = document.querySelector("canvas");
  const seen = [];
  let last = null;
  let on = true;
  const watch = (t) => {
    const s = p.shown();
    if (s && (s.i !== last?.i || s.drawnMs !== last?.drawnMs)) seen.push({ i: s.i, at: performance.timeOrigin + t }), (last = s);
    if (on) requestAnimationFrame(watch);
  };
  requestAnimationFrame(watch);
  const asked = [];
  const t0 = performance.now() + every;
  for (const [k, i] of trace.entries()) {
    await new Promise((r) => setTimeout(r, t0 + k * every - performance.now()));
    const from = p.view.current;
    canvas.dispatchEvent(new WheelEvent("wheel", { deltaY: Math.sign(i - from) || 1, cancelable: true }));
    asked.push({ i, at: Date.now() });
  }
  await new Promise((r) => setTimeout(r, 3000));
  on = false;
  return { asked, seen };
}, { trace, every });

/** The lossless press on the paused slice: shown `lossless` only once its exact frame's digest has checked (client/view/controller.js). */
const exact = (tab) => tab.evaluate(async () => {
  const p = globalThis.__paths;
  const i = p.shown()?.i;
  const before = p.shown()?.quality ?? null;
  document.getElementById("lossless").click();
  const t0 = Date.now();
  while (Date.now() - t0 < 10000 && !(p.shown()?.i === i && p.shown()?.quality === "lossless")) await new Promise((r) => setTimeout(r, 20));
  return { i, before, quality: p.shown()?.quality ?? null, ms: Date.now() - t0 };
});

/** What a page said went wrong: its errors and refused requests (the visit report, which this stage does not serve, aside). */
function watch(tab, row) {
  row.page ??= [];
  tab.on("pageerror", (e) => row.page.push(`error ${e.message}`.slice(0, 200)));
  tab.on("response", (r) => r.status() >= 400 && !r.url().endsWith("/visit-report") && row.page.push(`${r.status()} ${r.url()}`));
  tab.on("requestfailed", (r) => row.page.push(`failed ${r.url()} ${r.failure()?.errorText}`));
}

async function fixture(browser, cdp, arm, set, row) {
  const lossy = `${set}-e8`;
  const meta = JSON.parse(readFileSync(path.join(dir, `${lossy}.metadata.json`)));
  row.n = meta.frameCount;
  row.bytes = { view: statSync(path.join(dir, `${lossy}.sbnd`)).size, mp4: statSync(path.join(dir, `${lossy}.mp4`)).size };
  const web = (serving = await serveWeb(dir, lossy, meta.exactSeries));
  const url = `https://127.0.0.1/?${new URLSearchParams({ paths: "1", ...ARMS[arm] })}`;
  try {
    const tab = await browser.newPage({ viewport: { width: 1280, height: 720 } });
    await tab.addInitScript(RAF);
    watch(tab, row);
    const u0 = await usage(cdp, web.pids);
    await tab.goto(url);
    await waitShown(tab, 0, 60000).catch(async (e) => {
      row.status = await tab.textContent("#status").catch(() => null);
      throw e;
    });
    row.first = await firstOf(tab);
    row.whole = await clipIn(tab, arm === "U" ? 30000 : 120000).then(() => true, (e) => (arm === "U" ? false : Promise.reject(e)));
    const u1 = await usage(cdp, web.pids);
    row.play = await play(tab, loopsOf(set));
    const u2 = await usage(cdp, web.pids);
    row.steps = await steps(tab, row.n);
    const u3 = await usage(cdp, web.pids);
    row.scroll = await scroll(tab, sawtooth(row.n), STEP_MS);
    const u4 = await usage(cdp, web.pids);
    row.exact = await exact(tab);
    row.usage = { load: [u0, u1], play: [u1, u2], steps: [u2, u3], scroll: [u3, u4] };
    row.status = await tab.textContent("#status").catch(() => null);
    await tab.close();

    const far = row.n - 1;
    const shaped = await browser.newPage({ viewport: { width: 1280, height: 720 } });
    await shaped.addInitScript(RAF);
    watch(shaped, row);
    const logFrom = web.log().length;
    const lo0 = loBytes();
    shape(true);
    const s0 = Date.now();
    await shaped.goto(url);
    const filled = clipIn(shaped, 90000).then(() => Date.now() - s0, () => null);
    await waitShown(shaped, 0, 120000);
    const first = await firstOf(shaped);
    const seek = await shaped.evaluate(async (far) => {
      const p = globalThis.__paths;
      const at = { have: p.progress().have, total: p.progress().total };
      const t0 = Date.now();
      p.show(far);
      const end = await new Promise((resolve) => {
        const look = (t) => {
          if (p.shown()?.i === far) return resolve(performance.timeOrigin + t);
          if (Date.now() - t0 > 20000) return resolve(null);
          requestAnimationFrame(look);
        };
        requestAnimationFrame(look);
      });
      return { far, at, ms: end === null ? null : end - t0, haveThen: p.progress().have, shownThen: p.shown()?.i ?? null };
    }, far);
    const fillMs = await filled;
    const wire = loBytes() - lo0;
    shape(false);
    const clip = web.log().slice(logFrom).split("\n").filter((l) => l.includes("clip.mp4"));
    row.shaped = { rate: RATE, first, seek, fillMs, wire, clipRequests: clip.map((l) => l.replace(/^.*?"(GET [^"]*)" (\d+) (\d+).*$/, "$1 $2 $3")) };
    row.h3 = web.log().split("\n").filter((l) => l.includes("clip.mp4")).every((l) => l.includes("HTTP/3.0"));
    await shaped.close();
  } finally {
    unshape();
    await web.stop();
  }
}

const { chromium } = createRequire(import.meta.url)("playwright");
const flags = ["--autoplay-policy=no-user-gesture-required", `--ignore-certificate-errors-spki-list=${spki()}`, "--origin-to-force-quic-on=127.0.0.1:443"];
let serving = null;
process.on("exit", () => (unshape(), serving?.stop()));
for (const signal of ["SIGINT", "SIGTERM"]) process.on(signal, () => process.exit(1));
for (let round = 0; round < ROUNDS; round++) {
  const once = order(arms, round);
  for (const [k, arm] of [...once, ...once.slice().reverse()].entries()) {
    const browser = await chromium.launch({ args: flags });
    const cdp = await browser.newBrowserCDPSession();
    for (const set of SETS) {
      const row = { round, run: k, arm, set, at: new Date().toISOString(), chromium: browser.version() };
      try {
        await fixture(browser, cdp, arm, set, row);
      } catch (e) {
        row.error = String(e.message ?? e).slice(0, 400);
      }
      appendFileSync(out, `${JSON.stringify(row)}\n`);
      console.log(`${arm} ${set} r${round} k${k}: ${row.error ?? `first ${Math.round(row.first.navigationMs)} ms, far ${row.shaped?.seek.ms} ms, fill ${row.shaped?.fillMs} ms`}`);
    }
    await browser.close();
  }
}
process.exit(0);
