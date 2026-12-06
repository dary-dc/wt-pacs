state: done
started: 2026-12-06 16:07 UTC
heartbeat: 2026-12-06 16:14 UTC
by: niHzKK7Z
outputs: PR 489's body §Fix 3 review (copy: MIDDLE-PHONE-BENCH-FIX-3-REVIEW/pr-489-fix-3-review.md); dry-5.txt, dry-mutant-12.txt, plan-mutants.txt here; claude/middle-phone-bench c73669770 (line doc); nothing merged
## Resume
Done 2026-12-06 16:14 UTC. No blocker, no fix row appended. Next for the bench: the phone run (local, the owner's).
## Result
* **No blocker; B3 closed** (derived by hand on the test's rows, then tested): an apart row gives neither set a rate; the HTJ2K together median is 15 ms over the same two rows as the view's (0.44 ms would have pulled it to 10); `fewest` {htj2k 25, view 10}; the `missing` path returns before `fewest`, so no Infinity.
* Plan mutants, nine of this review's own: 7 killed; 2 survive, neither FIX-3's gap (every to some in `fewest`'s filter is equivalent; a frame ending exactly at the later start is untested, unchanged since before FIX-3). Plan test green (7).
* The dry claim's mutant (some to every): failed in the 4 of 12 runs that met an empty window, passed the 8 that did not.
* `round_headless.sh --static`, 5 runs at a29254f37: 5 green, 0 FAIL, 1 through the empty-window path.
* m7, m8 done. Minor m9 (cosmetic, not owed before the phone): the live line prints "- ms over 20 frames together" for an apart row.
* Fixtures and limits: the synthetic 10-bit pair (64 x 48, 20 frames, Q 8 G 8), one cloud container, headless Chromium, reps=1; dbts_b1, a phone, WebKit, Firefox, the full gate not run (four lab files).
* For the owner: a try where one decoder finished before the other started now counts for neither decoder, so the "together" speed is no longer flattered by a speed measured alone. The test's numbers check out by hand, every break of the rule that changes a result is caught, and five self-checks passed, one through that case. Nothing blocks the phone run.
