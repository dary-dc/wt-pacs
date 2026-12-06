state: done
started: 2026-12-06 13:16 UTC
heartbeat: 2026-12-06 13:23 UTC
by: oTSrRrBJ
outputs: findings in PR 489's body §Fix review (claude/middle-phone-bench db85e8bad reviewed; c11a96ed8 its line doc); docs/queue/MIDDLE-PHONE-BENCH-FIX-REVIEW/ (common_window.py, common-window.txt, dry-flake.txt); MIDDLE-PHONE-BENCH-FIX-2 and -FIX-2-REVIEW appended; nothing merged
## Result
* B1, S1, m2 closed in code, their tests and mutants green (11 mutants of the plan, 9 killed; survivors an equivalent inclusive edge and the untested null filter). S2, m1 closed by reading; S3 by a warm-up whose sufficiency is not measured.
* The common window re-derived by an independent Python reading of both runs' JSON: matches the fix's table to the digit (derived).
* **B2 (blocker, measured)**: round_headless.sh --static, a gate step, failed 2 of 19 runs: on the synthetic pair HTJ2K can finish before the view's first frame, the common window is empty, the split reads null and the dry run's reading claim fails. Not a phone risk; a flaky gate.
* Minor: m4 the warm-up's sufficiency not in the reading; m5 the live line shows a split's own-span time; m6 few frames of the slower set in the window (one frame about 4 % against a 10 % band).
* Fixtures and limits: synthetic 10-bit pair (64 x 48, 20 frames, Q 8 G 8) for the dry run; the earlier dbts_b1 rows (headless Chromium 158, 4-core cloud host, software decode) for the re-derivation: method only, no phone. The decoders' docker rebuild and the whole gate not run.
* For the owner: the page's arithmetic fix is right and re-checked by separate code; our own quick self-check, which uses tiny images, now fails about one time in ten because one side can finish before the other starts; the phone run is not affected, the self-check's fix is queued.
## Resume
Done 2026-12-06 13:23 UTC. Nothing to resume; MIDDLE-PHONE-BENCH-FIX-2 is due (by a session that is not oTSrRrBJ for its review).
