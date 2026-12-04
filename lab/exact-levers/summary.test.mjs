import assert from "node:assert/strict";
import { test } from "node:test";
import { boundCut, median, paired, summarize } from "./summary.mjs";

const row = (round, arm, total, wire = 10) => ({
  round, arm, when: "rest", order: 1, link: "loopback", exact: true, press: 0, label: total, viewDoneMs: 100,
  stamps: { ask: 0, lastByte: wire, decodeStart: wire, decodeEnd: wire + 50 }, paint: { start: 0, end: 5 },
});

/** An arm is compared with base of its own round, never with base pooled: a slow round moves both. */
test("differences are paired by round", () => {
  const rows = [row(0, "base", 100), row(0, "warm", 90), row(1, "base", 300), row(1, "warm", 290)];
  const warm = summarize(rows).lines.find((l) => l.arm === "warm");
  assert.equal(warm["totalΔ"].median, -10);
  assert.equal(warm["totalΔ"].lo, -10);
});

/** A failed load or an inexact frame is counted and left out of every median. */
test("failed and inexact rows are left out", () => {
  const rows = [row(0, "base", 100), { ...row(0, "warm", 1), exact: false }, { round: 1, arm: "warm", error: "timed out" }];
  const s = summarize(rows);
  assert.equal(s.failed, 2);
  assert.equal(s.lines.find((l) => l.arm === "warm"), undefined);
});

/** The median of an even count is the mean of its middle two; the interval holds the median. */
test("median and interval", () => {
  assert.equal(median([4, 1, 3, 2]), 2.5);
  const p = paired([1, 2, 3, 4, 5, 6, 7, 8, 9]);
  assert.ok(p.lo <= p.median && p.median <= p.hi);
});

/** A load cut by its next jump before its view frames were in counts its view done up to that jump, as a lower bound; a whole one keeps its own. */
test("a cut load's view done is its next jump's time", () => {
  const load = (arm, frames) => [
    { ...row(0, arm, 100), order: 1, step: 1000, viewFrames: frames, viewDoneMs: 900 },
    { ...row(0, arm, 100), order: 2, step: 4000, viewFrames: 15, viewDoneMs: 800 },
  ];
  const [cut, , whole] = boundCut([...load("all", 9), ...load("base", 15)]);
  assert.equal(cut.viewDoneMs, 3000);
  assert.equal(cut.cut, true);
  assert.equal(whole.viewDoneMs, 900);
  const all = summarize([...load("all", 9), ...load("base", 15)]).lines.find((l) => l.arm === "all" && l.cell.endsWith("|1"));
  assert.equal(all.cut, 1);
  assert.equal(all["viewDoneΔ"].median, 2100);
});

/** A cut load is bounded by the next jump of its own round, not of another round's load in the same arm. */
test("a cut load's bound is its own round's next jump", () => {
  const load = (round, arm, frames, next) => [
    { ...row(round, arm, 100), order: 1, step: 1000, viewFrames: frames, viewDoneMs: 900 },
    { ...row(round, arm, 100), order: 2, step: next, viewFrames: 15, viewDoneMs: 800 },
  ];
  const rows = [...load(0, "base", 15, 4000), ...load(0, "all", 9, 4000), ...load(1, "all", 9, 6000)];
  const bounded = boundCut(rows).filter((r) => r.arm === "all" && r.order === 1);
  assert.deepEqual(bounded.map((r) => r.viewDoneMs), [3000, 5000]);
});
