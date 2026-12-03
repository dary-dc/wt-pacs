/** The release round's hook in the viewer, `?round=TOKEN&steps=…&during=…`: one open timed from its navigation, its result posted to the runner. docs/phone-rows/round-3-release.md */
import { now } from "../../client/view/clock.js";

const VIEW_MODULE = new URL("./release-view.js", import.meta.url).href;
const FILL_MS = 120000;
const STEP_MS = 60000;
const STORE_MS = 30000;
const WHOLE_MS = 90000;
/** A frame's file holds its digest after its coded bytes, so one still being written is shorter: client/transport/cache.js */
const DIGEST_BYTES = 8;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function until(done, ms, what) {
  for (const t0 = performance.now(); !(await done()); await sleep(5)) {
    if (performance.now() - t0 > ms) throw new Error(`${what}: not in ${ms / 1000} s`);
  }
}

/** Frames whose file is whole in the downloader's cache, per series directory. */
async function storedFrames() {
  const counts = {};
  const root = await navigator.storage.getDirectory();
  const coded = await root.getDirectoryHandle("coded").catch(() => null);
  if (!coded) return counts;
  for await (const [series, dir] of coded.entries()) {
    const key = new URL(decodeURIComponent(series)).port;
    counts[key] = 0;
    for await (const [name, file] of dir.entries()) {
      if (/^\d+$/.test(name) && (await file.getFile()).size > DIGEST_BYTES) counts[key] += 1;
    }
  }
  return counts;
}
const total = (counts) => Object.values(counts).reduce((a, b) => a + b, 0);

export function roundHooks(q) {
  const token = q.get("round");
  const hiddenAt = [];
  const errors = [];
  const post = (body) => fetch(`/round/result?round=${token}`, { method: "POST", body: JSON.stringify(body) });
  document.addEventListener("visibilitychange", () => document.visibilityState === "hidden" && hiddenAt.push(now()));
  if (document.visibilityState === "hidden") hiddenAt.push(now());
  addEventListener("error", (e) => errors.push(`uncaught: ${e.message}`));
  addEventListener("unhandledrejection", (e) => errors.push(`unhandled: ${e.reason?.message ?? e.reason}`));
  navigator.wakeLock?.request("screen").catch(() => {});

  let finished = false;
  async function finish(page, result) {
    if (finished) return;
    finished = true;
    const failure = result.failure ?? (errors.concat(page?.errors ?? [])[0] || (hiddenAt.length ? "the page was hidden" : null));
    await post({ ...result, ok: !failure, failure });
    page?.view.close();
    await sleep(1200);
    if (q.get("wipe") === "1") location.replace(`/lab/devices/wipe.html?round=${token}`);
  }

  return {
    check: VIEW_MODULE,
    report: ({ error }) => error && finish(null, { failure: error }),
    arm: () => {},
    failed: (failure) => finish(null, { failure }),
    async run(page) {
      const result = { navigation: performance.timeOrigin, phases: [] };
      try {
        await page.view.check("watch");
        page.whole = arrivedWhole(page);
        // Steps taken while the fill still runs, from the first picture: docs/phone-rows/round-3-mobile.md, cell J.
        const during = (q.get("during") ?? "").split(",").filter(Boolean);
        // Frame 0's paint is its latest, so a step back to it or its exact frame would move the first picture: the first read is kept.
        let firstPainted = null;
        if (during.length) await until(async () => (firstPainted = (await page.view.check("read")).firstPainted) !== null || page.errors.length, FILL_MS, "the first picture");
        for (const step of during) result.phases.push({ step, during: true, ...(await phase(step, page)) });
        await until(() => page.progress().fillMs !== null || page.errors.length, FILL_MS, "fill");
        if (page.errors.length) throw new Error(page.errors[0]);
        const read = await page.view.check("read");
        firstPainted ??= read.firstPainted;
        const { held } = read;
        const m = await page.view.metrics();
        Object.assign(result, {
          firstPictureMs: firstPainted - performance.timeOrigin,
          fillMs: page.issuedAt + page.progress().fillMs - performance.timeOrigin,
          connectAtMs: page.issuedAt - performance.timeOrigin,
          frames: page.n, window: held, fromCache: m.fromCache, fromWire: m.arrivals.frames, wireBytes: m.arrivals.bytes,
          decodeMs: m.decodeMs, renderer: /swiftshader|llvmpipe|software/i.test(page.rendererName()) ? "software" : "gpu",
          cores: navigator.hardwareConcurrency, routes: page.progress().seen.routes,
          chrome: Number(navigator.userAgent.match(/Chrome\/(\d+)/)?.[1]) || null,
          screen: [innerWidth, innerHeight, devicePixelRatio],
        });
        for (const step of (q.get("steps") ?? "").split(",").filter(Boolean)) result.phases.push({ step, ...(await phase(step, page)) });
        const end = await page.view.metrics();
        Object.assign(result, { endFromCache: end.fromCache, endFromWire: end.arrivals.frames, endWireBytes: end.arrivals.bytes, link: end.link, waitingPeak: end.cached.waitingPeak });
      } catch (e) {
        result.failure = String(e?.message ?? e);
      }
      await finish(page, result);
    },
  };
}

