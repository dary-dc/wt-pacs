state: started
started: 2026-12-31 22:48 UTC
heartbeat: 2026-12-31 23:15 UTC
by: r6V2tRux
outputs: (none yet)

## Resume

2026-12-31 23:15 UTC: Raw pushed (ledger 482371f954, docs/queue/LIST-STREAM-EACH-SLOWER-CAUSE/raw). Found: slow stop iff the relay's 170-packet down queue drops packets in the stop frame's last 300 ms (15/17 vs 0/31); the overflow comes at the restart burst after the 4 s idle, S 20/21 visits, L 4/21; S's client sends 1.3-3.4x more ~30 B up packets then. Next: BURST c725 begins (running), page.md, fix row for the restart burst, done
2026-12-31 23:04 UTC: Run 1 (FLICK r40 3 %, rounds 0-5, D/DS alternated, diagnostic begin log): same frame in hand both arms; DS overflows the relay's down queue at frame 15's restart from idle 5/6, D 0/6. Run 2 next: rounds 6-11 with the relay logging each up datagram (uncommitted diagnostic), to tell whose timing bunches. Raw under target/cause/ (to be pushed)
2026-12-31 22:52 UTC: Rows read: r40 S visits overflow the relay's 170-packet down queue just after the gesture (11/13 S, 1/13 L); BURST c725 lates are the frame begun before the stop's list (timing). Next: one visit per arm FLICK r40 3 % round 0 with a diagnostic 'frame begun' debug line (uncommitted, server/src/transport/link.rs) and the relay queue log kept, under target/cause/
2026-12-31 22:49 UTC: Reading the 305 rows of lab/want-message/rows/stream-each.jsonl (claude/list-a-stream-each 07213739a6): r40 slower S visits coincide with the relay's down-queue overflow (path.lost, relayTally overflowed); next: BURST c725, then build the rig and one visit with frame begins logged
2026-12-31 22:48 UTC: claimed. Next: the brief.

## Result
