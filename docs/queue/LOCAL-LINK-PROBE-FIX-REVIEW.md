state: started
started: 2026-12-21 22:46 UTC
heartbeat: 2026-12-21 22:51 UTC
by: TLg7ztYe
outputs: (none yet)

## Plan

Decided: read `claude/app-shell-probe` from LOCAL-LINK-PROBE-REVIEW's `737ec1e88` to the fix's tip (PR 584) against each finding
B1, m1-m4, n1-n3 as `docs/queue/LOCAL-LINK-PROBE-REVIEW.md` §Findings asks; the fix's status file read only after.
Checked by: B1's restated bands recomputed by `local_link_cost.py` (`links(130*262144, 130, end)` at `dab24ea08`) and compared to
the dated section; each fix's line read; the unit tests and the smoke rerun where the container can (SDK, Chrome); m1's sign flip
re-applied and seen caught; mutants of my own on m2, m3, m4 and the new tests. Nothing else changed (diff read whole).
Rules out: a phone run; a change to the study; a merge. Findings and verdict in this file.

## Resume

2026-12-21 22:51 UTC: smoke at 349dd3fed exit 0; mutants: sign and no-first-take caught, stamps-lost survives (frameMs all null passes); next: clock-null, shift-by-one, isolation mutants, then the Kotlin build
2026-12-21 22:46 UTC: B1's bands recomputed by local_link_cost.py at dab24ea08: match the restatement; next: smoke at 349dd3fed, mutants (m1 sign, m2 take, m4 isolation), build if the SDK installs
2026-12-21 22:46 UTC: claimed. Next: the brief.

## Result
