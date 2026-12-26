state: done
started: 2026-12-26 06:08 UTC
heartbeat: 2026-12-26 06:11 UTC
by: wgo4A52V
outputs: claude/controller-tests, 624044379, PR 964 (reviewed, ready to merge)

## Plan

Review `claude/controller-tests` 624044379 (PR 964) against CONTROLLER-TESTS-FIX's plan, blind.
(1) B1: read `summary.py`'s denominator against the findings (window `total` + frame 0 in J at the row's mean frame size, both arms);
rerun `summary.py` and `summary_test.py`; redo the three mutants and one of my own; recompute the C/B sent ratios from the rows
independently (the review's `recompute.py` extended). (2) B2: K0's prediction commit precedes K0's first row `t`; K0's rows are
6 rounds × 2 arms, seeded order; fill rate recomputed; K2 bounds wording read against it. (3) Nothing else changed: diff
c28cac7a0..624044379 by path. (4) Gate: `scripts/gate.sh --brief --quick` on the branch, CI on PR 964 read. Ends "ready to merge"
or fix rows.

## Resume

2026-12-26 06:10 UTC: B1 code read, tests OK, summaries byte-identical, ratios recomputed independently, 6 mutants (2 survive: P-cell +1, Mbit/s unit). B2: prediction 6bff628cb 05:33:30 before K0 rows 05:41:56; K0 40-41 Mbit/s recomputed. Next: CI on PR 964, gate --brief --quick, merge-preview check, findings.
2026-12-26 06:08 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: ready to merge: claude/controller-tests, 624044379 (draft PR 964 into `claude/release-v0`). No blocker. Findings: `docs/queue/CONTROLLER-TESTS-FIX-REVIEW/findings.md`.
B1 closed: the summary divides sent bytes by the frames the view needed (the window, plus frame 0 in a jump), the same for both arms. Rerun, it matches both committed summaries byte for byte. An independent recompute from the rows gives the same figures: B sent 1.07–1.73× C's bytes behind 100 ms queues, C 1.17–1.19× B's behind 725 ms, and 1.81× on DEEP18. The fix's three mutants were redone and each was caught.
B2 closed: K0's prediction was pushed at 05:33:32, before its first row at 05:41:56. The fill recomputes to 39.9–43.5 Mbit/s, inside the predicted 30–46. The 0.1 % tie and the ×7.6 are restated as bounds at that ceiling.
Nothing outside the brief changed. CI is green on 624044379. A scratch merge onto release-v0 has no conflict, the same 3 links as before, and the line docs are within size.
Minors m6–m9 go to the gathering row: two mutants survive in the new code, the K0 rows were pushed with the verdict, the progress label was renamed, and the ceiling was read across two containers.
For the owner: the corrected page now compares both controllers against the same need. It also says plainly that this test machine tops out near 41 Mbit/s, so the fast-link comparisons are limits, not results. It can merge.
