import assert from "node:assert/strict";
import { test } from "node:test";
import { median, paired, summarize } from "./summary.mjs";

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
