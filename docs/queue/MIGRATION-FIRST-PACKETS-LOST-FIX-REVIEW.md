state: done
started: 2026-12-31 20:48 UTC
heartbeat: 2026-12-31 21:04 UTC
by: ozsJBp74
outputs: docs/queue/MIGRATION-FIRST-PACKETS-LOST-FIX-REVIEW/findings.md on claude/work-ledger (94ea2168da); reviewed claude/migration-what-decides-it 901b19d2b4, PR 1105, not merged

## Resume

2026-12-31 20:58 UTC: Findings pushed (docs/queue/MIGRATION-FIRST-PACKETS-LOST-FIX-REVIEW/findings.md): holds, m1 m2 n1. Next: read CI gate (product) on PR 1105, then ledger.py done.
2026-12-31 20:53 UTC: Run first done (25 side by side all pass; other quinn cases 5/5; figures recomputed, match). Next: mutants M4, M4 without the stayed check, log 'migration initiated' unmatched, nothing dropped; then findings in docs/queue/MIGRATION-FIRST-PACKETS-LOST-FIX-REVIEW/.
2026-12-31 20:48 UTC: Claimed; reviewing claude/migration-what-decides-it at 901b19d2b4 (fix c3d531cf2e..901b19d2b4). Next: build lab/migration, rerun the five cases and M4, mutants, then read the diff.
2026-12-31 20:48 UTC: claimed. Next: the brief.

## Result

Blind review of the fix on `claude/migration-what-decides-it` at `901b19d2b4` (PR 1105, `c3d531cf2e..901b19d2b4`); fixture: another cloud container, Linux 6.18, veth, no delay, debug build, quinn-proto 0.11.19, no IPv6 here (`moves-ipv6` not run), behaviour only.
Rerun (*measured*): the five cases 5 each side by side, 21 pass and 4 `stayed` counting nothing received, exit 0; every other quinn case 5 of 5 pass (`new_address` changed for all).
B1 closed: M4 (the hold drops what the server receives) fails 5 of 5 and the batch; with the `stayed` check disabled the batch check alone still fails.
B2 closed: "given up" and "moved" are counted from quinn's own log (`:3064` "migration initiated", `:1224` "path validation failed"); counts recomputed from the raw output match the page (e.g. 105 × (2 moves, 1 given up) for `lost-keep-alive`).
One mutant per changed assertion: nothing dropped, 6 of 6 fail on `given_up` alone; "migration initiated" unmatched, `lost-owed-ack`'s moved runs fail and the batch fails.
`lost-keep-alive`'s old failure did not recur in 105 runs; §8 says its reading is not shown. Every new range and derived figure recomputes from the rows; quinn lines checked at 0.11.19 and 0.11.14.
Nothing but the named lines changed; merged onto `claude/release-v0` in scratch with no conflict, line docs within size, comment budget ok; CI on PR 1105 green (gate product and lab, deploy, parts).
Minors: m1 `:1223` is `:1224`, and no 0.11.14 line for `:3064` (`:3052`); m2 the 29–83 ms range mixes the rerun with the 100 runs; n1 (pre-existing, outside the change) `tcp` misses its 100 ms margin under load (1 of 5 with the second table, 5 of 5 with all cases at once), passes 5 of 5 alone at parent and fix.
Verdict: holds. Not merged. Findings and raw rows: `docs/queue/MIGRATION-FIRST-PACKETS-LOST-FIX-REVIEW/`. The line doc on the reviewed branch was left to its author (not this session's branch).
For the owner: the fix does what the review asked. The test now reads quinn's own record of when it moved and gave up, and a silent client's run can no longer pass without testing anything. Both checks fail when the code is broken on purpose, and every figure recomputes from the raw rows. The conclusion stands: a client that keeps sending keeps its connection, and one that sends nothing loses it. One unrelated TCP check is timing-sensitive on a busy machine. It is worth a small fix in the gathering row.
