state: started
started: 2026-12-26 10:46 UTC
heartbeat: 2026-12-26 10:48 UTC
by: dY9Y2Au8
outputs: (none yet)

## Plan

Decided: whether PR 956's fix range (`adeaf2ea9..b572631a6` on `claude/under-page-whole-restart-unheard`) is ready, by §Reviews; not merged.
1. B1 per process: recompute the killed-gap table from the raw rows of CI 51933695989 (each restarted server's log: up time, reset, invalid CID; the client's end) and check the claim 3 of 3 within 0.7 s, fill within 3.7 s.
2. Page before run: `9429c7644` (protocol) committed before `816e522ac` and before the CI run's start (the run's created time from the API).
3. Mutant redone: apply `keep-alive.patch`, run its quiet-session test; remove the setting, the test must fail; the keyed restart test with its unkeyed mutant rerun.
4. Nothing else changed: the diff's files against the brief (whole.sh, verdict.py, workflow VISITS, the page, design line, line doc, patch); no product code path changed outside it.
5. The simpler form: is the gap arm the minimum; is the corrected verdict within the fixtures.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 10:48 UTC: 10:58 plan 6c26f25c2; page-before-run checked (9429c7644 10:17:52 < run created 10:18:56 on 816e522ac); gap table recomputed per process from rows/verdict.json/view logs: matches. Next: cargo test at b572631a6 in /tmp/wt-rev, keep-alive.patch applied, its mutant.
2026-12-26 10:46 UTC: claimed. Next: the brief.

## Result
