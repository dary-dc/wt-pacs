# ASK-DEPTH-BY-LINK-FIX-REVIEW: findings (2026-12-25, blind)

Read: PR 839, `claude/ask-depth-by-link` `8176300a3` (`client/transport/downloader.js` `askDepth()`, its three tests,
`docs/client/evidence/ask-depth-by-link.md` §Rerun, §Rerun 2), and the rig and rows on `claude/ask-depth-by-link-metrics`
`50e771a93` (`lab/want-message/rows/ask-depth-fix*.jsonl`). This session wrote none of it.

## The server's 16 commands on every fixture (attacked first)

* **Every finite depth stays in [4, 16]** (read from the code): `Math.min(16, Math.max(4, Math.ceil(0.95 * (1 + headMs / frameMs))))`;
  `frameMs` 0 with `headMs` > 0 gives `Infinity`, clamped to 16. The rows: 4 or 8 at every reading of rerun 2 (recomputed).
* **B1: the depth can be `NaN`, and then a want gets no asks** (*measured*, the tests' served link, node). `headMs` 0 and four
  gaps of 0 give 0/0: `Math.max(4, NaN)` and `Math.min(16, NaN)` are `NaN`, `at < NaN` is false, `inRun >= NaN` is false and
  `unsent.slice(0, Math.max(0, NaN - owed))` is empty. Both are 0 when the clock is coarser than the trip and the frames'
  spacing: a page clock rounded to 1 ms (`probe-tail.mjs`, appended to the test file's lines 1–40 and 2732–2799) on a
  served link of 0.3 ms round trip and 0 ms a frame, a run of 16 then a want of 32: in 2 of 4 runs the want stopped for
  8 s (33 and 36 of 48 landed; the second's telemetry read `askDepth` `NaN`), in 2 all 48 landed (depth 4, 16); on a
  0.1 ms clock, 48 (depth 16). With `|| 4` after the clamp, 4 of 4 landed. Which links and browsers give a 0 trip is not measured here (theory: a local link or a hop inside the
  app, the direction under study, on a clock rounded to 1 ms). Nothing in the rows reaches it (r150).
* **m1** The rule's "every reading" is two a visit, and the first is 4 by construction (no ask has been timed before the
  gesture): one informative reading per visit, not the peak. The peak at 16 is pinned only by the fake link's test.

## Did the reruns keep their pre-registered rule

* **Rerun 2: kept.** Pre-registered at `0c98c4d7e` (00:38:50 UTC), rig `760796a03` (00:39:01); the first counted row
  00:39:12, the last 01:11:43. No calibration, as written. 8 + 24 rows, arms alternating each round, none failed.
  Every median, depth and bytes-written-for-each-byte-taken recomputed from the rows equals the page's table (small DOWN
  679/509 = 0.750, depth 8 at every end reading; big DOWN 14 184/14 324, SCROLL 26 849.5/26 808.5, SCROLL-JUMP
  4 171.5/3 986.5, depth 4 at all; x taken 1.000, 1.131, 1.000, 1.170 on both arms).
* **Rerun 1: its statistic changed after its calibration, before counting**, and the page says so ("Amended after
  calibration"): the median calibrated at DOWN 0.80, the rule's edge, and was replaced. The rerun then ruled itself out
  by its own rule (depth 6, 7 on big), as reported. Kept, with the amendment disclosed.
* **m2** Rerun 2's statistic was chosen from rerun 1's debug visits on the same fixtures ("the mean of any 4 consecutive
  gaps ... 587–1 105 ms"), then confirmed on them: the verdict is in-sample. The scope line should say so; a fixture not
  used to choose it (r40, or other frame sizes) would be the out-of-sample check.

## Code

* Tests pass (downloader, consumer, controller 83/83), comment budget ok. Mutants redone, each fails: the clamp at 64,
  the depth fixed at 4, `Tf` the second shortest gap, no head timing. Nothing outside the brief changed.
* **m3** `headMs` and `runGaps` are never reset: after a network change the old link's minimum trip and gaps stay
  (theory: a longer new trip gives too shallow a depth, never one over 16). Already in the scope's "not measured".
* Gate: `--quick` stops at prerequisites (no WASM build in this container); CI did not run for this review. The branch
  holds `claude/release-v0`'s tip; line docs within size on it.

## Verdict

Not ready to merge: B1. Fix row ASK-DEPTH-BY-LINK-FIX-2 and its review appended. m1–m3 are minors for the gathering row.
