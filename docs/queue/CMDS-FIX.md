state: done
started: 2026-12-16 02:58 UTC
heartbeat: 2026-12-16 03:13 UTC
by: Nkfb6cun
outputs: claude/host-cmd 100bfc58b (fixes bdb27add7), PR 535 body updated, not merged; notes docs/queue/CMDS-FIX/ on claude/host-cmd
## Resume
2026-12-16 03:13 UTC: done.
2026-12-16 03:05 UTC: fixes and tests pushed (bdb27add7). Next: mutants, replay, notes, PR 535 body, line doc.
Claimed. Next: read LEDGER-CMDS-REVIEW and HOST-CMD-REVIEW findings; fix F1, F2, M1, M2 on claude/host-cmd from 1b91d9d73.
## Result

On claude/host-cmd (PR 535, draft, not merged): F1, F2, M1, M2 of the two reviews, nothing else; claude/ledger-cmds left as it was.
F1: take refuses a blocked row. Its test fails on 1b91d9d73 (claimed BLK) and passes after (measured).
F2: test_racing_finishes_keep_both_lines in ledger_test.py; the code was right, so it passes on 1b91d9d73 and kills stale-log-on-rebuild.
M1: a hold with an empty heartbeat counts from its since; neither readable is refused. Test fails on 1b91d9d73 (59 min taken), passes after; the real 12-11 hold (9cc1f3c81) is now refused.
M2: tests for a repeated job id in one minute and wait on a job never asked; they kill job-unique and wait-needs-job.
Replay re-run at da543e44f: identical but the 3 blocked re-takes (the coordinator's re-queues), now refused 3 of 3. README rows corrected.
Mutants: 7 killed (each fix undone, the reviews' survivors on these checks); 4 survive as expected and out of scope (F3, n1, m1 x2). HOST-CMD 14/14, LEDGER-CMDS 8/8 re-run.
Tests: ledger_test.py 12, host_test.py 13 pass. Fixtures: the tests' throwaway local origin with fake jobs/results branches; not GitHub, not the runner; no host job. gate.sh not run (no server or client change).
For the owner: the two command tools now refuse the two things they wrongly allowed. A worker can no longer pick up a row
someone marked blocked, and a host hold written by hand without a heartbeat is treated as fresh for an hour from when it began instead of
being taken over at once. The three tests the reviews said were missing are in, and each was checked by breaking the code on purpose.
Owner decision: none; CMDS-FIX-REVIEW reads it next.
