state: done
started: 2026-12-26 21:26 UTC
heartbeat: 2026-12-26 21:32 UTC
by: a8V4Euhn
outputs: docs/queue/LIST-JUMP-BEGIN-CAUSE-REVIEW/findings.md; ready to merge: claude/list-jump-begin, 49b87d215 (PR 1031)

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

Done. Blind review of `claude/list-jump-begin` at `49b87d215` (draft PR 1031 into `claude/list-bounded`): no blocker.
Each section's protocol was pushed before its first counted rows and left unedited; every figure in §2 and §3 recomputed from `jump-begin.jsonl` and `jump-begin-repair.jsonl` reproduces but one (m1: 76 for 77 ms).
The new test passes 10 of 10 and fails on three mutants (the `continue` restored, the bound removed, the ask dropped). The repair is the simplest form, lab-levers only. Nothing outside the brief changed.
Gate: not run whole (no `wasm-pack` in this container, not installed); `cargo test` with and without lab-levers green, comment budget ok; CI did not run on a PR into `claude/list-bounded`; the branch merges into it without conflict.
Findings, none blocking (`docs/queue/LIST-JUMP-BEGIN-CAUSE-REVIEW/findings.md`): M1, today's product (A4) still holds a jump up to 0.8 s at r150 in a fill frame's stream open. The page leaves it to the list's bound, which is still a lab lever, so if LIST-UNDER-CUBIC ends "not in", it should append the fix row. m2, the README lacks §3's run command. m3, `list-small-jump.md`'s "so not the list's" was dropped where it should have been corrected. m4, PR 1031 carries PR 1027's commits.
No line doc changed: the transport line doc is on the reviewed branch, which this row does not push to.

For the owner, in plain words: the diagnosis and the fix check out. On the slow test link, your jump request reached the server on time and then waited there. The test server's fix starts the image as soon as the request arrives. Today's server has a second wait of its own, which goes away only if the proposed design ships. If it doesn't, that wait needs its own fix.

ready to merge: claude/list-jump-begin, 49b87d215
