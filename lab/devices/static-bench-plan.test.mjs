/** node lab/devices/static-bench-plan.test.mjs — the static bench's arms and its reading. */
import assert from "node:assert/strict";
import { BENCH } from "./round.mjs";
import { DRIFT, SATURATION, WARMUP, reading, splitVerdict, staticArms } from "./static-bench-plan.mjs";

const tests = [];
const test = (name, fn) => tests.push([name, fn]);

/** Each repetition runs cell 1's eight arms and the two split arms once, in a Williams row; the drift arms close the run. */
test("each repetition holds the ten arms once, in a different order; the four drift arms last", () => {
  const arms = staticArms(3);
  assert.equal(arms.length, 3 * 10 + 4);
  const reps = [0, 1, 2].map((r) => arms.filter((a) => a.rep === r).map((a) => a.arm));
  for (const r of reps) assert.equal(new Set(r).size, 10);
  assert.notDeepEqual(reps[0], reps[1]);
  assert.deepEqual(arms.slice(-4).map((a) => [a.arm, a.drift]), [["htj2k-1", true], ["htj2k-3", true], ["view-1", true], ["view-3", true]]);
  const split = arms.find((a) => a.arm === "split-2");
  assert.deepEqual(split.sets, [{ codec: "view", decoders: 3 }, { codec: "htj2k", decoders: 2 }]);
});

/** The warm-up decodes each codec once at one decoder, apart from the timed arms, so no repetition's first arm carries it. */
test("the warm-up is each codec once, outside the timed arms", () => {
  assert.deepEqual(WARMUP.map((a) => [a.arm, a.warmup, a.rep]), [["htj2k-1", true, undefined], ["view-1", true, undefined]]);
  assert.ok(staticArms(3).every((a) => !a.warmup));
});

const row = (arm, results, extra = {}) => ({ arm, results, ...extra });
const one = (codec, decoders, effectiveMs, failure = null) => ({ codec, decoders, effectiveMs, failure });

/** Effective times that stop falling at 3 decoders read as saturation at 3; a failed row counts and moves nothing. */
test("saturation is the smallest count within the band of the next; failures are left out", () => {
  const ms = { 1: 100, 2: 55, 3: 40, 4: 38 };
  const rows = [0, 1, 2].flatMap((rep) => BENCH.decoders.map((d) => row(`htj2k-${d}`, [one("htj2k", d, ms[d])], { rep })));
  rows.push(row("htj2k-2", [one("htj2k", 2, 1, "frame 3 decoded not exact")], { rep: 0 }));
  const r = reading(rows);
  assert.equal(r.codecs.htj2k.saturation, 3);
  assert.equal(r.codecs.htj2k.effectiveMs[2], 55);
  assert.equal(r.failed, 1);
  const flat = reading(BENCH.decoders.map((d) => row(`view-${d}`, [one("view", d, 100 / d)], { rep: 0 })));
  assert.equal(flat.codecs.view.saturation, null, "still falling at 4: not reached");
  assert.equal(reading([row("view-1", [one("view", 1, 100)], { rep: 0 }), row("view-2", [one("view", 2, 100 / (1 + SATURATION) - 0.01)], { rep: 0 })]).codecs.view.saturation, null);
});

/** The end's arm more than 15 % slower than the first repetition's (not every repetition's) reads as thermal drift; within it, not. */
test("drift compares the end's arms with the first repetition's", () => {
  const rows = [
    row("view-1", [one("view", 1, 100)], { rep: 0 }), row("view-1", [one("view", 1, 200)], { rep: 1 }), row("view-1", [one("view", 1, 100 * (1 + DRIFT) + 1)], { drift: true }),
    row("view-3", [one("view", 3, 50)], { rep: 0 }), row("view-3", [one("view", 3, 50 * (1 + DRIFT) - 1)], { drift: true }),
  ];
  const d = reading(rows).codecs.view.drift;
  assert.equal(d[1].thermal, true);
  assert.equal(d[3].thermal, false);
  assert.equal(d[1].firstRep, 0.5, "rep 0 against the later repetitions: what the warm-up left");
  assert.equal(d[3].firstRep, null, "no later repetition: nothing to compare");
  assert.equal(reading([]).codecs.view.drift[1], null);
});

