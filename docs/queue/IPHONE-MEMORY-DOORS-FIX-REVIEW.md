state: done
started: 2026-12-26 05:07 UTC
heartbeat: 2026-12-26 05:15 UTC
by: jmbKMBmG
outputs: claude/iphone-memory-doors, 07dbe8d9d, PR 954 (reviewed, not merged); findings docs/queue/IPHONE-MEMORY-DOORS-FIX-REVIEW/findings.md

## Plan

Decided: a blind review of `claude/iphone-memory-doors` 5e21bf46f..07dbe8d9d against the findings' B1, B2, M1, M2, m1, m2.
(1) The amendment's commit and push time against run 51888871640's creation (gh api). (2) The new rows byte-compared with
the run's artifacts; the page's P3 and P6 numbers recomputed from them. (3) The code diff read: only M2's one interval and
B2's launch rows. (4) The iOS 27 account read against the committed artifact and the job's log. (5) M1's source lines
re-fetched. (6) Nothing else changed: diff stat against the findings; line-doc and comment steps on a scratch merge onto
`claude/app-docs-gather`. Ends "ready to merge" or fix rows.

## Resume

2026-12-26 05:12 UTC: B1 amendment pushed 03:13:15 before run 51888871640 (03:13:44); rows cmp-identical to artifacts (both runs); P3, P6 recomputed; M1 re-read at the tag; launch/yardstick diff read; line docs, comment budget ok on scratch merge ad3f373fd. Gate --quick --no-browser --parts lab running on the scratch merge. Next: findings, done.
2026-12-26 05:07 UTC: claimed. Next: the brief.

## Result

Done: no blocker. Ready to merge: `claude/iphone-memory-doors`, `07dbe8d9d` (PR 954, into `claude/app-docs-gather`); not merged.
B1 closed: the amendment `c3d3f6823` pushed 03:13:15 UTC, run 51888871640 created 03:13:44 on its child; P6 recomputed from the rows, 10 of 10 exact during the hold, the `page` mutant failing the channel.
M2 closed: the copy timed as one interval; P3's medians (3.4–9.7×, 2.0× at the extremes) recompute.
B2, m2 closed as the brief allows: 51856917321's artifact committed byte-identical; the six iOS 27 jobs' times match the API; cause unknown and owed, not put on the runner; the launch rows work on iOS 26.
M1, m1 closed: re-read at `WebKit-7626.1.17.10.8`; P2 labelled derived.
Rows of the new run byte-identical to the artifact; nothing outside the findings changed.
Checks: scratch merge onto `claude/app-docs-gather` clean; comment budget, line-doc sizes and `gate.sh --quick --no-browser --parts lab` OK. Not run: product and native parts, browsers, simulators.
Minors m1 (the workflow's `iOS-27-2-` runtime misread is unfixed), m2: `docs/queue/IPHONE-MEMORY-DOORS-FIX-REVIEW/findings.md`.
In plain words: the fixes do what the first review asked; the numbers check out from the raw data; the page is ready to gather. No owner decision.
