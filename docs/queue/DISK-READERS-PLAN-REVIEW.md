state: done
started: 2026-12-22 21:01 UTC
heartbeat: 2026-12-22 21:09 UTC
by: FCB7VCDn
outputs: findings docs/queue/DISK-READERS-PLAN-REVIEW/findings.md on claude/work-ledger; PR 648 reviewed at b178be614; fix rows appended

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

Done: blind review of PR 648 (`claude/disk-readers` at `b178be614`), an advocate for each arm. Findings: `docs/queue/DISK-READERS-PLAN-REVIEW/findings.md`. Not merged.
Blocker B1: `summary.py` applies its cold floor to every row. Past RAM it drops each A2 row where the advice worked (the probe then hits) and every fill row (~1 % misses by design). The names-advised question and prediction 4 cannot be answered. Shown on synthetic rows.
M1: only the ring has an A/A. On a host that refuses io_uring every contrast becomes "too few rounds".
M2: saturation is claimed but never computed. Each side is pinned to a quarter of the cores, one core on a 4-vCPU host.
M3: the cells where theory says the arms separate (1 session, and 16 on NVMe) get 16 asks × 4 rounds.
M4: the NVMe "~2–3 threads" contradicts the page's own Q ≈ 64. The conclusion, 512 never binds first, holds.
M5: a mutant that drops `--ask-slots` in `LabLevers::onto` passes every test, and no row records `named`.
Minors: m1, outcome 1's diagonal is not a computed contrast. m2, "sessions disjoint" is false past 64 forced sessions. m3, "safe on a machine in use" evicts the page cache.
The arms are at their best in code, and the 2 × 2 keeps the two questions apart.
Rerun here (4-vCPU cloud container): the levers' 3 tests pass. Two of the three mutants are caught (M5 is the third).
Appended: DISK-READERS-PLAN-FIX (needs —) and DISK-READERS-PLAN-FIX-REVIEW. The line doc's update is the fix's, on its branch.
Fixtures and limits: code reading and synthetic rows only, nothing timed.
In plain words: the test plan is fair to every reader design, but its scoring would throw away the rows where "tell the kernel what is coming" works. It also cannot see when the test machine is the bottleneck. One fix round makes it ready to run.
Owner decision: none.
