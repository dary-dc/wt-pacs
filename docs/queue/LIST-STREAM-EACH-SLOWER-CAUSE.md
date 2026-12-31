state: done
started: 2026-12-31 22:48 UTC
heartbeat: 2026-12-31 23:21 UTC
by: r6V2tRux
outputs: ledger ead627c991 docs/queue/LIST-STREAM-EACH-SLOWER-CAUSE/page.md; claude/list-a-stream-each db1d19e8f5 (line doc); no PR (no fix)

## Resume

2026-12-31 23:15 UTC: Raw pushed (ledger 482371f954, docs/queue/LIST-STREAM-EACH-SLOWER-CAUSE/raw). Found: slow stop iff the relay's 170-packet down queue drops packets in the stop frame's last 300 ms (15/17 vs 0/31); the overflow comes at the restart burst after the 4 s idle, S 20/21 visits, L 4/21; S's client sends 1.3-3.4x more ~30 B up packets then. Next: BURST c725 begins (running), page.md, fix row for the restart burst, done
2026-12-31 23:04 UTC: Run 1 (FLICK r40 3 %, rounds 0-5, D/DS alternated, diagnostic begin log): same frame in hand both arms; DS overflows the relay's down queue at frame 15's restart from idle 5/6, D 0/6. Run 2 next: rounds 6-11 with the relay logging each up datagram (uncommitted diagnostic), to tell whose timing bunches. Raw under target/cause/ (to be pushed)
2026-12-31 22:52 UTC: Rows read: r40 S visits overflow the relay's 170-packet down queue just after the gesture (11/13 S, 1/13 L); BURST c725 lates are the frame begun before the stop's list (timing). Next: one visit per arm FLICK r40 3 % round 0 with a diagnostic 'frame begun' debug line (uncommitted, server/src/transport/link.rs) and the relay queue log kept, under target/cause/
2026-12-31 22:49 UTC: Reading the 305 rows of lab/want-message/rows/stream-each.jsonl (claude/list-a-stream-each 07213739a6): r40 slower S visits coincide with the relay's down-queue overflow (path.lost, relayTally overflowed); next: BURST c725, then build the rig and one visit with frame begins logged
2026-12-31 22:48 UTC: claimed. Next: the brief.

## Result

Cause read and shown on one visit; no fix on the carrier. Page: `docs/queue/LIST-STREAM-EACH-SLOWER-CAUSE/page.md` (ledger `ead627c991`), raw rows and logs beside it; 32 new visits (FLICK r40 3 % rounds 0-11 D/DS alternated, BURST c725 3 % 4 rounds), one 4-core container, relay, headless Chromium, `bbr-bound`; two uncommitted diagnostics (`diagnostic.patch`).
* r40 (measured, 21 visits a arm): the first flight after the ~4 s idle before the flick fills the relay's 170-packet down queue to within 2-23 packets with one stream (L) and over it: L 5/21, S 21/21. A stop was late (80-270 ms) in 15 of the 17 visits with a drop in the stop frame's last 300 ms and in none of the 25 without (L 3/21 late, S 12/21). Same frame in hand and same begin in both arms; S's lists read on time. Why S tips the queue is not explained (same bytes, cwnd/srtt and 2 ms bunching; S's client sends 1.3-3.4x more 29-42 B up datagrams then).
* One visit, round 8: L 1519 ms, no drop; S 1771 ms, 94 drops after the restart, 39 in frame 24's tail.
* BURST c725 (read): chance in the frame in hand: the stop waits a frame when the server begins another 0.3-45 ms before the last list is read; both arms (pooled L 4/12, S 7/12, p ≈ 0.21).
* Appended (the standing rule): RESTART-AFTER-IDLE-FIX and its review, for the server's flight after an idle.
Line doc: `claude/list-a-stream-each` `db1d19e8f5`. Limits: a relay, no phone, loss up 3 %, two links.
For the owner: the stream for each list is not at fault; the cost is the server overfilling a 20 Mbit/s link's buffer after a pause, which one stream also pays when it overflows.
