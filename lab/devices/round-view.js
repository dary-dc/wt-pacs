/**
 * The view's own thread, timed on that thread in either view: each paint's `ms` (upload included, on the thread that
 * paints) and the gaps between this thread's ticks. The page imports it for the page view; the view worker imports it
 * as `lab.check` for the worker view. docs/phone-rows/round-2.md §Round 2 on 2026-12-01
 */

/** ms: the ticker's period, and the gap from which a stretch of this thread counts as a long task (the Long Tasks API's 50). */
export const TICK_MS = 16;
export const LONG_MS = 50;

let paints = [];
let gaps = [];
let last = 0;
let since = 0;

/** From now on, every paint and every gap of `LONG_MS` or more on this thread is kept until `read`. */
export function watch({ controller }) {
  const paint = controller.paint;
  controller.paint = async (f, d) => {
    const p = await paint(f, d);
    paints.push([p.drawn, p.ms, p.uploaded ? 1 : 0]);
    return p;
  };
  last = since = performance.now();
  setInterval(() => {
    const t = performance.now();
    if (t - last >= LONG_MS) gaps.push([performance.timeOrigin + last, t - last]);
    last = t;
  }, TICK_MS);
}

/** What was kept since the last `read`: the paints as `[drawn, ms, uploaded]`, the long gaps as `[from, ms]`, and how long. */
export function read() {
  const t = performance.now();
  const kept = { spanMs: t - since, paints, gaps };
  paints = [];
  gaps = [];
  since = t;
  return kept;
}
