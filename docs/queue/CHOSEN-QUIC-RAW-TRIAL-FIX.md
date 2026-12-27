state: done
started: 2026-12-27 00:49 UTC
heartbeat: 2026-12-27 01:24 UTC
by: d2WSDV2P
outputs: claude/chosen-quic-raw 0743bcf1b, PR 1018

## Resume

2026-12-27 01:22 UTC: 2026-12-27 01:45 UTC: run 52034328880 iOS: NetworkConnection arms 56/56 exact in 6/6 fill and asks, control on stream 0, server streams 3..223 via inboundStreams; wrong pin refused 3/3 (server error 46); group arms 0/56 as before. Rows at 3952335d7. Next: rewrite the iOS verdict and server change 1 in place (as disk-access §2), line doc, PR body, done.
2026-12-27 01:04 UTC: 2026-12-27 01:12 UTC: run 52034328880: the iOS app with ios/Connection.swift compiled; its visits running. m1, m2 in the page (pushed). Next: wait, download chosen-quic-raw-ios, raw rows, Results.
2026-12-27 00:53 UTC: 2026-12-27 00:54 UTC: protocol amended 0e57a415e (pushed before the run); code 72188be6a (ios/Connection.swift, NetworkConnection arms; mutants per visit); run 52034328880 in progress. Next: wait (gh api repos/dary-dc/wt-pacs/actions/runs/52034328880/jobs), fix compile errors if any, download chosen-quic-raw-ios to docs/app/evidence/chosen-quic-raw/run-<id>-ios, verdict, rewrite page, m1, m2, line doc, PR 1018 body.
2026-12-27 00:49 UTC: claimed. Next: the brief.

## Result

Done 2026-12-27: B1, m1, m2 closed on `claude/chosen-quic-raw` 0743bcf1b, PR 1018 updated (not merged). The protocol was amended in a dated section and pushed before the run (0e57a415e). The code is 72188be6a, the rows 3952335d7.
B1 (*measured*, run 52034328880, iOS 26.5 simulator, Xcode 26.6): three arms on iOS 26's `NetworkConnection` (`ios/Connection.swift`), with the same pin check through `certificateValidator`, run in seeded order beside the group's arms. The first `openStream` is stream 0. In 6 of 6 connection-fill and connection-asks visits, 56 of 56 frames arrived exact through `inboundStreams` on server streams 3..223. connection-wrong-cert was refused 3 of 3, and the server logged "error 46" 6 times for the 6 wrong-cert visits of both APIs. The group arms still got 0 of 56. The prediction held.
The iOS verdict and server change 1 are corrected in place, with a Corrected table as in disk-access §2: viable from iOS 26 with the server unchanged. The server change is needed only for the older API or iPhones before iOS 26.
Android rerun 3 in the same run gave the same result: 56 of 56 exact, both wrong-cert arms refused, the move carried.
m1: the iOS counts name all runs (now 26 group fill and asks visits, 13 wrong-cert). m2: one clause says the earlier iOS mutants failed for missing frames. `mutants.sh` now reads the altered visit's own line, and in this run that line went from ok to not ok for both mutants on both systems.
Checked: `verdict.py` rerun here on the committed rows against the run's series (SHA-256 7ef50903a859f644…). A scratch `--no-ff` merge onto `claude/app-docs-gather` is clean, and the line docs are within 12 288 bytes (app.md 12 267).
Gate: stops at prerequisites (no WASM client build in this container), log at docs/queue/CHOSEN-QUIC-RAW-TRIAL-FIX/gate.log. The comment budget passes. CI's gate did not run because the PR is not into claude/release-v0.
Fixtures: dbts_a1 (56 frames), loopback, one simulator runtime. NetworkConnection was not checked on iOS 26.0–26.4 or on a device. Behaviour only.
In plain words: Apple's newer QUIC interface on the iPhone carries our series exactly and refuses the wrong certificate, without any server change. The earlier "not viable" was down to the older interface.
Owner: whether `--raw-quic` becomes a shipped path for phones, now with iOS 26 as its floor on the iPhone.