/** One step of an open: `store`, `whole`, `jI` (a jump to I), `fMS` and `bMS` (a scroll to the last frame, to the first, a step every MS), `lI` (Lossless on I twice), `pI` (once). */
async function phase(step, page) {
  const value = Number(step.slice(1));
  if (step === "store") return store(page);
  if (step === "whole") return page.whole;
  if (step[0] === "j") return scroll(page, [value], 0);
  if (step[0] === "f") return scroll(page, Array.from({ length: page.n - 1 }, (_, k) => k + 1), value);
  if (step[0] === "b") return scroll(page, Array.from({ length: page.n - 1 }, (_, k) => page.n - 2 - k), value);
  if (step[0] === "l") return losslessTwice(page, value);
  if (step[0] === "p") return { presses: [await press(page, value)] };
  throw new Error(`no step ${JSON.stringify(step)}`);
}

/** The store's writes wait for a quiet downloader, so they follow the fill. */
async function store(page) {
  const from = now();
  const fromWire = (await page.view.metrics()).arrivals.frames;
  let stored;
  await until(async () => total((stored = await storedFrames())) >= fromWire, STORE_MS, `${fromWire} frames in the store`);
  return { storedMs: now() - from, stored };
}

/** Watched from the open on: every frame of the series arrived, from the wire or the cache, ms from the navigation; null past WHOLE_MS. */
async function arrivedWhole({ view, n }) {
  let frames = 0;
  for (const t0 = performance.now(); performance.now() - t0 < WHOLE_MS; await sleep(100)) {
    const m = await view.metrics();
    frames = m.arrivals.frames + m.fromCache;
    if (frames >= n) return { wholeMs: now() - performance.timeOrigin, frames };
  }
  return { wholeMs: null, frames };
}

/** The window held around the current frame. */
async function windowHeld({ view }) {
  await until(async () => {
    const m = await view.metrics();
    return m.have >= m.total;
  }, STEP_MS, "the window");
}

/** Each step on time however the last went; then its last frame on screen, and the window held, untimed. */
async function scroll(page, frames, everyMs) {
  await page.view.check("read");
  const steps = [];
  const t0 = now();
  for (const [k, i] of frames.entries()) {
    const wait = t0 + k * everyMs - now();
    if (wait > 0) await sleep(wait);
    steps.push([i, now()]);
    page.show(i);
  }
  const last = frames.at(-1);
  await until(() => page.shown()?.i === last || page.errors.length, STEP_MS, `frame ${last} painted`);
  if (page.errors.length) throw new Error(page.errors[0]);
  const { shows, paints } = await page.view.check("read");
  await windowHeld(page);
  return { steps: steps.map(([i, at], k) => [i, at, shows[k][2]]), paints };
}

/** Lossless on frame `i`, away to the next frame, and Lossless on `i` again: each press to its label, and where the exact frame came from. */
async function losslessTwice(page, i) {
  const presses = [];
  for (let k = 0; k < 2; k += 1) {
    const before = total(await storedFrames());
    presses.push(await press(page, i));
    if (k === 0) await until(async () => total(await storedFrames()) > before, STORE_MS, "the exact frame in the store");
    await scroll(page, [i + 1], 0);
  }
  return { presses };
}

/** Lossless on frame `i`: the press to its label, and where the exact frame came from. */
async function press(page, i) {
  const quality = document.getElementById("quality");
  const button = document.getElementById("lossless");
  await scroll(page, [i], 0);
  await until(() => !button.hidden && quality.className === "optimal", STEP_MS, "the Lossless button");
  const at = now();
  const shown = new Promise((resolve) => {
    const seen = new MutationObserver(() => ["lossless", "failed"].includes(quality.className) && (seen.disconnect(), resolve(now())));
    seen.observe(quality, { attributes: true, attributeFilter: ["class"] });
  });
  button.click();
  const ms = (await Promise.race([shown, sleep(STEP_MS).then(() => Infinity)])) - at;
  if (quality.className !== "lossless") throw new Error(`Lossless: ${quality.textContent}`);
  const { paints } = await page.view.check("read");
  return { ms, source: paints.at(-1)[3] };
}
