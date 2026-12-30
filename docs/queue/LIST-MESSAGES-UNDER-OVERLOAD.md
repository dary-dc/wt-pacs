state: done
started: 2026-12-30 21:37 UTC
heartbeat: 2026-12-30 21:47 UTC
by: g3MaMMvu
outputs: ledger docs/queue/LIST-MESSAGES-UNDER-OVERLOAD/page.md at e5194dfa1c; no branch, no PR

## Resume

2026-12-30 21:45 UTC: Pushed messages.txt, probe.diff (planner: 20 lists waiting -> first two writes from lists 8 and 16; with lists not counted in ASKS_AHEAD and the newest replacing, the newest; 222 lib tests pass). Next: page.md, then done.
2026-12-30 21:40 UTC: Claimed 21:40. Read: page sends one want per list change (downloader.js sendList); server polls at most ASKS_AHEAD=8 messages a decide (planner.rs) so a list backlog over 8 per serve acts on a stale list. Next: tabulate rows (scratchpad up.py over list-losses-traced rows), a cargo test showing the stale list, page.md.
2026-12-30 21:37 UTC: claimed. Next: the brief.

## Result

Done 2026-12-30: `docs/queue/LIST-MESSAGES-UNDER-OVERLOAD/page.md` (with `messages.txt`, `up.py`, `probe.diff`) on the ledger; reading, rows counted, two planner probes; no branch or PR (no model needed).
Counted (kept rows of `claude/list-losses-traced`, dbts_b1 and SMALL, r40/r150/c725): the list sends at most one message a reader's step, two a painted frame; more than today on FLICK (20 vs 10) and TURN-CLOCK (27 vs 9), far fewer on JUMPS (3 vs 16), SMALL (1 vs ~500) and the opening (1 vs 6); at most 1.5 kB a gesture.
Read: a list commits the server to no frame (today's ask commits a disk read and a 2 MB write); measured 1–2 µs of CPU a list on this container.
Fault found (read, probe): `Planner::decide` reads at most ASKS_AHEAD = 8 messages and counts lists among them, so with 20 lists waiting behind a slow serve the next writes came from lists 8 and 16 (frames 35, 75) before the newest (95); derived ~0.84 s a stale 2 MB frame at 20 Mbit/s.
Verdict: no cap on the page (one in flight adds up to a round trip at the jump, 40/150/520–620 ms, and needs a new server message). The one rule: the server reads every waiting message before a write and keeps the newest list (lists not counted in ASKS_AHEAD; a list in hand replaced) — 4 lines in planner.rs, probe then writes 95, 222 lib tests pass. ORDERED-LIST-LIMITS-BUILD builds it; spec §3 text proposed in §5.
Limits: the rig's gestures, relayed links, no uplink loss run, the fault shown at the planner without QUIC or disk.
