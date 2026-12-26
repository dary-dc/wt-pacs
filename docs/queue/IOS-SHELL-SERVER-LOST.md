state: done
started: 2026-12-26 12:10 UTC
heartbeat: 2026-12-26 14:24 UTC
by: oqEeAfMW
outputs: claude/ios-shell-server-lost 377cef9ac, PR 989

## Resume

2026-12-26 14:12 UTC: line doc pushed; CI run 51957011027 at 82a5268fb: relay-falls-to-tcp green, ios running; next: its rows to docs/native/evidence/viewer-without-socket/ios-51957011027-82a5268fb/, table's third line, done
2026-12-26 13:53 UTC: evidence §The server lost pushed; RELAY-MISS-REMEMBERED appended (ledger 2301f9778); CI run 51957011027 at 82a5268fb running; next: its rows, the table's third line, app.md line doc, done
2026-12-26 13:51 UTC: fix 82a5268fb: serve.sh always --websocket; serve_checks.sh fails on parent (frames 0), passes on fix (8 of 8 over TCP), mutant without the drop fails; CI run 51957011027 (relay-falls-to-tcp + ios ROUNDS=3) running; next: its artifact to docs/native/evidence/viewer-without-socket/ios-51957011027-82a5268fb/, evidence section, line doc app.md, relay-design row appended, done
2026-12-26 13:46 UTC: cause found in run 51949416540 (rows at HEAD): server alive, relay's one 1s QUIC miss (lib.rs udp_dropped, sticky per network) sends every later session to TCP, and serve.sh's server has no --websocket outside LINK=fallback; next: serve.sh always --websocket, lab/viewer-shell/serve_checks.sh (UDP dropped, fill through relay) failing on parent, macOS ROUNDS=3 rerun
2026-12-26 13:42 UTC: run 51949416540 (ROUNDS=3) still in its ios job at 13:42 (timeout 120 min); next: its artifact, served.log/server.out, the evidence section
2026-12-26 13:23 UTC: run 51949416540 (ROUNDS=3) still in its ios job at 13:23; next: its artifact, served.log/server.out, the evidence section
2026-12-26 13:03 UTC: run 51949416540 (ROUNDS=3, edb10b233) in its ios job; next: its artifact to docs/native/evidence/viewer-without-socket/ios-51949416540-edb10b233/, read served.log/server.out, write the evidence section
2026-12-26 12:43 UTC: run 51945886097 (ROUNDS=1) did not meet the loss: server alive after every visit, 4 checks 56/56 exact, rows at 5b on branch; edb10b233 ROUNDS=3, run 51949416540 running; next: its artifact to docs/native/evidence/viewer-without-socket/ios-51949416540-edb10b233/, read served.log/server.out, write the evidence section
2026-12-26 12:23 UTC: CI run 51945886097 running (series then ios); gate here stops at prerequisites: no wasm-pack, not installed by rule; next: read the run's artifact ios-shell-server-lost
2026-12-26 12:12 UTC: draft PR 989 into claude/app-client-without-webtransport; CI run 51945886097 running, gate running locally; next: download artifact ios-shell-server-lost of run 51945886097, read host/served.log and server.out
2026-12-26 12:11 UTC: 2ca409ece pushed: run.sh logs served state per visit, workflow ios-shell-server-lost keeps server.out; next: read its CI run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/ios-shell-server-lost), commit rows to docs/native/evidence/viewer-without-socket/ios-<run>-<sha>/
2026-12-26 12:10 UTC: claimed. Next: the brief.

## Result

Cause named, fixed in the fixture, checked on macOS (*measured*, behaviour only, iOS 18.6 and 26.2 iPhone 16 simulators, Xcode 16.4 on macos-15, dbts_a1 56 frames, LINK=scheme).
(a) run.sh logs the served processes after every visit and keeps server.out: in run 51949416540 (edb10b233, 3 rounds) the series' server stayed alive and bound to UDP 4433 throughout; it did not exit or stop answering.
The cause: one relay handshake took over 1 s on the loaded host (the session before had rtt_us=4075210); lab/loopback-relay remembers network 0 as dropping UDP for good, so sessions 9 to 4 860 went to TCP, and serve.sh gave the server its WebSocket only for LINK=fallback: Connection refused. Run 51945886097 (1 round) met no miss.
(b) Fix 82a5268fb: serve.sh starts the server with --websocket on every link (removes the per-link flag set). serve_checks.sh (UDP dropped, fill through the relay) gives 0 frames on the parent, 8 of 8 on the fix, fails with the drop removed; green in CI's Linux job.
Checked: run 51957011027 at 82a5268fb, 3 rounds: the miss came again, the WebSocket carried the 16 sessions after it; 12 of 12 check visits 56 of 56 exact, returns 6 of 6. 18.6's second visit read nothing from the cache, as on 12-23.
(c) Not a product defect of the server. The relay's rule (one miss remembered for the network's life; the browser's client remembers a day and probes back) appended as RELAY-MISS-REMEMBERED and its review.
Evidence: docs/native/evidence/viewer-without-socket.md §The server lost, rows in viewer-without-socket/ios-{51945886097,51949416540,51957011027}-*; earlier claim corrected in place.
scripts/gate.sh: stops at its prerequisites here (no wasm-pack, not installed by rule); CI's gate does not run on a PR into this branch.
In plain words: the server never died; the test stand-in gave up on the fast connection after one slow second and fell back to a door our test setup had left shut. The door is open now, as on the real server, and every picture arrived. Whether the stand-in should keep trying the fast connection is queued.
