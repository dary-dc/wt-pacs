// node client/view/clock.test.mjs — cine's clock in the view worker: which frame a tick paints, and its timer's wiring.
import assert from "node:assert/strict";
import { Cine, now } from "./clock.js";

const tests = [];
const test = (name, fn) => tests.push([name, fn]);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
/** Equal to within `now()`'s rounding: its epoch milliseconds keep about 0.25 µs. */
const near = (a, b, why) => assert.ok(Math.abs(a - b) < 0.01, `${why}: ${a}, not ${b}`);

/** A cine whose paints are recorded, on `source`. */
function rig(source, { fps = 50, lead = 30 } = {}) {
  const shown = [];
  const c = new Cine({ fps, t0: now() + lead, source, show: async (i) => void shown.push(i) });
  return { c, shown };
}

/** `performance.now` set by hand, `clock.at` ms, until `clock.restore()`: a busy host cannot move it between two reads. */
function manual(at = 1000) {
  const real = performance.now;
  const clock = { at, restore: () => (performance.now = real) };
  performance.now = () => clock.at;
  return clock;
}

/** A paint that returns its draw's end is logged with that end, not when its reply came back; one returning nothing, with now. */
test("a paint's own end is logged where it gives one", async () => {
  const c = new Cine({ fps: 50, t0: 1000, source: "posted", show: async (i) => (i === 0 ? 1003 : undefined), log: [] });
  await c.tick(1000);
  const before = now();
  await c.tick(1020);
  assert.equal(c.log[0].end, 1003);
  assert.ok(c.log[1].end >= before);
});

/** A tick paints the frame due at its time, a second tick in the same period paints nothing, and a late tick skips ahead. */
test("a tick paints the frame due at its time, once", async () => {
  const shown = [];
  const c = new Cine({ fps: 50, t0: 1000, source: "posted", show: async (i) => void shown.push(i), log: [] });
  await c.tick(990);
  await c.tick(1000, 999);
  await c.tick(1019);
  await c.tick(1045);
  assert.deepEqual(shown, [0, 2]);
  assert.deepEqual(c.log.map(({ i, tick, vsync }) => [i, tick, vsync]), [[0, 1000, 999], [2, 1045, null]]);
  assert.ok(c.log.every((e) => e.end >= e.start));
  c.stop();
  await c.tick(1100);
  assert.deepEqual(shown, [0, 2]);
});

/** A cine keeps an entry a paint only in the log a lab gave it: 1 000 paints with none hold nothing, with one hold 1 000. */
test("a cine logs its paints only into a log it was given", async () => {
  const ticks = async (c) => {
    for (let i = 0; i < 1000; i++) await c.tick(1000 + i * 20);
  };
  const unlogged = new Cine({ fps: 50, t0: 1000, source: "posted", show: async () => {} });
  await ticks(unlogged);
  assert.equal(unlogged.log, null);
  const log = [];
  await ticks(new Cine({ fps: 50, t0: 1000, source: "posted", show: async () => {}, log }));
  assert.equal(log.length, 1000);
});

/** worker-timeout: each timer is set for the next frame's due time from now, so lateness does not add up. */
test("timeout waits until the next frame is due", async () => {
  const clock = manual();
  const timer = globalThis.setTimeout;
  const set = [];
  globalThis.setTimeout = (f, ms) => set.push([f, ms]);
  try {
    const { c, shown } = rig("timeout", { fps: 50, lead: 30 });
    assert.equal(set.length, 1);
    near(set[0][1], 30, "the first wait");
    clock.at += 30 + 7;
    set[0][0]();
    globalThis.setTimeout = timer;
    await sleep(0);
    assert.deepEqual(shown, [0]);
    near(set[1][1], c.period - 7, "the second wait, for a tick 7 ms late");
    c.stop();
  } finally {
    globalThis.setTimeout = timer;
    clock.restore();
  }
});

let failed = 0;
for (const [name, fn] of tests) {
  try {
    await fn();
  } catch (e) {
    failed++;
    console.error(`FAIL ${name}: ${e.message}`);
  }
}
console.log(`clock: ${tests.length - failed}/${tests.length} passed`);
process.exit(failed ? 1 : 0);
