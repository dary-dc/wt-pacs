state: started
started: 2026-12-27 20:43 UTC
heartbeat: 2026-12-27 21:16 UTC
by: cuGJGw2y
outputs: (none yet)

## Resume

2026-12-27 21:16 UTC: 2026-12-27 21:50 UTC: run 52169332201 in its fallback-mutant step; next: rows, findings, fix rows
2026-12-27 20:59 UTC: 2026-12-27 21:33 UTC: run 52169332201 at e4d0d3038 running; hold ratio 1.76, fills 1.02-1.18, rubbish 10-20 MB recomputed from rows, agree; next: read its rows (gh api artifacts), findings.md, fix rows
2026-12-27 20:48 UTC: 2026-12-27 21:20 UTC: probes registered (work-ledger 9e4388f97, findings.md); e4d0d3038 pushed on claude/route-a-app-shared-memory-review: rerun + probes + fallback mutant workflow app-links-whole-app-review.yml; unit mutant redone (give_back's whole check: test fails); rows recomputed: carried.py agrees with the table; no port: note in any rubbish visit (port rubbish never reached the app); next: read the run's rows, findings, fix rows
2026-12-27 20:45 UTC: 2026-12-27 21:00 UTC: claimed; review branch claude/route-a-app-shared-memory-review at bdd11dd8e; code read (carrier, MainActivity, Lab); found by source: Carrier.onMessage reads message.data unguarded on a session port, androidx.webkit getData throws IllegalStateException for a buffer: probe to run; next: review workflow copy on this branch running the protocol + a session-port rubbish probe
2026-12-27 20:43 UTC: claimed. Next: the brief.

## Result
