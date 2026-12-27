state: done
started: 2026-12-27 01:27 UTC
heartbeat: 2026-12-27 01:30 UTC
by: wbHxTJs8
outputs: review of claude/chosen-quic-raw 0743bcf1b0, PR 1018; findings a6a70e74e0

## Resume

2026-12-27 01:30 UTC: 2026-12-27 01:29 UTC: read: amendment 0e57a415e in run 52034328880's head; rows = artifact; recount 56/56 x6, wrong-cert refused, server error 46 per wrong-cert visit; verdict/mutants rerun same. Next: gate --quick on scratch merge onto app-docs-gather, findings.md, done.
2026-12-27 01:27 UTC: claimed. Next: the brief.

## Result

Done 2026-12-27: no blocker. Ready to merge: claude/chosen-quic-raw, 0743bcf1b0 (PR 1018 into claude/app-docs-gather; not merged, as the row says). Findings: docs/queue/CHOSEN-QUIC-RAW-TRIAL-FIX-REVIEW/findings.md.
Read: the amendment 0e57a415e is in run 52034328880's head commit, and that run is the only one after it. The committed rows are byte-equal to the run's artifacts.
Measured (recomputed from the artifact against the served dbts_a1, SHA-256 7ef50903a859f644…): on iOS, connection-fill and connection-asks got 56/56 exact in 6 of 6 visits, and connection-wrong-cert was refused in 3 of 3. The server logged "error 46" once at each wrong-cert visit of both APIs, laid against order.txt. The group arms got 0/56, as before. Android got 56/56 and the move carried.
The control stream on stream 0 is the app's record. The server's log names no stream id. Its one accept_bi read the asks in those 6 sessions only (derived).
The iOS verdict and server change 1 match the rows, and the earlier claim is corrected in place. The first review's m1 and m2 are done.
verdict.py and mutants.sh were rerun and give the same lines. Two extra mutants (a wrong-pin session opened, a frame dropped) each fail the verdict.
Minors, wording only, for the row that gathers minors: m1 says the stream id is the client's record; m2 labels "iPhones before iOS 26" as derived (the older API was run on iOS 26.5 only).
Gate: a scratch --no-ff merge onto app-docs-gather 863b412e62 is clean and the line docs are within size. gate --quick stops at prerequisites (no WASM build here). CI did not run (the PR is not into release-v0). The line doc was not touched, so the reviewed commit stays the one to merge.
Fixtures: dbts_a1, loopback, one iOS 26.5 simulator, one Android image. Behaviour only.
In plain words: the fix holds up. Apple's newer iPhone QUIC interface really did carry every frame exactly and refuse the wrong certificate, with no server change, on the simulator.
Owner: whether --raw-quic becomes a shipped phone path, with iOS 26 as the iPhone floor.