/** route-policy.md §6's outcomes, in frames a second: dead, better only when both rates hold, adds, and the case between. */
test("the split's verdict", () => {
  assert.match(splitVerdict(30, 20, 20, 5), /^dead/);
  assert.match(splitVerdict(30, 20, 28, 19), /^better/);
  assert.match(splitVerdict(30, 20, 28, 10), /^partial/, "the view holds but HTJ2K comes through at half: not better");
  assert.match(splitVerdict(30, 20, 25, 21), /^adds/);
  assert.match(splitVerdict(30, 20, 25, 10), /^partial/);
});

/** A set as the page records it: frames ending at `ends` (ms), its own span's effective time beside them. */
const timedSet = (codec, decoders, t0, ends) => ({ codec, decoders, t0, frames: ends.map((end) => ({ end })), effectiveMs: (Math.max(...ends) - t0) / ends.length, failure: null });
const every = (from, step, n) => Array.from({ length: n }, (_, k) => from + step * k);

/**
 * The view's frames decoded alone, before HTJ2K starts or after it ends, do not count: over the 1 s from the later start to
 * HTJ2K's last frame the view reads 5 fps (8.5 over its own span) and HTJ2K 10.
 */
test("a split arm's rates are counted over the window both sets decode in", () => {
  const split = row("split-1", [timedSet("view", 3, 0, [40, ...every(200, 200, 5), ...every(1100, 50, 5)]), timedSet("htj2k", 1, 50, every(150, 100, 10))], { rep: 0 });
  const rows = [row("view-3", [one("view", 3, 1000 / 6)], { rep: 0 }), row("htj2k-1", [one("htj2k", 1, 1000 / 20)], { rep: 0 }), split];
  const s = reading(rows).splits[1];
  assert.equal(s.together.view.toFixed(3), "5.000");
  assert.equal(s.together.htj2k.toFixed(3), "10.000");
  assert.deepEqual(s.fewest, { htj2k: 10, view: 5 }, "each set's frames inside the window");
  assert.deepEqual(reading(rows).splits[2], { missing: ["HTJ2K alone", "view together", "HTJ2K together"] });
});

/**
 * Sets that never decode together (HTJ2K done before the view's first frame) give no together rate for either set: that row is
 * left out of both medians and of `fewest`, and an arm with no other row names the two rates it lacks instead of a verdict.
 */
test("a split row with no common window counts in no rate", () => {
  const apart = row("split-1", [timedSet("view", 3, 0, every(10, 1, 20)), timedSet("htj2k", 1, 0, every(4, 0.25, 20))], { rep: 0 });
  const alone = [row("view-3", [one("view", 3, 100)], { rep: 0 }), row("htj2k-1", [one("htj2k", 1, 50)], { rep: 0 })];
  assert.deepEqual(reading([...alone, apart]).splits[1], { missing: ["view together", "HTJ2K together"] });
  const window = (rep, view, htj2k) => row("split-1", [timedSet("view", 3, 0, every(view, view, 10)), timedSet("htj2k", 1, 0, every(htj2k, htj2k, 100))], { rep });
  const s = reading([...alone, apart, window(1, 100, 10), window(2, 50, 20)]).splits[1];
  assert.equal(s.together.view, 1000 / 75, "the median of the two windowed rows, 100 and 50 ms");
  assert.equal(s.together.htj2k, 1000 / 15, "the median of the same two rows, 10 and 20 ms; with the apart row's 0.44 ms it would read 10");
  assert.deepEqual(s.fewest, { htj2k: 25, view: 10 }, "the windowed rows' counts; the apart row's 0 view frames left out");
});

let failed = 0;
for (const [name, fn] of tests) {
  try {
    fn();
    console.log(`ok   ${name}`);
  } catch (e) {
    failed++;
    console.log(`FAIL ${name}\n     ${e.message}`);
  }
}
process.exit(failed ? 1 : 0);
