state: done
started: 2027-01-02 06:14 UTC
heartbeat: 2027-01-02 06:18 UTC
by: xfgUyewU
outputs: claude/work-ledger 38ae244a9e, docs/queue/ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW/findings.md; no PR

## Plan

Decided by the brief: a blind review of the fix at `93db9c20d5` (PR 1114) against the review's findings B1, B2, m1–m3; no run.
1. `git diff 25abf4bb7f 93db9c20d5`: only the lines the findings name change (nothing else in the page or branch).
2. Every new figure in that diff recomputed by this review's own script from `lists-only-against-today.jsonl` (landed counts
   and wait ranges per visit, VOID per cell and arm, r40 JUMPS 1st pairs, the 0.04–0.34 s range, the derived frame times,
   `path.cwnd` present), not the fix's `check.py` nor the findings' scripts.
3. Each finding closed in the page's words, or not; the ledger copy equals the branch page.
4. Ends "holds" or fix rows (with their reviews, added to the needs of rows that wait on this one). Not merged.

## Resume

2027-01-02 06:17 UTC: 06:40 UTC: recomputed by own script (review.py): B1, B2's named cells, m1–m3 hold; found f230 FLICK (L2 3/10) and f140 NORMAL (L6 5, L2 3/10) VOID past one in four though page says 'but in two cells'; next: findings.md, fix rows appended, done
2027-01-02 06:14 UTC: claimed. Next: the brief.

## Result

**Done 2027-01-02, fix rows; no run.** Blind review of ORDERED-LIST-ONLY-TRIAL-FIX (`claude/ordered-list-only-trial` `93db9c20d5`, PR 1114), every figure recomputed from the committed rows by this review's own `docs/queue/ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW/review.py` (`review.txt`); findings in `findings.md` there.
* Holds (measured): B1's landed counts and waits at c55 FLICK and JUMPS 2nd, the extra frames being of gestures passed (frame indices), f140 JUMPS 5 vs 3 frames, `path.cwnd` in all 1 800 rows, the derived 0.167 s and 0.150 s; B2's f140 and f230 SMALL counts; m1 (r40 JUMPS 1st +4 ms [+5, +110]), m2 (9 of 27 pairs), m3 (§5's loss list complete). Only the named lines changed; the ledger copy equals the page.
* Blocker B1: by the cell-and-arm reading the fix adopted, two more cells are past one in four, f230 FLICK (L2 3 of 10) and f140 NORMAL (L6 5, L2 3 of 10), yet the page says "claimed but in two cells" and claims both (§4 table, predictions 4 and 5). No W figure moves (L6 − L2 is "same" in both).
* Minors: c725's "both arms land 3 frames" holds for FLICK only (JUMPS 2nd L6 lands 4 in 2 visits); f140 RETURN 2nd's −17 ms gain left out of "five steps".
* Appended ORDERED-LIST-ONLY-TRIAL-FIX-2 and its review, added to LIST-ONLY-W-DEFAULT's needs. Not merged. The transport line doc on the trial's branch is not edited here (not this row's branch); FIX-2 updates it.
* Limits as the trial's: simulated links, one relay, synthetic fixtures, one container, `bbr-bound`, no phone.
* For the owner: the window finding is right and now shown frame by frame; the page undercounts where the test machine was overloaded by two places. Neither changes the W choice; a small correction is queued first.
