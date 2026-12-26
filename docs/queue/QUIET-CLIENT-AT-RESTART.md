state: done
started: 2026-12-26 11:16 UTC
heartbeat: 2026-12-26 12:38 UTC
by: URDsGgjK
outputs: claude/under-page-whole-restart-unheard, 23b6ad798, PR 956

## Resume

2026-12-26 12:16 UTC: both runs without the keep-alive pushed (51940082385, 51941319830): restarted-gap close lost 2 of 6 rounds, both held 30 s; killed-gap held 30 s in 3 of 6, reset 1.4-2.0 s after the new server in 2, within 1 s in 1. CI 51943963515 (keep-alive 459664837) queued. Next: its rows, Results, design line, owner's paragraph, line doc, PR 956 body
2026-12-26 11:54 UTC: keep-alive applied 459664837 (its test passes, its mutant fails locally); the arms rerun on it after CI 51941319830; next: fetch both runs, Results, design line, owner's paragraph, line doc
2026-12-26 11:50 UTC: CI 51940082385 rows pushed: restarted-gap close lost and held 30 s in round 1 (no packet at the new server), killed-gap held 30 s in round 2; decision Yes. CI 51941319830 (fa1216734, same arms) running. Next: apply keep-alive.patch, push (runs the arms with it), write Results
2026-12-26 11:29 UTC: 719339d7f arm pushed, CI 51940082385 running; 0a? endedBy from the client's reason pushed (a second run follows on it); gate in this container stops at prerequisites (wasm-pack missing), CI's gate on PR 956 is read; next: fetch the runs' artifacts, verdict.py over the rows, Results
2026-12-26 11:18 UTC: protocol 484a3097a pushed; arm restarted-gap pushed (workflow under-page-whole-restart-unheard runs on it); next: wait the CI run, fetch its artifact into docs/transport/evidence/server-restart/android-<run>-<commit>/, write Results
2026-12-26 11:16 UTC: claimed. Next: the brief.

## Result

Done. Decision: yes. Without a keep-alive, a SIGTERM restart whose close is lost leaves the view's fill waiting about 30 s, 2 of 2 such rounds. The new server got no packet in either.
SIGKILL with a 2 s gap also held 30 s in 3 of 6, so the earlier 3 of 3 is corrected in place. 5 of 12 rounds held in all (CI 51940082385, 51941319830).
keep-alive.patch is applied (`459664837`): quinn's keep_alive_interval, 1 s, on the native client. With it, 6 of 6 rounds ended at the close or within 0.5 s of the new server, the fill whole within 3.7 s (CI 51943963515).
Protocol pre-registered at `484a3097a`. Fixture: the release's page `851d5130c` over the native client, Android 36 emulator, one standard Linux runner, loopback servers, dbts_a1's 56-frame AV1 view. Behaviour only, no phone time. Each case had few rounds (lost closes: 2 without, 2 with).
Price: 73 B per interval (measured bytes), and a view's session stays open while the view is (today it ends 30 s after the fill). The phone's radio wakes once each interval (theory). 5 s and 10 s are priced in the page.
Page: docs/transport/evidence/server-restart.md §Results: a SIGTERM restart with a gap. The transport design's rule and decision line, the line doc, and PR 956's body are updated. verdict.py reports endedBy.
Gate: scripts/gate.sh stops at its prerequisites here (no wasm-pack). cargo test --release in client/native is green: the quiet test passes and its mutant fails. CI's gate does not run on a PR into this branch.
Owner: the phone now pings once a second while a view is open, so a restarted server always reaches it. The cost is about 70 bytes a second and a connection kept open. Which interval to keep (1, 5 or 10 s) is your decision.
