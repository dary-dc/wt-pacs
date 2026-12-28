state: started
started: 2026-12-28 04:58 UTC
heartbeat: 2026-12-28 05:05 UTC
by: 8PgvqnuD
outputs: (none yet)

## Plan

Decided: blind review of claude/fill-frames-sent-twice at f5b937970b (PR 1090) against the brief and its plan; nothing merged.
1. M1's six frames: reread their ask-arrival and serve times from run 52209410254's rows; recompute the 0.15-2.57 s.
2. The cause (writes wait on quinn's send window; asks decided between writes) read against the server's source at 7116106679.
3. The fix db93d4a3d7 read: simplest form, what it removes (forget_acked), nothing outside the brief changed.
4. Each new test run on the fix and on 7116106679; the stated mutants (M1-M3, D) redone.
5. Run 52221653610's counts recomputed from its rows (twice-sent frames 5 vs 11; asked-before-whole 0 vs 4; 12/12 whole; byte medians).
6. Pages: corrections dated with the old lines kept; m4 note; WIRE.md/design lines.
Ends "ready to merge: claude/fill-frames-sent-twice, <commit>" or blockers with fix rows; findings in docs/queue/FILL-FRAMES-ASKED-THEN-ACKED-REVIEW/findings.md.

## Resume

2026-12-28 05:05 UTC: parent 7116106679: arrival test fails (carried 2 times), D fails the stop test 3/3; arrival test flaky at the tip under load (6 of 48, the ask taken before frame 1's write: Ok((0, true))); next: tip mutants MA-MC, six frames' times, source read, findings
2026-12-28 05:01 UTC: counts of 52221653610 recomputed from counts.txt (equal); tip built in /tmp/tgt; the arrival test failed once of 11 runs at the tip with its 3 siblings; next: full-suite repeats for the failure message, parent and mutant runs, six frames' times, source read
2026-12-28 04:58 UTC: claimed. Next: the brief.

## Result
