state: done
started: 2026-12-16T01:24Z
heartbeat: 2026-12-16T01:31Z
by: jLiTTw9Y
outputs: claude/week-report 73cf7f555, draft PR #529 into claude/worker-usage (not merged)
## Resume
Done. Nothing left for this row; WEEK-REPORT-REVIEW reads PR #529 blind.
## Result
* `docs/queue/week_report.py` (measured): run on the baseline period (12-10 14:30 to 12-12 20:31 UTC, ledger
  `da543e44f`, line docs `600b96832`) it reproduces all 18 cells of the baseline column; `week_report_test.py` checks
  that, plus a `pro` and an account-less record left out and named (hand-built records), claims and the allowance rule.
* Mutants: 11 new in `usage_mutants.py`, one keeping a `pro` record; 28 of 28 caught (measured).
* Found: the baseline's 769 commits-per-row counts `ROW:` subjects only; its note said "or `queue: ROW`" (822).
  Corrected in place in `week-2026-12-21.md`, which also gets Monday's command.
* Limits: fixtures are one past period and two allowance readings copied from the baseline; no week has run (one
  `max` record on 12-16). A session's kind is its model; how a session ended is not in the records. The gate stopped
  at its prerequisites (no built client here); no product file changed. Needs full history (`fetch --unshallow`).
* For the owner, plainly: the report is now one command. It counts the same things the baseline counted by hand and
  gets the same numbers, so Monday's column can be compared with it. The weekly-allowance figures still need the Max
  session to copy its readings into a small file first, because only that session can see them.
