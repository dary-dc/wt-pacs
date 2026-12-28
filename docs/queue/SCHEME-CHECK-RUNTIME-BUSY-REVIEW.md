state: done
started: 2026-12-28 06:19 UTC
heartbeat: 2026-12-28 06:27 UTC
by: WxrpjcU1
outputs: claude/work-ledger docs/queue/SCHEME-CHECK-RUNTIME-BUSY-REVIEW/ (findings.md, recount.py); reviewed claude/iphone-scheme-check-stall 21e8f00af6, PR 1084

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

Done, no blocker. Ready to merge: claude/iphone-scheme-check-stall, 21e8f00af6 (PR 1084, into claude/iphone-named-buffer-link); not merged.
Checked: each protocol pushed before its run's code (GitHub's activity API: 04:59:03 before 04:59:17; 05:40:01 before 05:40:10); the setup and counted runs' figures recomputed by the review's own recount.py and holding; the change only in server/telemetry, series-server builds without the feature; four mutants of ticks.rs each fail a test; the reading mutated (reference always on time) moves the run from "decides nothing" to runtime 6 of 6.
M1: why the yielding reference stalls is now sourced (Apple's sched_yield calls swtch_pri, which lowers the thread's priority for one 10 ms quantum): it measured the yield, not a hold; the simplest next reference, a spin without yield, is not named on the page.
M2: busy_windows.py spreads each worker-busy read over 250 ms though the reads came a median 314 ms apart (path 4: 73 %, not 93 %); no verdict moves.
m1 to m4 (a selective "three of six", the reference's cpu cost unreported, its own work counted in a stall, no test that append_row notes its time) in docs/queue/SCHEME-CHECK-RUNTIME-BUSY-REVIEW/findings.md.
Fixtures: dbts_a1, iOS 27.2 simulator, one xcode-27 runner (3 cores), loopback relay; 2 and 3 visits; behaviour only. Not run here: the whole gate, the iOS job. The reviewed branch's line doc is left to its writer.
For the owner: the work holds up: its numbers recount, and it claims nothing it did not show. The test clock it used was certain to fail on a Mac, because macOS deliberately pushes a thread that keeps yielding to the back of the line for 10 ms; a clock that spins without yielding is the cheaper next try.
Owner decision: whether to queue that spinning reference as the next reading (recommended) before the real-time-thread one.
