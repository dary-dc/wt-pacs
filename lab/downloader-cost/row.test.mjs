// node lab/downloader-cost/row.test.mjs — a visit's row, on made-up page results.
import assert from "node:assert/strict";
import { visitRow } from "./row.js";

const result = (stats) => ({ last_frame_ms: 900, received_ms: [40], delivered: 2, digests: ["a", "b"], stats });

/** Each resume the page saw is counted in the row. */
{
  const row = visitRow(result({ mediaReads: 6, resumedAt: [1, 2] }), ["a", "b"], { cpu_ms: 5, vcs: 1 }, {}, 2);
  assert.equal(row.resumes, 2);
  assert.equal(row.reads, 3);
}

/** A result without the resume stamps fails the row, rather than reporting a visit that resumed as clean. */
assert.throws(() => visitRow(result({ mediaReads: 6 }), ["a", "b"], null, {}, 2), TypeError);

console.log("row: ok");
