# ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW: findings

Blind review (`queue-measure-2026-12-22.md` §Reviews) of ORDERED-LIST-ONLY-TRIAL-FIX: `git diff 25abf4bb7f 93db9c20d5`
on `claude/ordered-list-only-trial` (PR 1114), against `docs/queue/ORDERED-LIST-ONLY-TRIAL-REVIEW/findings.md`, by a
session that wrote none of the trial, its review or its fix, 2027-01-02. No run. Every figure below is recomputed from
`lab/want-message/rows/lists-only-against-today.jsonl` (1 800 rows) by this review's own [`review.py`](review.py)
(output [`review.txt`](review.txt)), not the fix's `check.py` nor the findings' scripts. A frame "landed in a wait" is one
whose `lastByte` falls between the step's `stepAt` and `stepAt + steps` (+1 ms); pairs are by round, both visits not VOID;
the interval is the 95 % t interval of the pairs' mean, as the page's rule.

## What holds (checked)

* **Scope of the diff.** Only `lists-only-against-today.md` (§4 *Where the host saturates*, the f140 note, SMALL,
  predictions 2, 3 and 7, §5, Scope, the plain-prose paragraph) and the line doc's one line change. Rows, rig, rule,
  §1–§3 untouched. The ledger copy equals the branch page but for its provenance line.
* **B1 closed (measured).** c55 FLICK: L2 lands 3 frames in 10 of 10 (441–459 ms); L6 3 in 4 (451–462), 4 in 5
  (617–627), 5 in 1 (787). c55 JUMPS 2nd: L2 3 in 9 of 9; L6 3 in 5 (417–419), 4 in 4 (589–590), 5 in 1 (763). The
  extra frames are of gestures passed (FLICK: 17–23 before the stop 24; JUMPS: 32 and 28, around the first jump to 30,
  before 25). f140 JUMPS 2nd and 3rd: L6 5 in every visit (9), L2 3 (10). `path.cwnd` is present in all 1 800 rows.
  Derived: 2.15 MB × 8 ÷ 103 Mbit/s = 0.167 s; 2 × 2.15 MB × 8 ÷ 230 Mbit/s = 0.150 s. The start-up theory is retracted
  in prediction 2 and in the plain-prose paragraph, in place and dated.
* **B2's named cells closed.** f140 SMALL VOID T 0, L6 7, L2 3 of 10; paired L6 − L2 on 2 rounds; f230 SMALL L2 on 6.
  f140 VOID by arm T 8, L6 17, L2 9 of 100. §5's gains at f140: FLICK −44, JUMPS 1st −70, BURST 4th–6th −342, −237,
  −194 ms: "0.04 to 0.34 s on five steps" holds.
* **m1.** r40 JUMPS 1st L6 − L2: median +4 ms, interval [+5, +110], loss; rounds 5–8 +135, +147, +151, +137 ms; one
  frame landed in every visit of both arms. **m2.** The pilot's n for c55 JUMPS 2nd L6 − L2 is 27; 9 pairs counted.
  **m3.** §5's list of L6 − L2 losses is complete: every loss `review.py` finds (c55 FLICK +174, JUMPS 2nd +172,
  RETURN 1st +8, SMALL's jump +40; f140 JUMPS 2nd +24, 3rd +27; r40 JUMPS 1st +4) is in it and nothing else; r150 and
  f230 have none; r40 SMALL's every frame viewable is −66 ms [−109, −28].

## Blocker

**B1. "Every link is claimed but in two cells" is false by the reading the fix adopted.** The fix applies one in four
by cell and arm (the findings' B2). By that reading two more cells are past it (**measured**): **f230 FLICK** (L2 VOID 3
of 10; T 1, L6 0) and **f140 NORMAL** (L6 5, L2 3, T 2 of 10). f230 FLICK is claimed in §4's table (L2 − T −154 ms,
L6 − L2 same) and in prediction 4 ("f230 FLICK −0.16 s"); f140 NORMAL in prediction 5 ("held for NORMAL") and in §5's
"the same" at f140. Fix: name all four cells where the host saturates; restate f230 FLICK on its unsaturated arms
(L6 − T −156 ms stands; L2's figures and L6 − L2 not claimed) and f140 NORMAL as not claimed. No W figure moves:
L6 − L2 is "same" in both cells, so LIST-ONLY-W-DEFAULT's reading is unchanged.

## Minors (for the gathering row, or the fix row above if it is touching the lines)

* **m1.** Prediction 2's "At c725 both arms land 3 frames (2 in one visit each)" holds for FLICK only: on JUMPS 2nd
  L6 lands 4 frames in 2 visits (589–590 ms) and on the 3rd in 1, L2 never. The same mechanism, under the spread there
  (L6 − L2 +1 [−74, +108] and +1 [−64, +132]).
* **m2.** As the fix noted and left: f140 RETURN 2nd L6 − L2 is a gain (−17 ms [−27, −10]) that §5's "five steps"
  omits. The rule names losses, so not a blocker.

## Verdict

**Fix rows**: ORDERED-LIST-ONLY-TRIAL-FIX-2 (B1, m1, m2 in the page in place and its ledger copy; no run) and its
review, added to LIST-ONLY-W-DEFAULT's needs (this file's rule). Not merged.

Fixtures and limits as the trial's: simulated links through one user-space relay, synthetic fixtures (dbts_b1's sizes,
trivial decode), one 4-core container, Chromium headless, `bbr-bound`, ten rounds; no phone.

**For the owner, in plain words.** The fix is right about the window: at 6 MiB on the near cellular link, one or two
frames the server already sent for the part of the scroll or jump you moved past arrive before the one you stopped on,
each costing about a sixth of a second, and the rows show it frame by frame. One thing is still off: the page now says
the test machine was overloaded in only two places, but by the same count it was overloaded in two more (a fast scroll
on the 230 Mbit/s line, the normal reading pace on the far 140 ms line). Neither changes the window choice; the page
should just stop claiming those two figures. That small correction is queued, then the window decision can proceed.
