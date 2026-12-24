// A play under nearby, then a reader's steps at its period, every frame in the device's cache first, on the product's viewer in headless Chromium, each
// frame's time split by its own stamps: docs/client/evidence/play-outruns-decode.md §Protocol
//
//   NODE_PATH=$(npm root -g) node lab/viewer/play-lag/run.mjs URL [--label L] [--frames K] >> rows.jsonl
//     URL the page's origin, its series' metadata naming frameTimeMs (serve.sh); K frames played from frame 0 (40)
import { createRequire } from "node:module";

const [origin] = process.argv.slice(2);
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const label = arg("--label", "");
const played = Number(arg("--frames", 40));
const { chromium } = createRequire(import.meta.url)("playwright");

/** In the page: the view worker loaded with the tap first, its events timed, and a call of its own to it. */
function inPage() {
  const now = () => performance.timeOrigin + performance.now();
  globalThis.__events = [];
  globalThis.__strip = null;
  const Base = Worker;
  const pending = new Map();
  let next = -1;
  globalThis.Worker = class extends Base {
    constructor(url, opts) {
      const view = String(url).endsWith("/client/view/view-worker.js");
      super(view ? "/lab/viewer/play-lag/view-worker.js" : url, opts);
      if (!view) return;
      globalThis.__call = (kind) => new Promise((resolve) => { pending.set(next, resolve); this.postMessage({ id: next--, kind }); });
      let p = Base.prototype;
      while (!Object.hasOwn(p, "onmessage")) p = Object.getPrototypeOf(p);
      const { set } = Object.getOwnPropertyDescriptor(p, "onmessage");
      Object.defineProperty(this, "onmessage", {
        set: (h) => set.call(this, (e) => {
          const d = e.data;
          if (d?.kind === "reply" && pending.has(d.id)) return void (pending.get(d.id)(d.value), pending.delete(d.id));
          if (d?.kind === "event" && d.type !== "progress") globalThis.__events.push({ t: now(), type: d.type, i: d.i });
          if (d?.value?.states) globalThis.__strip = d.value;
          return h(e);
        }),
      });
    }
  };
}

const browser = await chromium.launch({ args: ["--ignore-certificate-errors"] });
const page = await (await browser.newContext({ viewport: { width: 1024, height: 768 } })).newPage();
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
await page.addInitScript(inPage);
await page.goto(`${origin}/?preset=nearby&strip=1&telemetry=1`);
await page.waitForFunction(() => globalThis.__events?.some((e) => e.type === "shown"), null, { timeout: 60000 });
const n = await page.evaluate(() => Number(document.getElementById("slice").max) + 1);
const view = () => page.workers().find((w) => w.url().endsWith("/lab/viewer/play-lag/view-worker.js"));
const strip = () => page.evaluate(() => globalThis.__strip);
const tapLen = () => view().evaluate(() => globalThis.__tap.length);

/** Until `current` is shown and no frame has landed for 1.5 s, or `ms`: the strip then. A frame read from the cache
 * shows as kept, not owed, until it lands, so the strip alone does not say the window is done. */
async function settled(current, ms = 60000) {
  const until = Date.now() + ms;
  let s;
  do {
    await page.waitForTimeout(250);
    s = await strip();
  } while (Date.now() < until && (!s || s.current !== current || !(await view().evaluate(() => {
    const last = globalThis.__tap.findLast((r) => r.k === "in");
    return !last || performance.timeOrigin + performance.now() - last.t > 1500;
  }))));
  return s;
}

// Every frame into the device's cache: a scroll to the end, then rest until none is owed and none unasked.
for (let i = 1; i < n; i++) {
  await page.keyboard.press("ArrowRight");
  await page.waitForTimeout(150);
}
let s = await settled(n - 1);
const cachedAll = !s.states.some((x) => x === 0 || x === 1);

/** A jump's refill from the cache: from the key to the last frame of the window landing, and the frames it decoded. */
async function refill(key, to) {
  const from = await tapLen();
  const t0 = await view().evaluate(() => performance.timeOrigin + performance.now());
  await page.keyboard.press(key);
  const st = await settled(to);
  const ins = (await view().evaluate((k) => globalThis.__tap.slice(k), from)).filter((r) => r.k === "in");
  const held = st.states.flatMap((x, i) => (x === 3 ? [i] : []));
  const mine = ins.filter((r) => held.includes(r.i));
  const last = Math.max(...mine.map((r) => r.t));
  return { key, frames: mine.length, held: held.length, ms: Math.round(last - t0), per_s: +((mine.length * 1000) / (last - t0)).toFixed(2),
    decode_ms: mine.map((r) => Math.round(r.stamps.decodeEnd - r.stamps.decodeStart)) };
}
const refills = [await refill("Home", 0), await refill("End", n - 1), await refill("Home", 0)];

// The play: from frame 0 at rest, `played` frames on the cine's own clock, then a pause.
s = await settled(0);
const fromTap = await tapLen();
const fromEvents = await page.evaluate(() => globalThis.__events.length);
const stepMs = await page.evaluate(() => fetch("/series/metadata").then((r) => r.json()).then((m) => m.frameTimeMs));
const pressed = await view().evaluate(() => performance.timeOrigin + performance.now());
await page.keyboard.press(" ");
await page.waitForTimeout(played * stepMs);
await page.keyboard.press(" ");
await page.waitForTimeout(3000);
const cine = await page.evaluate(() => globalThis.__call("cine"));
const tap = await view().evaluate((k) => globalThis.__tap.slice(k), fromTap);
const events = await page.evaluate((k) => globalThis.__events.slice(k), fromEvents);

// A reader's steps at the same period from frame 0 at rest: each key's time, its frame's first paint after it.
await page.keyboard.press("Home");
await settled(0);
const fromStepTap = await tapLen();
const fromKeys = await page.evaluate(() => globalThis.__events.length);
const keys = [];
for (let i = 1; i <= 20; i++) {
  keys.push({ i, t: await page.evaluate(() => performance.timeOrigin + performance.now()) });
  await page.keyboard.press("ArrowRight");
  await page.waitForTimeout(stepMs);
}
await settled(20);
const keyEvents = await page.evaluate((k) => globalThis.__events.slice(k), fromKeys);
const stepTap = await view().evaluate((k) => globalThis.__tap.slice(k), fromStepTap);
const stepWaits = keys.map(({ i, t }) => { const e = keyEvents.find((x) => x.type === "shown" && x.i === i && x.t >= t); return e ? Math.round(e.t - t) : null; });
const telemetry = await page.evaluate(() => globalThis.__call("telemetry"));

console.log(JSON.stringify({
  label, n, step_ms: stepMs, played, at: new Date().toISOString(), cached_all: cachedAll, refills, pressed,
  cine, tap, events, keys, step_tap: stepTap, step_waits: stepWaits, from_cache: telemetry?.fromCache, link_frames: telemetry?.arrivals?.frames, errors,
}));
await browser.close();
