import assert from "node:assert/strict";
import { predictedWait, stallFree, verdicts } from "./summary.mjs";

/** Frames ready every 20 ms at 32 a second (31.25 ms a frame): the first frame's time is the stall-free start. */
assert.equal(stallFree([100, 120, 140, 160], 4, 32), 100);
/** Frames ready every 50 ms at 32 a second: the last frame decides, 3 frames each 18.75 ms late. */
assert.equal(stallFree([100, 150, 200, 250], 4, 32), 250 - 3 * 31.25);
/** A missing frame leaves the time unknown. */
assert.equal(stallFree([100, undefined, 200], 3, 32), null);
/** §1's model: at G = b × r exactly the wait after the first frame is nil; at half of it, (N − 1) frame times. */
assert.ok(Math.abs(predictedWait([1000, 1000, 1000], 256, 32, 50)) < 1e-9);
assert.ok(Math.abs(predictedWait([1000, 1000, 1000], 128, 32, 50) - 2 * 31.25) < 1e-9);

/** The rules on made-up cells: E waits a frame above G*, a third of the clip at half of it, as theory at 0.8; V never. */
const cell = (set, k, arm, wait, pred = wait) => ({ set, k, arm, rate: 32, n: 24, loads: 5, wait: { median: wait }, pred: { median: pred } });
const cells = ["uscine_crc1", "uscine_crc2", "uscine_crc3"].flatMap((s) => [
  cell(s, 2, "E", 10), cell(s, 1.25, "E", 30), cell(s, 0.5, "E", 250), cell(s, 0.5, "V", 0), cell(s, 0.8, "E", 100, 110)]);
assert.deepEqual(verdicts(cells), { holdsAbove: true, neededBelow: true, thresholdAsTheory: true });
/** Each rule fails on its own cell broken, and a missing cell is not known. */
assert.equal(verdicts(cells.map((c) => (c.k === 2 && c.set === "uscine_crc2" ? { ...c, wait: { median: 200 } } : c))).holdsAbove, false);
assert.equal(verdicts(cells.map((c) => (c.k === 0.5 && c.arm === "V" ? { ...c, wait: { median: 500 } } : c))).neededBelow, false);
assert.equal(verdicts(cells.map((c) => (c.k === 0.8 ? { ...c, pred: { median: 300 } } : c))).thresholdAsTheory, false);
assert.equal(verdicts(cells.filter((c) => c.k !== 0.8)).thresholdAsTheory, "not known");
assert.equal(verdicts(cells.map((c) => (c.k === 0.5 && c.arm === "E" ? { ...c, wait: { median: 150 } } : c))).neededBelow, false);
console.log("clip-switch summary: 12 claims");
