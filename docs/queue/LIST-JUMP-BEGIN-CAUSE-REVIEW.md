state: started
started: 2026-12-26 21:26 UTC
heartbeat: 2026-12-26 21:29 UTC
by: a8V4Euhn
outputs: (none yet)

## Plan

Blind review of `claude/list-jump-begin` at `49b87d215` (PR 1031), §Reviews, against the brief and plan of LIST-JUMP-BEGIN-CAUSE.
(1) Page before rows: each section's protocol commit precedes the commit that first added its counted rows (git log -- the jsonl).
(2) Rows recomputed: begin_line.py and an independent script of mine over jump-begin.jsonl and jump-begin-repair.jsonl; every figure in §2 and §3 checked.
(3) Code: the server.rs change read against the claim; the new test run, then mutated (the old continue restored, and one more) and seen to fail.
(4) Stamps lab-only, nothing outside the brief changed (diff from 336701659), the simpler form looked for; gate run on the branch.
(5) Claims inside fixtures; no arm below its best (LR-before's binary is the right one). Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 21:29 UTC: 21:29 UTC: rows recomputed (begin_line, jump_line, own script): all §2/§3 figures hold but one (A4 begun after read 77-815, page 76-815); protocols pushed before rows and unedited. Findings so far: m (76 vs 77), m (README lacks the repair run's command), m (list-small-jump's 'not the list's' dropped, not corrected), M1 (A4's 0.8 s wait in today's product rides on the list landing). Next: gate on 49b87d215: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LIST-JUMP-BEGIN-CAUSE-REVIEW/gate.log
2026-12-26 21:28 UTC: 21:28 UTC: test passes 10/10 at 49b87d215; mutants (continue restored, bound removed, ask dropped) each fail. Next: page-before-rows order, rows recomputed, diff scope, gate.
2026-12-26 21:26 UTC: claimed. Next: the brief.

## Result
