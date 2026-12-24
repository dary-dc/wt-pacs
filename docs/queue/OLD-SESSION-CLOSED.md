state: done
started: 2026-12-24 05:25 UTC
heartbeat: 2026-12-24 06:18 UTC
by: hyJUrrPc
outputs: claude/old-session-closed afb5c5a1d, PR 813

## Resume

2026-12-24 06:01 UTC: run 51518379978's two compose jobs in their visits; next: read artifacts, results into the evidence page, design.md rule, line doc, draft PR
2026-12-24 05:42 UTC: gate native,lab green at ad78896b7 (product part: wasm-pack missing in container, not installed); run 51518379978 in flight; next: read artifacts old-connection-{measured,closed}, results into docs/native/evidence/old-connection-after-change.md, design.md rule, line doc, draft PR
2026-12-24 05:31 UTC: c42397579 page pre-registered; ad78896b7 Session closes on drop + test (mutated), run 51518379978 (change-old-connection.yml, measured and closed trees) in flight; next: gate, read artifacts old-connection-{measured,closed} with connections.jsonl, write results into docs/native/evidence/old-connection-after-change.md, draft PR into claude/release-v0
2026-12-24 05:25 UTC: claimed. Next: the brief.

## Result

Done: draft PR 813 (`claude/old-session-closed` into `claude/release-v0`), commit at the PR's tip. `Session` now closes its connection when dropped (`client/native/src/transport.rs`). The three trials' loops are unchanged.
Cause confirmed by the server's per-connection log, run 51518379978 at ad78896b7 (page pre-registered at c42397579). In the measured tree (91cd4ac4e) all three connections of a change visit were still being sent frames when the app stopped. Bytes sent ÷ the twin's went from 1.44/1.59/1.80 to 1.012/1.014/1.014 (at most 1.06 was asked). Datagram counts agree to 0.02. Fill change ÷ twin went from 167–209 s ÷ 118 s to 120 s ÷ 118 s, interleaved on one runner.
Test `a_dropped_session_closes_its_connection` was mutated (drop removed: fails). Gate `--parts native,lab` green. Not run: the product part (no wasm-pack in this container) and the gate in CI (gate.yml does not run on this branch).
Fixtures: dbts_a1 (56 frames, 12-bit HTJ2K), one x86_64 Android 16 emulator on a GitHub runner, both networks on one host NAT, a rate-only bucket. Behaviour only, no phone timings.
Limit: the planned tcpdump capture kept 0 packets, so no per-phase byte split. The server's session log stands in (datagrams, frames, when each connection ended).
Corrects PR 806's reading: the Wi-Fi connection was not dead at Wi-Fi loss. It carried on via cellular as the same connection.
Idle re-dial every 30 s (plain twins): not wanted. IDLE-SESSION-REDIAL and its review were appended.
For the owner, in plain words: after a network switch the app opened a new connection but never hung up the old one. The server kept sending both, 40–80% extra. It now hangs up, and the extra is about 1%.
