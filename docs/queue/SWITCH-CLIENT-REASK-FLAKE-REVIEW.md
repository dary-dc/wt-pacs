state: started
started: 2026-12-24 08:50 UTC
heartbeat: 2026-12-24 08:50 UTC
by: dHWYJkGj
outputs: (none yet)

## Plan
Decided by: does PR 788's tip 49d5e43e4 (fix 223527ed5) show the cause, count it right, and change nothing else.
1. Diff 14cbe3380..49d5e43e4: only the test fixture `held_relay` and two docs; read the other relay for the simpler form.
2. Cause: rebuild base and fix with the server's listen delayed 50 ms (the row's reproduction); before fails, after passes.
3. Mutants redone on the fix: make-before-break off, the dial awaited, the relay holding nothing; plus the fix reverted.
4. Counts: the row's runs.py rerun, before/after interleaved under a new seed, alone and paired; recompute the page's
   table from the row's raw tsv.
5. CI gate run 51546000197 read on 49d5e43e4. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-24 08:50 UTC: claimed. Next: the brief.

## Result
