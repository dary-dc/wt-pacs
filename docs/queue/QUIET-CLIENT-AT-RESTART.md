state: started
started: 2026-12-26 11:16 UTC
heartbeat: 2026-12-26 12:16 UTC
by: URDsGgjK
outputs: claude/under-page-whole-restart-unheard, PR 956

## Resume

2026-12-26 12:16 UTC: both runs without the keep-alive pushed (51940082385, 51941319830): restarted-gap close lost 2 of 6 rounds, both held 30 s; killed-gap held 30 s in 3 of 6, reset 1.4-2.0 s after the new server in 2, within 1 s in 1. CI 51943963515 (keep-alive 459664837) queued. Next: its rows, Results, design line, owner's paragraph, line doc, PR 956 body
2026-12-26 11:54 UTC: keep-alive applied 459664837 (its test passes, its mutant fails locally); the arms rerun on it after CI 51941319830; next: fetch both runs, Results, design line, owner's paragraph, line doc
2026-12-26 11:50 UTC: CI 51940082385 rows pushed: restarted-gap close lost and held 30 s in round 1 (no packet at the new server), killed-gap held 30 s in round 2; decision Yes. CI 51941319830 (fa1216734, same arms) running. Next: apply keep-alive.patch, push (runs the arms with it), write Results
2026-12-26 11:29 UTC: 719339d7f arm pushed, CI 51940082385 running; 0a? endedBy from the client's reason pushed (a second run follows on it); gate in this container stops at prerequisites (wasm-pack missing), CI's gate on PR 956 is read; next: fetch the runs' artifacts, verdict.py over the rows, Results
2026-12-26 11:18 UTC: protocol 484a3097a pushed; arm restarted-gap pushed (workflow under-page-whole-restart-unheard runs on it); next: wait the CI run, fetch its artifact into docs/transport/evidence/server-restart/android-<run>-<commit>/, write Results
2026-12-26 11:16 UTC: claimed. Next: the brief.

## Result
