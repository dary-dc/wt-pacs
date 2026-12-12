// Protocol C's runner (docs/design/us-element.md §7.4 on claude/us-element): the element against our path in the product's
// page, one harness. Each run a fresh browser and one arm; each fixture from a fresh view served by scripts/demo-pair.sh;
// measures 1 (first picture), 2 (playback, per loop) and 3 (paused steps and jumps) as raw rows, read by read.mjs.
//
//   NODE_PATH=$(npm root -g) node lab/element/paths/race.mjs SERIES_DIR OUT.jsonl [--rounds N] [--sets a,b] [--arms E,O-hw,O-sw8,O-sw16,D]
//   SERIES_DIR as lab/element/paths/series.sh wrote it. Headless, the dry run: software decoders, `no-preference` for O-hw.
//   The phone: CDP=http://127.0.0.1:9222 DIAL=<this machine's Wi-Fi address> ... --phone (lab/element/paths/README.md §The phone).
//   --plant slow|drop7: a fault the reader must catch before the cell counts (read.mjs --planted).
import { execFileSync, spawn } from "node:child_process";
import { appendFileSync, createWriteStream } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { order } from "../../order.mjs";

const ROOT = new URL("../../..", import.meta.url).pathname;
const [dir, out] = process.argv.slice(2);
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ROUNDS = Number(arg("--rounds", 1));
const SETS = arg("--sets", "uscine_crc1,uscine_crc2,uscine_crc3,ustrus_1,usb_cine_long").split(",");
/** Each arm: the view it opens and the page's query beyond `?paths=1`. */
const ARMS = {
  E: { view: "e8", query: { play: "element" } },
  "O-hw": { view: "e8", query: { opts: JSON.stringify({ acceleration: process.env.HW ?? "no-preference" }) } },
  "O-sw8": { view: "e8", query: {} },
  "O-sw16": { view: "e16", query: {} },
  // Not protocol C's: the demo's third arm, the element never playing, our clock seeking it (us-element-play.md §7).
  D: { view: "e8", query: { play: "element-seek" } },
};
const arms = arg("--arms", "E,O-hw,O-sw8,O-sw16").split(",");
/** Loops played: three, two for the long clip (§7.4, P2). */
const loopsOf = (set) => (set === "usb_cine_long" ? 2 : 3);
const SEED = 1207;
const CDP = process.env.CDP;
const PHONE = process.argv.includes("--phone");
/** How a DevTools browser is made fresh for a run: the phone's Chrome stopped and started again. */
const RESTART = process.env.RESTART ?? "adb shell am force-stop com.android.chrome && adb shell am start -W -a android.intent.action.VIEW -d about:blank com.android.chrome >/dev/null";
const PLANT = arg("--plant", null);
/** Protocol C's P2 mutants, served in place of the product's module: none is ever in the product. */
const PLANTS = {
  slow: ["client/view/clock.js", "const start = now();", "const start = now();\n    if (i % 4 === 3) for (const u = now() + 40; now() < u; );"],
  drop7: ["client/view-element/element.js", "k++) this.#queue.push(", "k++) if (k !== 7) this.#queue.push("],
};

function serve(id) {
  return new Promise((resolve, reject) => {
    const p = spawn("bash", [path.join(ROOT, "scripts/demo-pair.sh"), dir, id], { cwd: ROOT, stdio: ["ignore", "pipe", "pipe"], detached: true });
    let said = "";
    p.stdout.on("data", (d) => ((said += d), /demo pair ready/.test(said) && resolve(p)));
    p.once("exit", (c) => reject(new Error(`demo-pair.sh ${id} exited ${c}: ${said}`)));
  });
}
const stop = (p) => { try { process.kill(-p.pid, "SIGTERM"); } catch {} };

