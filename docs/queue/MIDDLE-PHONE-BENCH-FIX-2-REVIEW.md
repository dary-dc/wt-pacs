state: done
started: 2026-12-06 14:41 UTC
heartbeat: 2026-12-06 14:47 UTC
by: 1YkT9rP8
outputs: PR 489's body, §Fix 2 (FIX-2's text, posted here) and §Fix 2 review (copy: MIDDLE-PHONE-BENCH-FIX-2-REVIEW/pr-489-fix-2-review.md); dry-20.txt here; claude/middle-phone-bench c39edbbbf (line doc); rows MIDDLE-PHONE-BENCH-FIX-3 and -FIX-3-REVIEW appended; nothing merged
## Result
* B2 closed (measured): 20 runs of `round_headless.sh --static` at 03867fef0, 20 green, 0 FAIL, 4 through the empty-window path (split 2 `missing: ["view together"]`); fewest frames in a window 1.
* The `null` test's mutant (filter dropped) killed; five more plan mutants re-run, all killed; plan test green (7).
* m4 to m6 done as FIX-2 says.
* **B3 (blocker)**: a split row with no common window drops only the set with no frame in the window; the other set's frames (HTJ2K, decoded while the view drew nothing) still enter the HTJ2K together median, so the two together medians come from different rows, and `fewest` reads 0 beside a verdict on 10-frame windows (probe on the test's own rows at dcb582667). Contradicts the README's and FIX-2's "counts in no rate". The dry run (reps=1) cannot see it; a phone run (reps=3) can. Fix appended: MIDDLE-PHONE-BENCH-FIX-3, then its review.
* Minor: m7 which set `fewest` counts; m8 the dry run checks the verdict path only by chance on this host.
* Fixtures and limits: the synthetic 10-bit pair (64 x 48, 20 frames, Q 8 G 8), one 4-core cloud container, headless Chromium, reps=1; dbts_b1, a phone, WebKit, Firefox, the full gate not run (comment budget ok).
* For the owner: the phone test page now says "no answer" when one decoder finishes before the other starts, and that works. But when only one of three repetitions has that problem, the fast decoder's speed from that repetition (measured while it effectively ran alone) is still mixed into the "together" speed, which flatters it. A one-rule fix and its tests, before the phone run; no new measurement needed.
## Resume
Done 2026-12-06. Next: MIDDLE-PHONE-BENCH-FIX-3 (by a session that is not 1YkT9rP8 for its review).
