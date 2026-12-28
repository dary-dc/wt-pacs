state: started
started: 2026-12-28 02:41 UTC
heartbeat: 2026-12-28 03:20 UTC
by: KpFuZkcL
outputs: claude/iphone-scheme-check-stall bdca38b44d, PR 1084, run 52212068537

## Resume

2026-12-28 03:20 UTC: 2026-12-28 03:50 UTC: run 52212068537 done (5 visits, 11 slow sessions); rows at docs/app/evidence/scheme-check-stops-short/runs/52212068537-bdca38b44-ios27. Reading: probe late 0.7-6.3 s in every window, the rule says server in 8 of 11 (longest single lateness), but the probe was stalled 56-98% of each server gap (derived). Source read: sampler a relative tokio sleep on #[tokio::main]. Next: stalled fraction in probe_windows.py ([skip ci]), results, verdict, settling row appended, line doc, done.
2026-12-28 02:59 UTC: 2026-12-28 03:20 UTC: run 52212068537 at its visits. Next as below: fetch artifact, probe_windows.py, results, verdict, line doc, done.
2026-12-28 02:47 UTC: 2026-12-28 03:05 UTC: protocol 253844e2ab pushed before the run; probe and reader at bdca38b44d (lab/viewer-shell/ios/lateness_probe.py, probe_windows.py; named-link.sh SLOW=6 VISITS=24, rows' probe_stall_s); gate --quick --no-browser --parts lab OK. Run 52212068537 in progress. Next: when it ends, fetch artifact scheme-check-stall-ios27 into docs/app/evidence/scheme-check-stops-short/runs/52212068537-bdca38b44-ios27/, python3 -I lab/viewer-shell/ios/probe_windows.py <host>, results section, verdict, line doc, ledger done.
2026-12-28 02:42 UTC: 2026-12-28 02:50 UTC: brief read; plan is the brief's. Next: protocol addendum in docs/app/evidence/scheme-check-stops-short.md on claude/iphone-scheme-check-stall, then lab/viewer-shell/ios/lateness_probe.py in named-link.sh's scheme-repeat, SLOW=6 VISITS=24, push to start the run.
2026-12-28 02:41 UTC: claimed. Next: the brief.

## Result
