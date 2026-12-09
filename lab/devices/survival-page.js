/** The survival driver's hook in the viewer, `?survival=TOKEN`: the record sampled every 250 ms, posted each second; the post's answer may ask a press or the end. docs/phone-rows/survival-device.md */
import { now } from "../../client/view/clock.js";

const VIEW_MODULE = new URL("./survival-view.js", import.meta.url).href;
const SAMPLE_MS = 250;
const POST_EVERY = 4;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export function survivalHooks(q) {
  const token = q.get("survival");
  const errors = [];
  const events = [];
  const post = (what, body) => fetch(`/round/${what}?round=${token}`, { method: "POST", body: JSON.stringify(body) });
  const mark = (type) => events.push([type, now()]);
  for (const type of ["visibilitychange", "pageshow", "pagehide", "freeze", "resume"]) document.addEventListener(type, () => mark(`${type}:${document.visibilityState}`));
  addEventListener("online", () => mark("online"));
  addEventListener("offline", () => mark("offline"));
  navigator.connection?.addEventListener("change", () => mark(`connection:${navigator.connection.type ?? navigator.connection.effectiveType}`));
  addEventListener("error", (e) => errors.push(`uncaught: ${e.message}`));
  addEventListener("unhandledrejection", (e) => errors.push(`unhandled: ${e.reason?.message ?? e.reason}`));

  function press() {
    const button = document.getElementById("lossless");
    if (!button || button.hidden) return mark("press:no button");
    mark("press");
    button.click();
  }

  return {
    check: VIEW_MODULE,
    report: ({ error }) => error && post("result", { ok: false, failure: error }),
    arm: () => {},
    failed: (failure) => post("result", { ok: false, failure }),
    async run(page) {
      await page.view.check("watch");
      const quality = document.getElementById("quality");
      let samples = [];
      for (let k = 1; ; k += 1) {
        const s = await page.view.check("read");
        Object.assign(s, { have: page.progress().have, fillMs: page.progress().fillMs, quality: quality?.className || null, errors: errors.concat(page.errors).length });
        samples.push(s);
        if (k % POST_EVERY === 0) {
          const answer = await post("sample", { samples, events: events.splice(0) }).then((r) => r.json()).catch(() => ({}));
          samples = [];
          if (answer.press) press();
          if (answer.far) mark("far"), page.show(((page.shown()?.i ?? 0) + Math.floor(page.n / 2)) % page.n);
          if (answer.stop) break;
        }
        await sleep(SAMPLE_MS);
      }
      await post("result", { ok: true, navigation: performance.timeOrigin, issuedAt: page.issuedAt, frames: page.n, errors: errors.concat(page.errors) });
      page.view.close();
    },
  };
}