/** The seeded jumps of cell S's sequence: each to a frame at least two from the last, within the clip. */
function jumps(n, count, seed = SEED) {
  let x = seed;
  const next = () => ((x = (x * 1103515245 + 12345) % 2 ** 31), x / 2 ** 31);
  const out = [];
  let at = 0;
  while (out.length < count) {
    const i = Math.floor(next() * n);
    if (Math.abs(i - at) >= 2) out.push((at = i));
  }
  return out;
}

/** In the page: every rendering step's time, epoch ms, from the open. */
const RAF = () => {
  globalThis.__raf = [];
  globalThis.__hidden = document.visibilityState === "hidden";
  document.addEventListener("visibilitychange", () => document.visibilityState === "hidden" && (globalThis.__hidden = true));
  const tick = (t) => (globalThis.__raf.push(performance.timeOrigin + t), requestAnimationFrame(tick));
  requestAnimationFrame(tick);
};

async function fixture(tab, arm, set, row) {
  await tab.waitForFunction(() => globalThis.__paths && (globalThis.__paths.shown()?.i === 0 || globalThis.__paths.errors.length), null, { timeout: 60000 });
  const first = await tab.evaluate(async () => {
    const p = globalThis.__paths;
    const at = await new Promise((r) => requestAnimationFrame((t) => r(performance.timeOrigin + t)));
    return { firstShownMs: p.shown()?.firstShownMs ?? null, firstRafMs: at - p.issuedAt, errors: p.errors };
  });
  // The clip in: every frame held (O) or appended and buffered (E).
  await tab.waitForFunction(() => {
    const p = globalThis.__paths;
    const v = document.getElementById("element");
    return p.progress().have >= p.progress().total && (!v || (v.readyState >= 3 && v.buffered.length && v.buffered.end(0) >= v.duration - 1e-3));
  }, null, { timeout: 120000 });
  const play = await tab.evaluate(async (loops) => {
    const p = globalThis.__paths;
    const v = document.getElementById("element");
    const raf = globalThis.__raf;
    const before = raf.length;
    await new Promise((r) => setTimeout(r, 1000));
    const quality = () => v && v.getVideoPlaybackQuality();
    const q0 = quality();
    const logFrom = (await p.view.cine()).length;
    const started = Date.now();
    p.toggleCine();
    await new Promise((r) => setTimeout(r, (loops * p.n * 1000) / p.cineFps + 400));
    p.toggleCine();
    const q1 = quality();
    const log = (await p.view.cine()).slice(v ? logFrom : 0);
    return {
      rafBefore: raf.slice(before), started, raf: raf.filter((t) => t >= started - 50), log, fps: p.cineFps, n: p.n, timeOrigin: performance.timeOrigin,
      quality: v ? { total: q1.totalVideoFrames - q0.totalVideoFrames, dropped: q1.droppedVideoFrames - q0.droppedVideoFrames } : null,
    };
  }, loopsOf(set));
  const moves = await tab.evaluate(async (plan) => {
    const p = globalThis.__paths;
    const rows = [];
    for (const [kind, i] of plan) {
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
      rows.push({ kind, i, ms: end === null ? null : end - t0 });
    }
    return rows;
  }, movesOf(row.n));
  return { ...first, play, moves };
}

/** Paused, from frame 0: one forward, one back, then the jumps, counts capped by the clip (§7.4, measure 3). */
function movesOf(n) {
  const plan = [["start", 0]];
  const steps = Math.min(n - 1, 63);
  for (let k = 1; k <= steps; k++) plan.push(["forward", k]);
  for (let k = steps - 1; k >= 0; k--) plan.push(["back", k]);
  for (const i of jumps(n, Math.min(n + 4, 64))) plan.push(["jump", i]);
  return plan;
}

const { chromium } = createRequire(import.meta.url)("playwright");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/** Each run a fresh browser: launched here, or over DevTools after RESTART. */
async function fresh() {
  if (!CDP) return chromium.launch({ args: ["--autoplay-policy=no-user-gesture-required"] });
  execFileSync("bash", ["-c", RESTART], { stdio: "inherit" });
  for (let k = 0; ; k++) {
    try {
      return await chromium.connectOverCDP(CDP);
    } catch (e) {
      if (k === 100) throw e;
      await sleep(200);
    }
  }
}

