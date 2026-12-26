state: started
started: 2026-12-26 12:10 UTC
heartbeat: 2026-12-26 14:12 UTC
by: oqEeAfMW
outputs: claude/ios-shell-server-lost 82a5268fb, PR 989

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
