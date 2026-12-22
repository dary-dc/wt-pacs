/** The frame clock's lab tick sources, each driving a `posted` cine. docs/client/evidence/frame-clock-in-a-worker.md §A frame clock in the view worker, (a) and (d) */
import { now } from "../../client/view/clock.js";

export const LAB_SOURCES = {
  raf(c) {
    const frame = (t) => {
      if (c.stopped) return;
      c.tick(performance.timeOrigin + t, performance.timeOrigin + t);
      requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  },

  channel(c) {
    const { port1, port2 } = new MessageChannel();
    port1.onmessage = () => {
      if (c.stopped) return void port1.close();
      if (now() >= c.due) c.tick(now());
      port2.postMessage(0);
    };
    port2.postMessage(0);
  },

  /** Blocks in slices of at most one period, and yields between them so the page's messages run. */
  wait(c) {
    const cell = new Int32Array(new SharedArrayBuffer(4));
    const { port1, port2 } = new MessageChannel();
    port1.onmessage = async () => {
      if (c.stopped) return void port1.close();
      const ms = c.due - now();
      if (ms > 0) Atomics.wait(cell, 0, 0, Math.min(ms, c.period));
      if (now() >= c.due) await c.tick(now());
      port2.postMessage(0);
    };
    port2.postMessage(0);
  },
};
