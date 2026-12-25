state: started
started: 2026-12-25 04:59 UTC
heartbeat: 2026-12-25 05:02 UTC
by: 3KS4Y3yg
outputs: (none yet)

## Plan

Decides: whether claude/one-downloader (PR 861, 0b60460c02) is ready to merge or needs fix rows. Blind: written by 3KS4Y3yg, the work by h7xBEcXJ.
(1) What is left of the old way: grep the branch's product code (client/, server/) for the second downloader, its worker and
session, the pause, the exact transport fetch, lab keys; read the diff against 2b7610d05; recount lines added and removed.
(2) The numbers of (4): protocol commit 299731914 before the first counted visit (commit time against the rows' first ts);
rows what the page says (counts, rounds, arms, seeded order); rule.py rerun from the committed rows and every quoted figure
recomputed; the claim inside the fixtures; any arm below its best.
(3) The code: the new tests rerun and mutated again (aLostExactAskIsAskedAgain, the cache test, PR 852's server test);
nothing outside the brief changed; the simpler form looked for. Gate where this container can run it, CI read.
Checked by: each finding with its file:line or row count. Ends "ready to merge: claude/one-downloader, commit" or fix rows.

## Resume

2026-12-25 05:02 UTC: 2026-12-25 05:20 UTC: Read: protocol 299731914 pushed 03:14:53, first visit 03:25:57; rule.py and bytes.py rerun from rows reproduce every quoted figure; voids 25 balanced; client mutants (lost exact ask, cache kept/read) redone, killed. Old-way remnants found: controller.exactClient shim, client/README.md §Optimal quality stale, dev-server --exact-transport/demo-pair exact-transport.json unread by the pair. Next: server tests in /home/user/rv (cargo test -p series-server exact), mutants, findings.
2026-12-25 04:59 UTC: claimed. Next: the brief.

## Result
