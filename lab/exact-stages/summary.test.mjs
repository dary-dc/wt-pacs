import assert from "node:assert/strict";
import { test } from "node:test";
import { STAGES, summary } from "./summary.mjs";

const row = (order, t0, decodeMs = 42) => ({
  order, press: t0, asked: t0 + 1, resolved: t0 + 80, label: t0 + 100,
  stamps: { ask: t0 + 2, lastByte: t0 + 30, dispatched: t0 + 31, decodeStart: t0 + 33, decodeEnd: t0 + 33 + decodeMs },
  paint: { start: t0 + 82, end: t0 + 95 },
});

/** The stages tile the press-to-label span: they sum to the total, none negative, each ending where the next starts. */
test("the stages sum to the total", () => {
  const r = row(1, 1000);
  const parts = STAGES.slice(0, -1).map(([, f]) => f(r));
  assert.ok(parts.every((x) => x >= 0));
  assert.equal(parts.reduce((a, b) => a + b, 0), STAGES.at(-1)[1](r));
  assert.deepEqual(parts, [1, 1, 28, 1, 2, 42, 5, 2, 13, 5]);
});

/** A press order is its own column, its median over that order's rows alone. */
test("medians by press order", () => {
  const t = summary([row(1, 0, 40), row(1, 10, 60), row(1, 20, 44), row(2, 0)]);
  assert.match(t, /\| press 1, n=3 \| press 2, n=1 \|/);
  assert.match(t, /\| decode and check \| 44\.0 \(40\.0–60\.0\) \| 42\.0 \(42\.0–42\.0\) \|/);
});
