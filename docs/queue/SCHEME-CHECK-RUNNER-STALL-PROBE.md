state: done
started: 2026-12-28 02:41 UTC
heartbeat: 2026-12-28 03:24 UTC
by: KpFuZkcL
outputs: claude/iphone-scheme-check-stall 2b001fe80b, PR 1084, run 52212068537; rows SCHEME-CHECK-SERVER-TICK and its review

## Resume

2026-12-28 03:20 UTC: 2026-12-28 03:50 UTC: run 52212068537 done (5 visits, 11 slow sessions); rows at docs/app/evidence/scheme-check-stops-short/runs/52212068537-bdca38b44-ios27. Reading: probe late 0.7-6.3 s in every window, the rule says server in 8 of 11 (longest single lateness), but the probe was stalled 56-98% of each server gap (derived). Source read: sampler a relative tokio sleep on #[tokio::main]. Next: stalled fraction in probe_windows.py ([skip ci]), results, verdict, settling row appended, line doc, done.
2026-12-28 02:59 UTC: 2026-12-28 03:20 UTC: run 52212068537 at its visits. Next as below: fetch artifact, probe_windows.py, results, verdict, line doc, done.
2026-12-28 02:47 UTC: 2026-12-28 03:05 UTC: protocol 253844e2ab pushed before the run; probe and reader at bdca38b44d (lab/viewer-shell/ios/lateness_probe.py, probe_windows.py; named-link.sh SLOW=6 VISITS=24, rows' probe_stall_s); gate --quick --no-browser --parts lab OK. Run 52212068537 in progress. Next: when it ends, fetch artifact scheme-check-stall-ios27 into docs/app/evidence/scheme-check-stops-short/runs/52212068537-bdca38b44-ios27/, python3 -I lab/viewer-shell/ios/probe_windows.py <host>, results section, verdict, line doc, ledger done.
2026-12-28 02:42 UTC: 2026-12-28 02:50 UTC: brief read; plan is the brief's. Next: protocol addendum in docs/app/evidence/scheme-check-stops-short.md on claude/iphone-scheme-check-stall, then lab/viewer-shell/ios/lateness_probe.py in named-link.sh's scheme-repeat, SLOW=6 VISITS=24, push to start the run.
2026-12-28 02:41 UTC: claimed. Next: the brief.

## Result

Done, verdict unsettled. Protocol 253844e2ab pushed before run 52212068537 at bdca38b44 (a 50 ms lateness probe beside the server, lab/viewer-shell/ios/lateness_probe.py; SLOW=6, VISITS=24). Rows: docs/app/evidence/scheme-check-stops-short/runs/52212068537-bdca38b44-ios27/.
It stopped at visit 5 with 11 slow sessions; visits 1 and 5 short. Every row now carries probe_stall_s (0.78 to 6.32 s here: all five visits ran on a stalled runner).
By the rule fixed before the run (longest single probe lateness), runner in 3 windows, server in 8: the server 1.5 to 8.7 s late, the probe 0.7 to 3.4 s. The probe was over 0.5 s late in every window; it never stayed on time.
But the probe is held back everywhere: 3.6 wakes a second, not 20; past due 76 % of the run, a median 75 % outside the slow windows (derived). Over the server's gaps it was past due 88 to 98 % in 9 of 11 (derived, read after the run).
Source read (option b): #[tokio::main]; the sampler sleeps relative to each row, then writes path.jsonl with a blocking open-append-close on its worker. Nothing shown at fault (theory).
Action: SCHEME-CHECK-SERVER-TICK and its review appended (two tickers inside the server, a thread and a runtime task, telemetry-only).
Fixtures: dbts_a1, iOS 27.2 simulator, one xcode-27 runner (3 cores), loopback relay, one run. Behaviour only, no iPhone's time.
Gate --quick --no-browser --parts lab OK. CI's gate did not run (PR 1084's base is not claude/release-v0). The results commit carries [skip ci] so it started no unplanned run.
For the owner: we put a small timer beside the server on the test machine to see whether the machine or our server causes the slow moments. The timer was itself late most of the time, even when nothing was slow. So it cannot separate the two causes. The next row puts the timer inside the server process instead. No server change is due yet.
