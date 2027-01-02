state: done
started: 2027-01-02 06:08 UTC
heartbeat: 2027-01-02 06:12 UTC
by: UfjfFCPk
outputs: claude/ordered-list-only-trial 93db9c20d5, PR 1114; ledger ba164d844d

## Resume

2027-01-02 06:11 UTC: page corrected on claude/ordered-list-only-trial 93db9c20d5 (pushed); next: ledger copy docs/queue/ORDERED-LIST-ONLY-TRIAL/page.md, its Result's W and host bullets, check.py in docs/queue/ORDERED-LIST-ONLY-TRIAL-FIX/
2027-01-02 06:10 UTC: claimed 06:10; figures recomputed by own script (landed counts, VOID by cell, r40 JUMPS, pilot n); next: edit docs/transport/evidence/lists-only-against-today.md on claude/ordered-list-only-trial in place, then ledger copy and ORDERED-LIST-ONLY-TRIAL.md Result
2027-01-02 06:08 UTC: claimed. Next: the brief.

## Result

**Done 2027-01-02, no new run.** The trial's page is corrected in place on `claude/ordered-list-only-trial` `93db9c20d5` (PR 1114, draft, not merged). It is copied again to `docs/queue/ORDERED-LIST-ONLY-TRIAL/page.md`, with the trial's Result corrected in place. Each new figure comes from the committed rows, recomputed by `docs/queue/ORDERED-LIST-ONLY-TRIAL-FIX/check.py` (output in `check.txt`).
* B1 (measured): at c55, L2 lands 3 frames in every FLICK and JUMPS-2nd visit. L6 lands 3, 4 or 5, and each extra frame costs about 170 ms. The extra frames belong to gestures the reader had passed (frame indices checked). One frame at 103 Mbit/s takes 0.167 s (derived). The start-up theory is retracted in prediction 2 and in the plain-prose paragraph. The congestion window is logged after all (`path.cwnd`, at each visit's end). At f140 JUMPS 2nd and 3rd, L6 lands 5 frames and L2 lands 3, against a 24–27 ms difference: still not explained.
* B2: SMALL at f140 (VOID L6 7, L2 3 of 10) and at f230 (L2 4 of 10) is now reported as where the host saturates and claimed nowhere. f140's VOID count per arm sits beside its table. §5 now says 0.04 to 0.34 s on five steps (it said 0.61).
* m1–m3: one list in §5 of every L6 − L2 loss, which now includes r40 JUMPS 1st (+4 ms, L6 135–151 ms slower in rounds 5–8). It says c55 JUMPS 2nd counts 9 pairs of the 27 its pilot asked for.
* Not changed: the rows, rig, rule, §1–§3 and every other figure. One thing seen, not acted on: at f140, L6 − L2 is also a 17 ms gain on RETURN's 2nd step, which §5's "five steps" leaves out, as before.
* Checks: the link check matches `main`'s baseline (3 unresolved, none here) and the comment budget is ok. The full gate was not run for a docs-only change; CI runs on PR 1114.
* For the owner: the 0.17 s that the 6 MiB window costs at c55 is not a start-up effect. A bigger window lets the server have one or two frames already sent for the part of a scroll or jump you moved past, and those arrive before the frame you stopped on. The choice of W is still yours.
