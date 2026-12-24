/** Cine's clock in the view worker: each tick paints the frame due at its time, once. docs/client/evidence/frame-clock-in-a-worker.md §A frame clock in the view worker */

/** ms since the epoch, comparable between the page and its workers. */
export const now = () => performance.timeOrigin + performance.now();

/** Each tick paints the frame due at that time, so a late tick skips frames rather than falling behind. */
export class Cine {
  stopped = false;
  #show;
  #last = -1;

  /**
   * `source`: `timeout`, or `posted` for ticks sent from outside; `t0` is when frame 0 is due, on `now()`'s clock. `log`, a lab's
   * array, gets one entry a paint: the frame's unwrapped index, the tick's time, its vsync time when the clock has one, the paint's start and end.
   */
  constructor({ fps, t0, show, source, log = null }) {
    this.period = 1000 / fps;
    this.log = log;
    this.t0 = t0;
    this.#show = show;
    if (source !== "posted") SOURCES[source](this);
  }

  /** When the next frame not yet painted is due. */
  get due() {
    return this.t0 + (this.#last + 1) * this.period;
  }

  async tick(t, vsync = null) {
    const i = Math.floor((t - this.t0) / this.period);
    if (i <= this.#last || this.stopped) return;
    this.#last = i;
    const start = now();
    // A `show` may return its draw's own end, where its reply waits on a busy thread.
    const end = (await this.#show(i)) ?? now();
    this.log?.push({ i, tick: t, vsync, start, end });
  }

  stop() {
    this.stopped = true;
  }
}

/** The tick source the worker runs on its own; a lab's others were deleted unrun, last at b1c7a996f: docs/client/evidence/frame-clock-in-a-worker.md. */
export const SOURCES = {
  timeout(c) {
    const next = () => {
      if (c.stopped) return;
      c.tick(now());
      setTimeout(next, Math.max(0, c.due - now()));
    };
    setTimeout(next, Math.max(0, c.due - now()));
  },
};
