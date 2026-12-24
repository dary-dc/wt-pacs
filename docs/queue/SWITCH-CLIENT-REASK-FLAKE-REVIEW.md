state: done
started: 2026-12-24 08:50 UTC
heartbeat: 2026-12-24 09:17 UTC
by: dHWYJkGj
outputs: claude/native-shared-switch-parts, 49d5e43e4, PR 788 (reviewed, not merged); findings at work-ledger 7d78adbaf

## Plan
Decided by: does PR 788's tip 49d5e43e4 (fix 223527ed5) show the cause, count it right, and change nothing else.
1. Diff 14cbe3380..49d5e43e4: only the test fixture `held_relay` and two docs; read the other relay for the simpler form.
2. Cause: rebuild base and fix with the server's listen delayed 50 ms (the row's reproduction); before fails, after passes.
3. Mutants redone on the fix: make-before-break off, the dial awaited, the relay holding nothing; plus the fix reverted.
4. Counts: the row's runs.py rerun, before/after interleaved under a new seed, alone and paired; recompute the page's
   table from the row's raw tsv.
5. CI gate run 51546000197 read on 49d5e43e4. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-24 09:07 UTC: 2026-12-24 09:07 UTC: rerun 9 of 18 rounds in (reask-rerun.tsv pushed, seed 20261226; before.bin=14cbe3380, after.bin=49d5e43e4). Line docs within 12 288 on a scratch merge onto claude/native-nearby-depth; CI gate 51546000197 green on 49d5e43e4. Next: the rest of the rounds, the verdict, ledger done.
2026-12-24 08:56 UTC: 2026-12-24 08:56 UTC: cause and mutants redone, all as claimed (docs/queue/SWITCH-CLIENT-REASK-FLAKE-REVIEW/cause.txt, mutants.txt). Next: 18 interleaved rounds, seed 20261226, scratchpad runs.py on before.bin (14cbe3380) and after.bin (49d5e43e4) -> reask-rerun.tsv; then the verdict.
2026-12-24 08:50 UTC: claimed. Next: the brief.

## Result

Done, no blocker. ready to merge: claude/native-shared-switch-parts, 49d5e43e4 (PR 788; fix 223527ed5). Findings: `docs/queue/SWITCH-CLIENT-REASK-FLAKE-REVIEW/findings.md`.
Changed: only the test fixture `held_relay` and two docs. The later commit 778ede970 belongs to SWITCH-CLIENT-SLOW-LINK-DROPS and is not reviewed here.
Cause shown (*measured*): with the server started 50 ms late, the base failed 3 of 3 ("run: handshake" at 30 s) and its relay's down task logged ECONNREFUSED; the fix passed 3 of 3.
Mutants redone, each failed twice: make-before-break off, the dial awaited, the relay holding nothing.
Counts rerun, interleaved by seed 20261226, 18 rounds alone and paired, one 4-CPU cloud container, debug build: before 5 of 18 alone and 2 of 18 paired; after 0 and 0. Together with the row's own runs, before 12 of 72 and after 0 of 72. Raw rows: `reask-rerun.tsv`.
§7.1 recomputed from the row's rows and found right. m1 (doc): §7.1 leaves out that `the_native_reconnect_is_answered_what_it_owed` failed, paired only, 1–2 of 18 in either arm. SWITCH-CLIENT-LOADED-SILENCE's brief now covers it (82143312f).
CI gate 51546000197 on 49d5e43e4 is green. A scratch merge onto claude/native-nearby-depth is clean, and the line docs are within size. Local gate not run (no WASM build here). The reviewed branch's line doc is left alone because another row is pushing to that branch.
For the owner: the fix to the flaky lab test is right. The test failed because its own simulated network quit when the server started a moment late. Now it never fails, in 72 runs. No product code changed. A third test that sometimes fails on a busy machine has been added to the row already queued for that. No decision is asked of you.
