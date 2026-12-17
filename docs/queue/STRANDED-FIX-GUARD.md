state: done
started: 2026-12-17 17:11 UTC
heartbeat: 2026-12-17 17:18 UTC
by: 2wedK2TP
outputs: claude/stranded-fix-guard bfbf26cba, PR 565

## Resume

2026-12-17 17:16 UTC: replay at ced4c4a15 refused naming DEPLOY-AGENT-FIX (old ledger.py accepted); refusal text fixed; line doc pushed at bfbf26cba. Next: raw replay to docs/queue/STRANDED-FIX-GUARD/, draft PR, done.
2026-12-17 17:15 UTC: guard, tests (7 mutants killed) and the fix loop's sentence pushed on claude/stranded-fix-guard. Next: replay at ced4c4a15 on a throwaway origin, line doc, draft PR into claude/work-ledger, done.
2026-12-17 17:11 UTC: claimed. Next: the brief.

## Result

Done. `claude/stranded-fix-guard` at bfbf26cba, draft PR 565 into `claude/work-ledger`, not merged.
`ledger.py done ROW --state blocked` refuses, naming each row and queue file, while a row of an open listed queue file,
neither done nor blocked, needs `ROW done`; `--leave-waiting` accepts it for rows that wait for the owner. The review
fix loop now says: the appended `<ROW>-FIX` needs `—`, the other dependants re-pointed to `<ROW>-FIX-REVIEW done`.
Measured (this container): ledger_test.py ok with four new tests; seven guard mutants each fail a new test; replay at
`ced4c4a15` on a throwaway origin refuses DEPLOY-AGENT-REVIEW's block naming DEPLOY-AGENT-FIX (the old ledger.py wrote
it); at `b307f3507` nothing waits. Raw: `docs/queue/STRANDED-FIX-GUARD/checks.txt`. Not run: scripts/gate.sh (no
`--brief` on this branch; nothing it checks changed).
Readings for the review: a closed queue file's rows and blocked dependants do not hold a block.
In plain words: a review that ends blocked can no longer leave its fix row waiting forever on it; the command stops
and says which rows to re-point first, unless the session says they should wait for the owner.