/** Over DevTools, a tab in the browser's own context with the origin's storage and the HTTP cache cleared; else a new context. */
async function newTab(browser) {
  if (!CDP) return browser.newPage({ viewport: { width: 1280, height: 720 } });
  const tab = await browser.contexts()[0].newPage();
  const cdp = await tab.context().newCDPSession(tab);
  await cdp.send("Network.clearBrowserCache");
  await cdp.send("Storage.clearDataForOrigin", { origin: "http://127.0.0.1:8765", storageTypes: "all" });
  return tab;
}

/** The planted module, and a count of the times it was served: a plant never served voids the run. */
async function plant(tab) {
  const served = { n: 0 };
  if (!PLANT) return served;
  const [file, from, to] = PLANTS[PLANT];
  await tab.route(`**/${file}`, async (route) => {
    const body = await (await route.fetch()).text();
    if (!body.includes(from)) return route.abort();
    served.n += 1;
    await route.fulfill({ body: body.replace(from, to), contentType: "text/javascript" });
  });
  return served;
}

/** The phone's device log, streamed for the run (the AV1 decoder each arm got is named from it), and its battery's °C. */
function deviceLog(file) {
  execFileSync("adb", ["logcat", "-c"]);
  const sink = createWriteStream(file);
  const adb = spawn("adb", ["logcat", "-v", "epoch"], { stdio: ["ignore", "pipe", "inherit"] });
  adb.stdout.pipe(sink);
  return () => new Promise((done) => (sink.on("close", done), adb.kill()));
}
const temperature = () => Number(/temperature: (\d+)/.exec(execFileSync("adb", ["shell", "dumpsys", "battery"], { encoding: "utf8" }))?.[1]) / 10 || null;

for (let round = 0; round < ROUNDS; round++) {
  // Each arm twice a round, mirrored: its two runs are its A/A spread.
  const once = order(arms, round);
  for (const [k, arm] of [...once, ...once.slice().reverse()].entries()) {
    const browser = await fresh();
    const logged = PHONE ? deviceLog(`${out}.r${round}k${k}.logcat.txt`) : null;
    for (const set of SETS) {
      const id = `${set}-${ARMS[arm].view}`;
      const server = await serve(id);
      const tab = await newTab(browser);
      await tab.addInitScript(RAF);
      const served = await plant(tab);
      const n = (await import(path.join(dir, `${id}.metadata.json`), { with: { type: "json" } })).default.frameCount;
      const row = { round, run: k, arm, set, id, n, at: new Date().toISOString(), ...(PLANT && { plant: PLANT }) };
      // The tab's clock, which on the phone is the device log's.
      row.wallStart = await tab.evaluate(() => Date.now());
      if (PHONE) row.temperature = temperature();
      try {
        await tab.goto(`http://127.0.0.1:8765/?${new URLSearchParams({ paths: "1", ...ARMS[arm].query })}`);
        Object.assign(row, await fixture(tab, arm, set, row));
      } catch (e) {
        row.error = String(e.message ?? e);
      }
      row.status = await tab.textContent("#status").catch(() => null);
      row.hidden = await tab.evaluate(() => globalThis.__hidden).catch(() => null);
      row.wallEnd = await tab.evaluate(() => Date.now()).catch(() => null);
      if (PLANT && !served.n) row.error ??= `the plant ${PLANT} was never served`;
      appendFileSync(out, `${JSON.stringify(row)}\n`);
      console.log(`${arm} ${set} round ${round} run ${k}: ${row.error ?? `first ${Math.round(row.firstRafMs)} ms, ${row.play.log.length} logged, ${row.moves.length} moves`}`);
      await tab.close();
      stop(server);
      await new Promise((r) => setTimeout(r, 300));
    }
    await logged?.();
    await browser.close();
  }
}
process.exit(0);
