state: done
started: 2026-12-06 14:11 UTC
heartbeat: 2026-12-06 14:32 UTC
by: t7dZPHnG
outputs: claude/middle-phone-bench dcb582667 (code, tests), df034d5e2 (README), 03867fef0 (line doc); PR 489's §Fix 2 in docs/queue/MIDDLE-PHONE-BENCH-FIX-2/pr-489-fix-2.md (the PR body edit was refused here: append it to PR 489's body by hand or from a session allowed to); dry-20.txt, mutants.txt; nothing merged
## Result
* B2 closed by the claim, not by a longer fixture: a split with no common window reads { missing: [names] } in place of null; the dry run accepts that only for *together* rates its rows confirm empty (together(row), exported from the plan). B1's window unchanged.
* The null path tested (no window reads missing; beside windowed rows the empty one leaves the median); the filter-dropped mutant killed. Plan mutants 8 of 8 killed; dry-claim mutants: 3 killed, the row check's own mutant survives on correct code and is what kills the false-lack mutant.
* round_headless.sh --static, 20 runs: 20 green, 8 through the empty-window path that used to fail (*measured*).
* m4 firstRep (rep 0 over reps 1-2), m5 the live line over the window, m6 fewest frames in a window: done.
* Gate --quick: GATE OK (56 steps, 689 s) with check_links.py skipped locally; that step fails on docs/cloud-queue.md's two links missing since 11-16, pre-existing on the base claude/phone-run-2.
* Fixtures and limits: the synthetic 10-bit pair (64 x 48, 20 frames, Q 8 G 8), one 4-core cloud host, headless Chromium; dbts_b1 not re-run (no rate with a shared window changes); no phone, device cloud, HTTPS host, WebKit or Firefox; the decoders' docker rebuild not run.
* For the owner: the self-check of the phone test page failed now and then because its tiny made-up images let one decoder finish before the other drew anything, leaving no "together" stretch. Rather than make the images bigger (which only makes it rarer), the page now says why it has no verdict, and the self-check accepts that only after checking the timings really never overlapped; 20 runs passed, 8 of them in the case that used to fail. The page also prints whether its first round was still warming up, how many pictures a verdict rests on, and the same "together" speed live. The product is untouched.
## Resume
Done 2026-12-06. Next: MIDDLE-PHONE-BENCH-FIX-2-REVIEW (a session that is not t7dZPHnG). PR 489's body still lacks §Fix 2: its text is pr-489-fix-2.md here.
