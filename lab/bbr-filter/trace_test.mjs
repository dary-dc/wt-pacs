import assert from "node:assert/strict";
import { test } from "node:test";
import { readTrace } from "./trace.mjs";

const row = (t_ms, estimate, lost = 0, extra = {}) => JSON.stringify({ conn: 0, t_us: t_ms * 1000, window: 1000, lost, estimate, ...extra });

/** The time above twice the link is counted from the row that rose above it to the row that fell, and a fall is counted once. */
test("time above twice the link and the falls", () => {
  const t = readTrace([row(0, 1), row(10, 6, 0, { sample: { bw: 9, send_rate: 9, ack_rate: 20 } }), row(30, 6, 5), row(50, 2), row(60, 2)].join("\n"), 2.5);
  assert.equal(t.over2xMs, 40);
  assert.equal(t.firstOver2xMs, 10);
  assert.equal(t.firstLossMs, 30);
  assert.equal(t.decreases, 1);
  assert.equal(t.estMax, 6);
  assert.deepEqual(t.series, [[0, 1], [10, 6], [50, 2]]);
  assert.deepEqual(t.sampleMax, { bw: 9, send_rate: 9, ack_rate: 20 });
});

/** A second connection's first row is not read as a fall of the first's estimate. */
test("connections are not joined", () => {
  const t = readTrace([row(0, 9), JSON.stringify({ conn: 1, t_us: 0, window: 1, lost: 0, estimate: 1 })].join("\n"), 2.5);
  assert.equal(t.decreases, 0);
  assert.equal(t.conns, 2);
});

/** The first row's window and loss are the visit's first batch's, read before any later row overwrites them. */
test("the first batch's window", () => {
  const t = readTrace([row(0, 1, 0, { window: 24000 }), row(10, 2, 1200, { window: 30000 })].join("\n"), 2.5);
  assert.equal(t.windowFirst, 24000);
  assert.equal(t.lostFirst, 0);
});

/** The estimator's own samples: their peak, and how many sat above twice the link. */
test("the taken samples", () => {
  const t = readTrace([row(0, 1, 0, { taken: 2 }), row(10, 1, 0, { taken: 6 }), row(20, 1, 0, { taken: 4 })].join("\n"), 2.5);
  assert.equal(t.takenMax, 6);
  assert.equal(t.takenOver2x, 1);
});

/** New samples in the first connection's first 250 ms: a row repeating the last sample is not a new one, nor a later row. */
test("the first 250 ms's new samples", () => {
  const t = readTrace([row(10, 1, 0, { taken: 2 }), row(20, 1, 0, { taken: 2 }), row(30, 1, 0, { taken: 3 }), row(300, 1, 0, { taken: 5 })].join("\n"), 2.5);
  assert.equal(t.takenFirst250, 2);
});

/** The start's burst: the most bytes in flight in the first connection's first 500 ms, not a later row's or another connection's;
 * and over the first connection, not another's. */
test("the first 500 ms's bytes in flight", () => {
  const rows = [row(10, 1, 0, { in_flight: 5 }), row(400, 1, 0, { in_flight: 9 }), row(600, 1, 0, { in_flight: 50 }),
    JSON.stringify({ conn: 1, t_us: 10_000, window: 1, lost: 0, estimate: 1, in_flight: 70 })];
  const t = readTrace(rows.join("\n"), 2.5);
  assert.equal(t.flightFirst500, 9);
  assert.equal(t.flightMax, 50);
});
