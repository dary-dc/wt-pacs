state: started
started: 2026-12-22 21:01 UTC
heartbeat: 2026-12-22 21:03 UTC
by: FCB7VCDn
outputs: (none yet)

## Plan

Decided by the brief: a blind review of PR 648 (`claude/disk-readers` at `b178be614`) by §Reviews, an advocate for each arm; nothing merged.
1. Read the page, `run.sh`, `summary.py`, `server_ab` and the two levers against the brief and the plan in `docs/queue/DISK-READERS-PLAN.md`.
2. One advocate per arm (pool·1, pool·1+WILLNEED, pool·4, ring·1, ring·4), each from a subagent that wrote none of it: is the arm below its best in code or in the protocol.
3. Myself: can the protocol separate the arms on each host (sessions, miss forcing, repeats, noise); are the two questions apart; the theory's numbers recomputed.
4. Rerun the claims a container can: server tests with lab-levers, the mutants of the two levers, `run.sh --plan`.
5. Findings in `docs/queue/DISK-READERS-PLAN-REVIEW/findings.md`; blockers append DISK-READERS-PLAN-FIX and its review; else "ready to merge: branch, commit".
Checked by: each finding cites file:line and how it fails.

## Resume

2026-12-22 21:03 UTC: 2026-12-22 21:03 UTC: read the page, levers, run.sh, summary.py (PR 648 at b178be614). Found: the cold filter drops A2's and every fill row past RAM; theory's NVMe thread count. Next: rerun the lever tests and mutants, then findings.md
2026-12-22 21:01 UTC: claimed. Next: the brief.

## Result
