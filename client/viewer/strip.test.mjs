// node client/viewer/strip.test.mjs — the strip's cells and counts say what the controller's states say.
import assert from "node:assert/strict";
import { cellsOf, countsOf, STATES } from "./strip.js";

/** A cell a frame while they fit. */
assert.deepEqual(cellsOf([3, 2, 1, 0], 10), [3, 2, 1, 0]);

/** Past the cells that fit, frames are split evenly, each cell the state most of its frames are in, a tie the less ready. */
assert.deepEqual(cellsOf([3, 3, 2, 1, 1, 1, 0, 3], 4), [3, 1, 1, 0]);
assert.deepEqual(cellsOf(Uint8Array.from({ length: 515 }, (_, i) => (i < 100 ? 3 : 0)), 100).filter((s) => s === 3).length, 19);

/** The four counts, ready first, each frame counted once. */
assert.deepEqual(countsOf([3, 2, 2, 1, 0, 0, 0]).map(({ word, frames }) => `${frames} ${word}`),
  ["1 ready to show", "2 on this device", "1 on the way", "3 not asked for"]);

/** Each state has its own word, colour and height, readier taller, so the strip reads without colour too. */
for (const k of ["word", "colour", "height"]) assert.equal(new Set(STATES.map((s) => s[k])).size, 4);
assert.deepEqual(STATES.map((s) => s.height), [...STATES.map((s) => s.height)].sort((a, b) => a - b));

console.log("strip: ok");
