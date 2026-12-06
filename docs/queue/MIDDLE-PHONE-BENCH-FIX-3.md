state: done
started: 2026-12-06 15:30 UTC
heartbeat: 2026-12-06 15:38 UTC
by: DGbGdywF
outputs: claude/middle-phone-bench eb0fb8df9 (code, tests), 3417f7d53 (README), a29254f37 (line doc); PR 489's body §Fix 3 (copy: MIDDLE-PHONE-BENCH-FIX-3/pr-489-fix-3.md); dry-5.txt and mutants.txt here; nothing merged
## Resume
Done 2026-12-06 15:38 UTC. Next: MIDDLE-PHONE-BENCH-FIX-3-REVIEW (by a session that is not DGbGdywF).
## Result
* B3 closed: `together(row)` gives no set a rate unless every set has a frame in the window, so an apart row leaves both together medians and `fewest`; the two medians come from the same rows.
* Test: the apart row alone reads `missing: ["view together", "HTJ2K together"]`; beside two windowed rows the HTJ2K median is 15 ms (10 with the apart row) and `fewest` {htj2k 25, view 10}. Plan test green (7); 4 plan mutants killed.
* Dry claim: a lack accepted when some set of each row has no frame in the window; its mutant (some -> every) failed the claim in all 4 of 22 runs that met an empty window, passed the 18 that did not.
* m7 done (`fewest` per set); m8 done (README's Tested line).
* `round_headless.sh --static` 5 runs: 5 green, 1 through the empty-window path. Comment budget ok; the full gate not run (lab files only).
* Fixtures and limits: the synthetic 10-bit pair (64 x 48, 20 frames, Q 8 G 8), reps=1, one 4-core cloud container, headless Chromium; no dbts_b1 rerun, phone, WebKit, Firefox or docker rebuild.
* For the owner: when one decoder finished before the other drew anything, the test page already refused a "together" speed for the slow one but kept the fast one's, measured while it ran alone, which flattered the result. Now a try counts for both decoders or neither, and the page shows each decoder's thinnest stretch. Five self-checks passed, one through that case. Nothing in the product changes.
