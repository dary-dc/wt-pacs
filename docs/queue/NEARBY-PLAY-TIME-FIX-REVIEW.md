state: done
started: 2026-12-24 06:06 UTC
heartbeat: 2026-12-24 06:09 UTC
by: ajn7TvQ8
outputs: claude/work-ledger 72928d3eb findings; PR 809 reviewed at 219ebffd0, not merged

## Plan

Decides: whether PR 809 (`claude/nearby-play-time` 219ebffd0) closes B1, B2, M1, M2 (and m1, m2) of NEARBY-PLAY-TIME-REVIEW's findings, nothing else changed.
(1) Diff 9763f5f2f..219ebffd0: every changed line maps to a finding or the addendum; anything else named.
(2) Addendum: its protocol commit d15e0e358 precedes the first counted row's commit (05ad3c82a), the protocol text unchanged after it.
(3) Recompute: summary.py on rows.jsonl and g1-rerun.jsonl reproduces the page's numbers (outcome D, 3 late runs a tree, Fisher p); B1's two frames and their group read from the rows.
(4) Mutants: summary_test.py's new tests fail on a mutant of each new count.
(5) M1's order claims and the owner's-state counts re-derived from the rows.
Ends: closed or not per finding, fix rows if any; not merged.

## Resume

2026-12-24 06:08 UTC: 06:20 diff read; summary.py reproduces both tables; summary_test 3 OK, 7 of 8 mutants killed (setdefault equivalent on rows); next: addendum order of commits, Fisher p, B1 frames, M1 wants, findings
2026-12-24 06:06 UTC: claimed. Next: the brief.

## Result

PR 809 (`claude/nearby-play-time` 219ebffd0) reviewed blind: B1, B2, M1, M2, m1, m2 closed against NEARBY-PLAY-TIME-REVIEW's findings, nothing else changed, no blocker. Not merged (brief).
The addendum's protocol (d15e0e358, 05:41) came before its counted rows (05ad3c82a, 06:01), and its protocol text did not change after. summary.py reproduces both tables exactly, and Fisher p = 0.68. Outcome D holds: no late step had its frame owed.
B1's frames 36 and 38 were checked against the decoder stamps. M1's 1 316 wants and the owner's state at 6–14 ticks were re-derived from the rows. summary_test passes, and 7 of 8 mutants fail it (the setdefault mutant gives the same result on all rows).
There are five minors (wording, one test gap, gate prerequisites), none needing a fix row: docs/queue/NEARBY-PLAY-TIME-FIX-REVIEW/findings.md.
In plain words: the fix says what the runs show. With one processor and every picture its own group, the release and the fix were late equally often, and every picture was already decoded each time. So nothing in the viewer's order needs fixing there. The release's one late rerun was a run of key steps that each waited longer, not its clock, and the design line could say so (m3).
