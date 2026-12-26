/** Cine's clock in the view worker: each tick paints the frame due at its time, once. docs/client/evidence/frame-clock-in-a-worker.md §A frame clock in the view worker */

/** ms since the epoch, comparable between the page and its workers. */
export const now = () => performance.timeOrigin + performance.now();

/** Each tick paints the frame due at that time, so a late tick skips frames rather than falling behind. */
export class Cine {
  stopped = false;
  #show;
  #last = -1;

  /**
   * `t0` is when frame 0 is due, on `now()`'s clock. `log`, a lab's array, gets one entry a paint: the frame's unwrapped
   * index, the tick's time, the paint's start and end.
   */
  constructor({ fps, t0, show, log = null }) {
    this.period = 1000 / fps;
    this.log = log;
    this.t0 = t0;
    this.#show = show;
  }

  /** When the next frame not yet painted is due. */
  get due() {
    return this.t0 + (this.#last + 1) * this.period;
  }

  async tick(t) {
    const i = Math.floor((t - this.t0) / this.period);
    if (i <= this.#last || this.stopped) return;
    this.#last = i;
    const start = now();
    // A `show` may return its draw's own end, where its reply waits on a busy thread.
    const end = (await this.#show(i)) ?? now();
    this.log?.push({ i, tick: t, start, end });
  }

  /** Ticks on this thread's timer, each set for the next frame's due time from now, so lateness does not add up. */
  run() {
    const next = () => {
      if (this.stopped) return;
      this.tick(now());
      setTimeout(next, Math.max(0, this.due - now()));
    };
    setTimeout(next, Math.max(0, this.due - now()));
    return this;
  }

  stop() {
    this.stopped = true;
  }
}
