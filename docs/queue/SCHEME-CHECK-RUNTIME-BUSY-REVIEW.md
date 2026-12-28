state: started
started: 2026-12-28 06:19 UTC
heartbeat: 2026-12-28 06:21 UTC
by: WxrpjcU1
outputs: (none yet)

## Plan

Decided: a blind review of SCHEME-CHECK-RUNTIME-BUSY (qwHzigvE) on `claude/iphone-scheme-check-stall` 21e8f00af6 (PR 1084),
nothing merged. In order, each a finding or a pass:
1. Order: protocol 40c5f73fcf and fallback 312601201e pushed before the code each run ran (setup 52228379303, counted
   52233365271); read each run's head_sha by `gh api`.
2. The reference's background first: recompute from the setup and counted runs' committed logs (own script in the
   review folder, not `busy_windows.py`) its share past due / stalled over the whole run, against the page's figures.
3. Each late window: recompute the reference's, the task's and the workers' busy shares against `path.jsonl`'s gaps;
   append_row's 27 of 269 >= 100 ms and 1 050 ms max.
4. Code: the change only under `telemetry` (diff of `server/`, a build without the feature), tests rerun, the six
   mutants redone; the brief's VISITS=24 against the counted 3 visits.
5. Mutate the reading (the reference always on time) and see the verdict move.
Findings in `docs/queue/SCHEME-CHECK-RUNTIME-BUSY-REVIEW/findings.md`; blockers append FIX rows, else "ready to merge".

## Resume

2026-12-28 06:21 UTC: Order passes (protocol 04:59:03 before code 04:59:17; fallback 05:40:01 before 05:40:10, GitHub activity API); recount.py pushed: setup and counted figures reproduce, the mutant moves the verdict to runtime 6/6; next: sources for yield on macOS, the telemetry-only build, tests and mutants, findings.md, done
2026-12-28 06:19 UTC: claimed. Next: the brief.

## Result
