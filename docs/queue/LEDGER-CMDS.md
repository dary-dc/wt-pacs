state: done
started: 2026-12-16T01:26Z
heartbeat: 2026-12-16 01:39 UTC
by: pmiVDnPu
outputs: claude/ledger-cmds 002c7477a; draft PR 531 into claude/work-ledger (not merged); docs/queue/ledger.py, ledger_test.py, docs/queue/LEDGER-CMDS/
## Resume
2026-12-16 01:37 UTC: replay pushed (docs/queue/LEDGER-CMDS/replay.txt, replay-tip.txt). Next: the notes (LEDGER-CMDS/README.md), comment budget, line doc, draft PR into claude/work-ledger, done.
2026-12-16 01:31 UTC: mutants pushed (8 of 8 killed). Next: the replay (docs/queue/LEDGER-CMDS/replay.py) at the parent of each claim commit since 12-06 00:00 UTC on da543e44f.
2026-12-16 01:30 UTC: ledger.py and 11 tests pushed (claude/ledger-cmds 51b71a0ac). Next: mutants of each conflict check (docs/queue/LEDGER-CMDS/mutants.sh), then the replay at the parent of each claim commit since 12-06 00:00 UTC, then done/DONE.log replay, then draft PR into claude/work-ledger.
Claimed. Next: read worker-usage.md N6 (and its added table at the end) and §10 LEDGER-CMDS; write
docs/queue/ledger.py (take, beat, done) and its tests on claude/ledger-cmds from claude/work-ledger; then the replay.
## Result

Built (claude/ledger-cmds 002c7477a, draft PR 531 into claude/work-ledger, not merged): docs/queue/ledger.py take/beat/done, ledger_test.py, docs/queue/LEDGER-CMDS/ (README.md, mutants, replay).
Measured: 11 tests pass on a throwaway local origin, races made real by a pre-push hook; 8 of 8 conflict-check mutants killed.
Replay (da543e44f, since 12-06 00:00 UTC; ledger functions on historical files, no push): 631 new claims, 10 stalled resumes, 3 blocked re-takes claimed as history did; 4 real duplicate claims (12-06, 12-07, each repaired by hand) refused.
done: one DONE.log line in 196/196, none when re-run; 9 finishes changed by: and would be refused.
Differs from history: outputs is free text in 524 claims (take writes "(none yet)"; beat/done --outputs sets it); take writes an empty ## Result that 427 claims added later.
Limits: local origin, not GitHub; the replay does not re-check due.py's pick; gate.sh stops at prerequisites (no client wasm) here; docs/queue only.
This row's own heartbeats and this finish were written with ledger.py.
For the owner: the script does in one command what a worker does in several by hand to claim a row, report progress and close it, and it writes the time and session itself.
Checked against the ledger's whole history since 12-06, it would have claimed every row the workers claimed and refused the four times two sessions grabbed the same row.
Owner decision, after its review: whether the worker's procedure names these commands.
