// FIT-SWITCH-FIX-REVIEW B1: copy into client/view/ of claude/fit-switch 18b9189f2 and run `node --test client/view/race.test.mjs`; all three fail there (measured 2026-12-02).
import { test } from "node:test";
import assert from "node:assert/strict";
import { Controller } from "./controller.js";
const frame = (i) => ({ frameIndex: i, info: { pixels: new ArrayBuffer(12), width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 9, exact: true } });
const levelPicture = (i) => ({ frameIndex: i, info: { ...frame(i).info, width: 2, height: 1, exact: "unchecked", route: "htj2k-level" } });
const rig = (frames, budget) => {
  const c = new Controller({ meta: { frameCount: frames, width: 3, height: 2, window: { center: [3], width: [6] }, resolutionPreview: { level: 1 } }, fillMode: true, size: { width: 2, height: 3, dpr: 1 }, emit: () => {}, paint: () => ({}), budget });
  c.client = { requestFrame: () => new Promise(() => {}), cancel: () => Promise.resolve(), fill: () => {} };
  return c;
};
test("a late level picture into a full store evicts no whole", () => {
  const c = rig(10, 2);
  c.issuedAt = 0;
  c.take(frame(10)); c.take(frame(11));
  c.take(levelPicture(0));
  console.log("keys", [...c.store.keys()]);
  assert.deepEqual([...c.store.keys()].sort(), [10, 11]);
});
test("the window's fill completes when a late level picture lands last (budget = window)", () => {
  const c = rig(10, 2);
  c.issuedAt = 0;
  console.log("want", c.want());
  c.take(levelPicture(1)); c.take(frame(10)); c.take(frame(11)); c.take(levelPicture(0));
  console.log("keys", [...c.store.keys()], "fillMs", c.fillMs);
  assert.deepEqual([...c.store.keys()].sort(), [10, 11]);
});
test("the first whole past a full budget evicts no level picture it did not replace", () => {
  const c = rig(10, 2);
  c.take(levelPicture(0)); c.take(levelPicture(1)); c.take(frame(10));
  console.log("keys", [...c.store.keys()]);
  assert.deepEqual([...c.store.keys()].sort(), [1, 10]);
});
