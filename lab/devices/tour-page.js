/** The phone tour's hook in the viewer, `?tour=TOKEN&steps=…`, in the walk's frame: the part's moves, and what this open measured, told to the walk. lab/devices/README.md §The tour */

const VIEW_MODULE = new URL("./release-view.js", import.meta.url).href;
const STEP_MS = 20000;
const LOSSLESS_MS = 30000;
// After its moves, a part waits this long more for the whole series before it ends.
const WHOLE_MS = 5000;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export function tourHooks(q) {
  const token = q.get("tour");
  const tell = (what) => parent.postMessage({ tour: token, ...what }, location.origin);
  const fail = (why) => tell({ kind: "failed", why: String(why) });
  addEventListener("error", (e) => fail(`uncaught: ${e.message}`));
  addEventListener("unhandledrejection", (e) => fail(`unhandled: ${e.reason?.message ?? e.reason}`));
  return {
    check: VIEW_MODULE,
    report: ({ error }) => error && fail(error),
    arm: () => {},
    failed: fail,
    async run(page) {
      try {
        await page.view.check("watch");
        const whole = wholeSeries(page, tell);
        await until(async () => (await firstPicture(page, tell)) || page.errors.length, STEP_MS, "the first picture");
        for (const step of (q.get("steps") ?? "").split(",").filter(Boolean)) {
          await move(step, page);
          if (page.errors.length) throw new Error(page.errors[0]);
        }
        await Promise.race([whole, sleep(WHOLE_MS)]);
        tell({ kind: "done" });
      } catch (e) {
        fail(e?.message ?? e);
      }
    },
  };
}

async function until(done, ms, what) {
  for (const t0 = performance.now(); !(await done()); await sleep(20)) {
    if (performance.now() - t0 > ms) throw new Error(`${what}: not in ${ms / 1000} s`);
  }
}

/** The first picture's paint, ms from this page's navigation: true once told. */
async function firstPicture({ view }, tell) {
  const { firstPainted } = await view.check("read");
  if (firstPainted === null) return false;
  tell({ kind: "first", ms: firstPainted - performance.timeOrigin });
  return true;
}

/** Told once every entry of the delivered series came over the wire (the store starts empty): ms from the navigation, and the bytes. */
async function wholeSeries(page, tell) {
  // A level series sends each frame as its level picture and its rest: client/README.md §Deliveries.
  const entries = page.n * (/· delivery level\b/.test(document.getElementById("status").textContent) ? 2 : 1);
  for (let told = -1; ; ) {
    const { arrivals } = await page.view.metrics();
    if (arrivals.frames !== told) tell({ kind: "received", frames: (told = arrivals.frames), bytes: arrivals.bytes, entries });
    if (arrivals.frames >= entries) return tell({ kind: "whole", ms: performance.now(), bytes: arrivals.bytes });
    await sleep(50);
  }
}

/** One move: `I@MS` steps to slice I (`end`, `mid` or a number) one slice every MS ms; `+1`, `-1`; `lossless`; `waitMS`; `cineLOOPS`. */
async function move(step, page) {
  const at = step.match(/^(end|mid|\d+)@(\d+)$/);
  if (at) return scroll(page, { end: page.n - 1, mid: Math.floor(page.n / 2) }[at[1]] ?? Number(at[1]), Number(at[2]));
  if (/^[+-]1$/.test(step)) return scroll(page, page.view.current + Number(step), 0);
  if (step === "lossless") return lossless();
  if (step.startsWith("wait")) return sleep(Number(step.slice(4)));
  if (step.startsWith("cine")) return cine(page, Number(step.slice(4)));
  throw new Error(`no move ${JSON.stringify(step)}`);
}

/** Each step on time however the last went, then the last slice on screen. */
async function scroll(page, to, everyMs) {
  const from = page.view.current;
  const by = Math.sign(to - from);
  const t0 = performance.now();
  for (let i = from + by, k = 1; by && i !== to + by; i += by, k += 1) {
    const wait = t0 + k * everyMs - performance.now();
    if (wait > 0) await sleep(wait);
    page.show(i);
  }
  await until(() => page.shown()?.i === to || page.errors.length, STEP_MS, `slice ${to + 1} on screen`);
}

/** The viewer's own Lossless button pressed, as a reader would, and its label awaited. */
async function lossless() {
  const quality = document.getElementById("quality");
  const button = document.getElementById("lossless");
  await until(() => !button.hidden && quality.className === "optimal", STEP_MS, "the Lossless button");
  button.click();
  await until(() => ["lossless", "failed"].includes(quality.className), LOSSLESS_MS, "the lossless slice");
  if (quality.className === "failed") throw new Error(`Lossless: ${quality.textContent}`);
}

async function cine(page, loops) {
  page.toggleCine();
  await sleep((loops * page.n * 1000) / page.cineFps);
  page.toggleCine();
}
