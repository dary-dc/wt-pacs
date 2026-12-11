import assert from "node:assert/strict";
import test from "node:test";
import { perJump } from "./summary.mjs";

/** A copy thrown away unread and then crossing again is savable; a second copy of a frame in hand is counted apart. */
test("perJumpSplitsSavableFromInHand", () => {
  const records = [
    { t: 1, i: 5, b: 100, to: "fill" }, { t: 1, i: 5, l: "used" },
    { t: 20, i: 7, b: 300, to: "fill" }, { t: 20, i: 7, l: "forgotten" },
    { t: 21, i: 8, b: 400, to: "none" },
    { t: 22, i: 7, b: 300, to: "waiter" }, { t: 22, i: 7, l: "used" },
    { t: 23, i: 5, b: 100, to: "waiter" }, { t: 23, i: 5, l: "in-hand" },
    { t: 2, i: 9, b: 50, to: "fill" }, { t: 2, i: 9, l: "kept-ahead" },
    { t: 24, i: 9, b: 50, to: "waiter" }, { t: 24, i: 9, l: "used" },
  ];
  const r = perJump(records, 10);
  assert.deepEqual([r.thrown, r.thrownBytes], [2, 700]);
  assert.deepEqual([r.savable, r.savableBytes], [1, 300]);
  assert.equal(r.againBytes, 450);
  assert.deepEqual([r.inHand, r.inHandBytes], [1, 100]);
});

/** Copies landing before the jump are not the jump's. */
test("perJumpCountsOnlyAfterTheJump", () => {
  const r = perJump([{ t: 1, i: 7, b: 300, to: "fill" }, { t: 1, i: 7, l: "forgotten" }, { t: 2, i: 8, b: 400, to: "none" }, { t: 30, i: 7, b: 300, to: "waiter" }], 10);
  assert.deepEqual([r.thrown, r.savable, r.savableBytes], [0, 1, 300]);
});
