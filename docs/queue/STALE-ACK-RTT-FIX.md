state: done
started: 2026-12-26 15:38 UTC
heartbeat: 2026-12-26 16:47 UTC
by: E5Maj1eL
outputs: claude/stale-ack-rtt, 453d084cb, PR 998

## Resume

2026-12-26 16:27 UTC: 2026-12-26 16:27 UTC: §4, design.md row, transport.md line pushed at 453d084cb; PR 998 body updated. Next: CI gate on PR 998 at this commit, then ledger done
2026-12-26 16:25 UTC: 2026-12-26 16:25 UTC: silent rows committed; 7 of 24 failed by the idle timeout with no packet after the restore (QUIET-WIFI-SWITCH-CLIENT-REDIAL's defect); the two moved tries: patched -2.8, -3.8 s. Next: §4 of held-ack-rtt.md, design.md row, transport.md line doc, ledger done
2026-12-26 16:20 UTC: 2026-12-26 16:20 UTC: both rows committed (move patched-unpatched -425 ms median, patched move-reconnect -59 ms; 8 held ACKs dropped, all 4.99-5.03 s). silent job still running. Next: download held-ack-rtt-silent, commit rows, §4, design.md, transport.md
2026-12-26 16:16 UTC: 2026-12-26 16:16 UTC: 8112b7fb7 (link form fix); CI gate on PR 998 native/lab/deploy green, product running; run 51970457378 tries running. Next: download, rounds.py read, §4, design.md, transport.md
2026-12-26 15:56 UTC: 2026-12-26 15:56 UTC: run 51970457378's tries running on both jobs. Next: download it into docs/transport/evidence/held-ack-rtt/, rounds.py read, §4, design.md, transport.md; CI gate on PR 998
2026-12-26 15:52 UTC: 2026-12-26 15:52 UTC: draft PR 998 open into claude/release-v0; container gate stops at its prerequisite (client/transport/wasm/pkg not built; no wasm-pack here), server tests 196 pass; run 51970457378 building. Next: download it, rounds.py read, §4 of held-ack-rtt.md, design.md line, transport.md line doc, CI gate on PR 998
2026-12-26 15:47 UTC: 2026-12-26 15:47 UTC: protocol pushed 6e45426a6; run 51970457378 (held-ack-rtt.yml at fe17ea915, jobs both+silent) in progress. Next: gh run download 51970457378 into docs/transport/evidence/held-ack-rtt/, rounds.py read, §4 results, then gate, draft PR into claude/release-v0, line doc transport.md
2026-12-26 15:43 UTC: 2026-12-26 15:43 UTC: 7a475e62b on claude/stale-ack-rtt: patch held-ack-no-rtt + 2 server tests (mutants killed: no condition 219 ms vs 1.7 ms; always-drop and reversed fail the late-ACK test). Next: pre-register docs/transport/evidence/held-ack-rtt.md, then a CI workflow on this branch running move-after-an-outage's emulator both+silent, patched vs unpatched interleaved
2026-12-26 15:38 UTC: claimed. Next: the brief.

## Result

Done. `patches/quinn-proto-0.11.19-held-ack-no-rtt.patch` (the set's fourth): no RTT sample in the Data space when the peer's reported ACK delay exceeds the current PTO, which already holds its max_ack_delay; one condition in `on_ack_received`, a departure from RFC 9002 §5.3's guidance, not a MUST (`docs/transport/evidence/held-ack-rtt.md` §1).
Unit tests (server.rs, loopback): held ACK 219 ms unpatched vs 1.7 ms; late ACKs in the network still raise it (79 ms); three mutants each fail a test.
Run 51970457378 (protocol pushed at 6e45426a6 before it), emulator, one NAT, unpatched (2c2fc1849) and patched servers interleaved by seed, 6 rounds a kind, fill:
both: patched move − reconnect −59 ms (unpatched +370); move patched − unpatched −425 ms, 6 of 6; reconnect ties (−11 ms). 8 samples dropped, all 4.99–5.03 s.
silent: the two rounds that moved, patched 2.8 and 3.8 s shorter (the unpatched estimate 1.5 s, 14.5 kB in 0.5 s); 2 samples dropped (11.95, 12.89 s). 7 of 24 tries failed on both servers by the idle timeout with no packet after the drop: QUIET-WIFI-SWITCH-CLIENT-REDIAL's defect, already its row; nothing new to do.
No dropped sample was the path's in this rig; a peer whose own hold repeats above a PTO is not in it (for the review).
Gate: the container's gate stops at its prerequisite (the transport WASM not built; no wasm-pack); server tests pass (196); CI's gate on PR 998 green at 453d084cb.
Outputs: claude/stale-ack-rtt, PR 998 (draft into claude/release-v0); design.md's Decided row; docs/lines/transport.md.
For the owner, in plain words: after an outage, the phone's first acknowledgement can be for data sent before it, and the network library took the outage as the network's delay and crawled. The fix ignores an acknowledgement the phone itself says it held longer than the retransmission timer. On the emulator the moving connection went from half a second slower than a fresh one to as fast after both networks dropped, and 3–4 s faster after a silent Wi-Fi. A review is next.
