# CONTROLLER-TESTS-FIX-REVIEW: findings

*2026-12-26, a worker session that wrote none of the work. Blind, §Reviews of `docs/queue-measure-2026-12-22.md`, against
CONTROLLER-TESTS-FIX's plan. Reviewed: `claude/controller-tests` `624044379` (draft PR 964 into `claude/release-v0`), the
diff `c28cac7a0..624044379` (9 files). Labels: **(M)** read or rerun here; **(D)** arithmetic on the branch's rows. No
visit was rerun here.*

## What holds

* **B1 closed as the findings ask (M).** `summary.py`'s `ratio` divides the sent bytes by `(total + 1 in J) × arrivals.bytes
  ÷ arrivals.frames`, one need for both arms of a cell; `extra_frames` prints the frames received beyond it. `summary.py` rerun
  on both row files matches `summary-2026-12-26.txt` and `summary-k0-2026-12-26.txt` byte for byte; `summary_test.py` OK.
  An independent script on the rows gives the same medians (C · B): R1 1.268 · 2.196, R2 1.642 · 1.763, R1D 1.741 · 1.460,
  R2D 2.000 · 1.706, DEEP18 2.986 · 1.660; median sent C ÷ B 0.58, 0.93, 1.19, 1.17, 1.81 (D). So the page's "B sent
  1.07–1.73× C's bytes behind 100 ms, C 1.17–1.19× B's behind 725 ms, DEEP18 1.81×", the table, the K1 bytes lines, the
  plain prose and the T1 line of `docs/transport/design.md` all recompute. Mean frame size per row 455–461 kB (D).
* **Mutants (M).** The three of the denominator redone, each caught: the jump's frame 0 dropped; the received bytes as
  denominator; the frame size taken over `total`. Also caught: the frames beyond the need counted against `total` only.
* **B2 closed (M).** K0 is `--delay-ms 13 --rate-kbit 103000 --queue-ms 725`, cell F, 12 rows, 6 rounds, arms in the
  alternating order of `run.mjs`. Its prediction (30–46 Mbit/s, refuted above 46) is in `6bff628cb`, pushed 05:33:32 (the
  branch's activity log), before K0's first row at 05:41:56. Fill rates recomputed: 39.9–43.5 Mbit/s, medians 41.2 · 40.8 (D):
  the prediction holds. K2's 0.1 % "tie" is restated as both arms at the ceiling, and ×7.6 as a lower bound, in the
  verdicts and the plain prose; §Where the host saturates names ~41 Mbit/s. The page names K0's container as not the run's own.
* **Nothing else changed (M).** Only `lab/controller-tests/`, the page, the T1 line and the line doc. CI on `624044379`:
  gate (product), gate (lab), gate-passed, deploy, parts all success. Scratch merge onto `claude/release-v0`
  (`5650dd74f`, no conflict): links 3 unresolved, all predating; comment budget ok; every line doc within 12 288 bytes.

## Blockers

None.

## Minor (for the gathering row)

* **m6.** Two mutants survive in the new code: `r["cell"] == "J"` → `!= "F"` (P cells would gain a needed frame; no test
  row is P), and the fill's Mbit/s without `÷ 1000` (the column K0's verdict reads; untested). One P row and one rate
  assertion in the existing test would catch both.
* **m7.** K0's rows were pushed with the verdict (05:43:29), not as they landed; the run took a minute, nothing was lost.
* **m8.** `run.mjs`'s progress line relabelled `sent/needed` → `sent/received`: accurate after B1, outside the plan's list.
* **m9.** The ceiling is read across two containers (K0 on a fresh one): K01's and K1's `B` at 37.0 · 37.1 Mbit/s sit 10 %
  under K0's 41. The page says so; the bound's direction holds whatever the gap.

## Verdict

ready to merge: claude/controller-tests, 624044379
