state: done
started: 2026-12-27 00:16 UTC
heartbeat: 2026-12-27 00:23 UTC
by: uWsC6voy
outputs: claude/work-ledger 666994f1f9 (findings, fix rows); reviewed claude/list-under-cubic ad46ded20, PR 1041

## Plan

Blind review (§Reviews, measure-2026-12-22) of `claude/list-under-cubic` at `ad46ded20`, PR 1041, against LIST-UNDER-CUBIC's brief.
1. Order: `cc1a4388d` (protocol) precedes `16a55da39` (first rows); the commit times and the page's diff after it (SMALL's measure corrected in place: was that a change of test after seeing rows?).
2. Rows: recompute T/B/L jump medians and ratios and the "under T" counts from `under-cubic-small.jsonl` with my own script; check under_cubic.py's tests against the page's §stopping tests.
3. Scope: claims inside the fixtures (one container, headless Chromium, 20 Mbit/s, no loss); the verdict's wording matches the brief's three verdicts (is "by link only" earned when test 1 never ran?).
4. Arms at their best: is L or B below its best (warm-up, build, lever really read)?
5. Code: `--bound-asks` lever and its test; redo its mutant; nothing outside the brief (server/ touched under lab-levers only?); simpler form.
6. Gate as far as the container runs; say what did not run. Result: "ready to merge: branch, commit" or fix rows appended with reviews.

## Resume

2026-12-27 00:19 UTC: 00:40 UTC: rows recomputed (B/T 0.847, L/T 1.010, 12/12 and 6/12 reproduce); protocol cc1a4388d 23:38:29 before first row 23:38:42; --bound-asks test passes, mutant fails; found T/B arrive 1.075/1.068 x bytes needed (L 1.000), product keeps no written tally so test 4's 'written twice' is unmeasured. Next: rest of gate tests, findings, fix row.
2026-12-27 00:16 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge; fix rows appended. Blind review of `claude/list-under-cubic` at `ad46ded20`, PR 1041 (draft into `claude/list-in-the-product`). Findings: `docs/queue/LIST-UNDER-CUBIC-REVIEW/findings.md`.
Holds: protocol `cc1a4388d` (23:38:29) before the first row (23:38:42). Recomputed from the 36 rows: B/T 0.847, L/T 1.010, B under T 12 of 12, L 6 of 12, none VOID, no re-dial. SMALL's measure was corrected after T's and B's round-0 rows and before any L row. Under the old measure all three tied at 4 ms and L would have passed, so the correction did not tilt the result L's way. `--bound-asks` gates the bound only: its test passes and its mutant fails (40 of 40 begun). Lib tests pass, 216 default and 242 lab-levers, and the comment budget is ok. The verdict "by link only" (provisional) and the stop after set 1 are as pre-registered.
B1: the branch does not build on its target's tip `13df05f20`. With lab-levers the merged tree fails with E0560: `Planner.listed` is now derived. `docs/lines/transport.md` also conflicts. The owed rerun needs arm B.
M1: the product keeps no server-side "written" tally, so step 3's "a frame written twice" goes unmeasured. The rows' client arrivals show bytes arrived per byte needed: T 1.075, B 1.068, L 1.000. The page does not quote them.
Minors N1 (JUMPS's measure changed unmarked) and N2.
Appended LIST-UNDER-CUBIC-FIX and LIST-UNDER-CUBIC-FIX-REVIEW. Not run: browser gate steps, CI.
Fixtures: one 4-core container, headless Chromium, relay 20 Mbit/s with a 170-packet queue and no loss, r150, 600 × 50 kB.
For the owner: the trial's numbers and its stop are honest, and the list stays off. Two things must be fixed before its rerun. The branch no longer builds on the build's fixed code. Also, today's product receives about 7 % of a small-image study twice on this test, and the list none, and the page did not say so or count it.
