state: done
started: 2026-12-25 02:03 UTC
heartbeat: 2026-12-25 02:06 UTC
by: 2rvu8xRC
outputs: docs/queue/PACE-IN-FOURS-CONTROLLER-REVIEW/findings.md; reviewed claude/pace-in-fours-controller 1e267fd75, PR 859

## Plan

Decides: whether PACE-IN-FOURS-CONTROLLER's verdict (L: bbr's drops make the fours; F refuted) stands, or fix rows.
(1) Protocol before rows: the protocol commit (867effb23) is an ancestor of the first counted rows' commit, and the rows' run times follow it.
(2) Rows are what the page says: 24 visits, arms A, A-bound, A+, cells RETURN and SCROLL, r150, 4 rounds in lab/order.mjs's order; VOIDs named.
(3) Recompute from bound.jsonl: fours per visit on A RETURN (gate: >=3 of 4), drops ratio A-bound/A (< 0.1 for L), the reader's frame first, frame 15's flight, steps 15-30 summed.
(4) Each prediction (L, F) against the rows; the claim inside its fixtures; no arm below its best (A-bound built as the server's flag, not lab code changing the arm).
(5) Code: the diff touches lab code only; the arm's server flag is the existing --congestion bbr-bound.
Checked by: a script in the scratchpad reading the rows; findings in docs/queue/PACE-IN-FOURS-CONTROLLER-REVIEW/findings.md. Ends "ready to merge" or fix rows (brief says not merged).

## Resume

2026-12-25 02:05 UTC: 2026-12-25 02:05 UTC: findings pushed (docs/queue/PACE-IN-FOURS-CONTROLLER-REVIEW/findings.md): no blocker, m1-m5. Next: done.
2026-12-25 02:03 UTC: claimed. Next: the brief.

## Result

done: no blocker; PACE-IN-FOURS-CONTROLLER's verdict (L holds, F refuted, on RETURN, r150) stands. ready to merge: claude/pace-in-fours-controller, 1e267fd75 (PR 859, into claude/pace-in-fours; not merged by this row).
Protocol 867effb23 pushed 01:20:26 UTC (GitHub push activity), first counted row 01:24:05; protocol and lab code unchanged after it.
Rows: 24 visits in lab/order.mjs's order, the two VOIDs as named; A-bound differs from A by --congestion bbr-bound only.
Recomputed independently (derived): A RETURN fours in 4 of 4 visits (gate holds), A-bound 0 of 4; drops ratio 0.031 (SCROLL 0.029); step to frame 15 under 1.5 s 0/4 against 4/4; steps 15-30 summed 13.9 against 12.0 s. Every table cell matches.
Minors m1-m5 (wording; no fix row): "drops" names a mechanism the run does not separate from the queue (the controller is what is shown); the owner's paragraph says the server throws packets away (the relay's queue drops them); fills quoted as medians read as ranges; "lands first" is a step threshold; a Resume time. docs/queue/PACE-IN-FOURS-CONTROLLER-REVIEW/findings.md.
Scope: the row's own (one 4-vCPU cloud container, the relay rig, r150, padded 50-frame fixture, headless Chromium).
Checks: scratch merge onto claude/pace-in-fours: line-doc size, comment budget, links (base's 3 only), node --check, py_compile green; full gate not run here; CI did not run on PR 859. No line doc changed: the review has no output branch.
Owner, in plain words: the earlier finding holds when checked from its raw numbers. With today's sending setting the asked-for image arrives 2-3 s late on the slow test link because the server overfills the link's queue; the gentler setting you already have (bbr-bound) fixes it. The choice between the two stays yours.
