state: done
started: 2026-12-23 21:37 UTC
heartbeat: 2026-12-23 21:43 UTC
by: HCJFWDwy
outputs: findings docs/queue/WS-DEAD-READER-FIX-REVIEW/findings.md at 54e5a2383; ready to merge claude/ws-dead-reader 8f83250c5, PR 779

## Resume

2026-12-23 21:40 UTC: 21:50 test passes; 3 mutants killed (no setsockopt, read-back None, set per accepted socket); next: recompute rows of run 51433431063 from its artifact vs claude/ws-dead-reader-run lab/load-by-transport/rows/fix/
2026-12-23 21:38 UTC: 21:42 source read (v6.12 sock_copy, inet_csk_clone_lock, tcp_timer.c keepalive: probe count ignored when user timeout set); next: test + mutants on claude/ws-dead-reader 8f83250c5 in /tmp/wt-rev, then rows of run 51433431063
2026-12-23 21:37 UTC: claimed. Next: the brief.

## Result

Done, no blocker. ready to merge: claude/ws-dead-reader, 8f83250c5 (PR 779).
Source (Linux v6.12): sock_copy copies the listener's whole tcp_sock into each accepted socket and nothing on the accept path resets icsk_user_timeout, so setting it once on the listener reaches every session; tcp_keepalive_timer ignores the probe count when the user timeout is set, so dropping with_retries(4) changes nothing.
Test passes; 3 mutants killed (setsockopt removed, read-back None, set per accepted socket instead).
Rows recomputed from run 51433431063's artifact (byte-identical to the committed rows; 48 visits, one ubuntu-24.04 runner, clean link, N = 16, 6 rounds, nothing saturated): measured WS vanished 30.73–31.05 s (was: all held at 120 s), WT 30.03–30.20 s; killed, reconnect, idle as §7.1 says. Pre-registered §A4 52349e82d before the run.
M1 (minor): docs/WIRE.md names docs/server/evidence/load-by-transport.md twice, a file not on claude/release-v0, beside only a branch: the link check goes from 3 to 5 unresolved (red before and after). One word each fixes it; for the minors-gathering row. n1: the banner line is untested.
Not run: the full gate (no wasm-pack here).
For the owner: when a reader's network vanished, the WebSocket door kept their seat for about 15 minutes. With this change the kernel drops a peer that stays silent for 30 seconds, and every socket the server accepts carries that setting. It was measured on one cloud machine: all 96 seats came back in about 31 seconds, the same as QUIC, and nothing else changed. One doc pointer needs a commit id before it merges.
