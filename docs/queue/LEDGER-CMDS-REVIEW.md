state: done
started: 2026-12-16T01:47Z
heartbeat: 2026-12-16 01:52 UTC
by: 1185WWZX
outputs: claude/work-ledger docs/queue/LEDGER-CMDS-REVIEW/ (findings.md, mutants.sh, mutants.txt, race_test.py); reviewed claude/ledger-cmds 002c7477a (PR 531), not changed, not merged
## Resume
2026-12-16 01:52 UTC: done; findings in docs/queue/LEDGER-CMDS-REVIEW/findings.md.
2026-12-16 01:51 UTC: the 4 duplicates are real races of 12-06/12-07 (outside the baseline period 12-10 14:30 to 12-12 20:30); the 3 'blocked' claims are coordinator re-queues. Mutants pushed: stale-base killed; stale-log survives ledger_test.py, killed by race_test.py; stale-due survives (near-equivalent). Next: findings.md, coordination line doc entry, done with DONE.log.
2026-12-16 01:49 UTC: tests (11) pass, worker's 8 mutants killed, replay re-run at da543e44f (after git fetch --shallow-since=2026-12-04) identical to LEDGER-CMDS/replay.txt. Next: classify the 4 duplicate claims (fa6664fb6, 28b491375, 2973b5625, 0c139dcb7) against the baseline; two mutants on publish/claim retry path; result on claude/ledger-cmds-review.
Claimed. Next: read the procedure (queue-2026-11-24.md), worker-usage.md N6, the work on claude/ledger-cmds (PR 531); re-run the replay; two mutants on the rebase and retry path; classify the 4 refused duplicate claims against the baseline.
## Result

Reviewed claude/ledger-cmds 002c7477a (PR 531), blind: findings in docs/queue/LEDGER-CMDS-REVIEW/findings.md.
Measured: 11 tests pass; the worker's 8 mutants killed; the replay re-run at da543e44f is byte-identical to replay.txt.
The 4 refused duplicates (12-06, 12-07) are true races: a running claim under a minute old overwritten, restored within 16 s. None is a resume; all fall before the baseline period (12-10 14:30 to 12-12 20:30), so its 0 stands.
F1: the replay's 3 "blocked re-takes" are coordinator re-queues, passed only because time and by: are set aside; take ROW also accepts a blocked row, which step 4 never picks.
F2: mutant stale-log-on-rebuild survives ledger_test.py; two finishes at once then lose a DONE.log line. ledger.py is right; race_test.py kills it.
F3: mutant stale-due-on-move survives, near-equivalent. F4 (minor): a push refused for another cause reads as a lost race. stale-base-on-retry killed.
Fixtures: the worker's throwaway local origin (bare repo, two clones, pre-push hook races), not GitHub; ledger history back to 12-04.
For the owner: the new commands work and do what a worker does by hand, and their check against the ledger's history re-runs exactly.
The four "duplicates" they would have refused were real: two sessions grabbed the same row within a minute, and the first fixed it by hand.
Two things to fix first: do not let take claim a blocked row, and add a test where two rows finish at once.
Owner decision: whether the worker's procedure names these commands once F1 and F2 are fixed.
