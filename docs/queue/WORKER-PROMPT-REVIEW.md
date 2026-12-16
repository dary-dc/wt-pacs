state: done
started: 2026-12-16 03:34 UTC
heartbeat: 2026-12-16 03:36 UTC
by: 6aKJd1w9
outputs: docs/queue/WORKER-PROMPT-REVIEW/findings.md on claude/work-ledger; PR 541 not merged (B1)
## Resume
2026-12-16 03:35 UTC: read the diff (2 files, steps 1/5/7 and No work lost; 4 prompt clauses), ledger.py and host.py; ledger_test and host_test ok; B1 found (HOST_WAIT_SECONDS=1800 lets the host hold go stale), checked on a throwaway origin. Next: findings, fix-loop rows, no merge.
2026-12-16 03:34 UTC: claimed. Next: blind review of claude/worker-prompt against claude/work-ledger: every changed step of docs/queue-2026-11-24.md and docs/queue/usage/worker-prompt.txt read against docs/queue/ledger.py, host.py and their tests; nothing else changed. No blocker: merge into claude/work-ledger --no-ff with gate green.
## Result

Not merged: one blocker. Findings: docs/queue/WORKER-PROMPT-REVIEW/findings.md (PR 541, claude/worker-prompt 3418e7b2d).
Diff (read): two files only, steps 1, 5, 7 and No work lost of the procedure, four clauses of the prompt; nothing else changed.
B1 (blocker): the prompt's HOST_WAIT_SECONDS=1800 lets a waiting row's lab-host hold pass host.py's STALE_SECONDS (3600) between two waits:
host.py beats the hold only at a wait's start and only past 30 min, so 29 + 30 + a turn > 60 min (derived).
Measured on host_test's throwaway origin (hold_gap.py): a timed-out wait leaves a 29-min-old hold unbeaten; a 60-min-old hold is taken by another row.
m1 (minor): the gate-log bullet needs a ledger checkout and a hand push that no command provides.
Checked, no finding: take/beat/done and host.py hold/free/run/wait behave as the new text says; ledger_test and host_test ok.
Live check: this row's heartbeat and finish were written with the step-1 copy and ledger.py beat/done, by: from the session id.
Fix loop: WORKER-PROMPT-FIX and WORKER-PROMPT-FIX-REVIEW appended to docs/queue-usage-2026-12-16.md (the latter merges).
Limits: one throwaway origin, no real lab-host job; gate.sh --brief read on claude/gate-brief, not run.
For the owner: the new procedure lets workers wait 30 minutes on a lab-host job in one go, but the host's lock counts as
abandoned after an hour without a heartbeat and the wait only refreshes it at its start, so a long job could let a
second row grab the host. A short fix row shortens the wait (or makes the wait refresh the lock), then a fresh review merges.
