// node lab/frame-clock/sources.test.mjs — the frame clock's lab tick sources, each one's wiring.
import assert from "node:assert/strict";
import { Cine, now } from "../../client/view/clock.js";
import { LAB_SOURCES } from "./sources.js";

const tests = [];
const test = (name, fn) => tests.push([name, fn]);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
/** Equal to within `now()`'s rounding: its epoch milliseconds keep about 0.25 µs. */
const near = (a, b, why) => assert.ok(Math.abs(a - b) < 0.01, `${why}: ${a}, not ${b}`);

/** A posted cine whose paints are recorded, ticked by the lab's `source`. */
function rig(source, { fps = 50, lead = 30 } = {}) {
  const shown = [];
  const c = new Cine({ fps, t0: now() + lead, source: "posted", show: async (i) => void shown.push(i) });
  LAB_SOURCES[source](c);
  return { c, shown };
}

/** `performance.now` set by hand, `clock.at` ms, until `clock.restore()`: a busy host cannot move it between two reads. */
function manual(at = 1000) {
  const real = performance.now;
  const clock = { at, restore: () => (performance.now = real) };
  performance.now = () => clock.at;
  return clock;
}

/** A `MessageChannel` the test pumps by hand, one task a call to `task()`: Node's loop starves timers under a self-posting port. */
function pumped() {
  const Channel = globalThis.MessageChannel;
  const posted = [];
  let channel;
  globalThis.MessageChannel = class {
    port1 = { close() {} };
    port2 = { postMessage: () => posted.push(1) };
    constructor() {
      channel = this;
    }
  };
  return { posted, task: () => channel.port1.onmessage(), restore: () => (globalThis.MessageChannel = Channel) };
}

/** worker-raf: each rAF callback is a tick at its own time, on `now()`'s clock, logged as the vsync; stop ends the loop. */
test("raf ticks at the callback's time, and stops", async () => {
  const asked = [];
  globalThis.requestAnimationFrame = (f) => asked.push(f);
  const shown = [];
  const t0 = performance.timeOrigin + 100;
  const c = new Cine({ fps: 50, t0, source: "posted", show: async (i) => void shown.push(i) });
  LAB_SOURCES.raf(c);
  assert.equal(asked.length, 1);
  asked[0](125);
  await sleep(0);
  assert.deepEqual(shown, [1]);
  assert.equal(c.log[0].vsync, t0 + 25);
  assert.equal(asked.length, 2);
  c.stop();
  asked[1](200);
  assert.equal(asked.length, 2);
  delete globalThis.requestAnimationFrame;
});

/** worker-channel: each task posts to itself again, and paints the frame once it is due, never before. */
test("channel paints each frame once due", async () => {
  const clock = manual();
  const pump = pumped();
  try {
    const { c, shown } = rig("channel", { fps: 100, lead: 20 });
    for (let task = 1; task <= 80; task++, clock.at++) {
      assert.equal(pump.posted.length, task, "one post a task");
      await pump.task();
    }
    c.stop();
    assert.deepEqual(shown, [0, 1, 2, 3, 4, 5]);
    for (const e of c.log) near(e.tick, c.t0 + e.i * c.period, `frame ${e.i}'s tick`);
  } finally {
    pump.restore();
    clock.restore();
  }
});

/** worker-wait: each task blocks at most one period, then posts to itself, so the event loop runs between slices. */
test("wait blocks in slices of a period and yields between them", async () => {
  const pump = pumped();
  const wait = Atomics.wait;
  const slices = [];
  Atomics.wait = (a, i, v, ms) => (slices.push(ms), wait(a, i, v, ms));
  const { c, shown } = rig("wait", { fps: 50, lead: 50 });
  for (let task = 1; task <= 8; task++) {
    assert.equal(pump.posted.length, task, "one post a task");
    await pump.task();
    assert.ok(slices.length <= task, `${slices.length} slices in ${task} tasks`);
  }
  c.stop();
  Atomics.wait = wait;
  pump.restore();
  assert.ok(slices.every((ms) => ms > 0 && ms <= c.period), `slices ${slices}`);
  assert.ok(shown.length >= 3 && shown[0] === 0, `painted ${shown}`);
  for (const e of c.log) assert.ok(e.tick >= c.t0 + e.i * c.period, `frame ${e.i} ticked early`);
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
console.log(`frame-clock sources: ${tests.length - failed}/${tests.length} passed`);
process.exit(failed ? 1 : 0);
