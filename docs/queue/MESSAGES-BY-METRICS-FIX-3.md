state: done
started: 2026-12-25 00:13 UTC
heartbeat: 2026-12-25 00:14 UTC
by: EgR9uYcU
outputs: claude/messages-by-metrics, d9b23a625, PR 826

## Resume

2026-12-25 00:14 UTC: 2e925db70 page fixed (B1, n1-n4); next: line doc transport.md, scratch merge on claude/ideal-protocol, line-doc size step, done
2026-12-25 00:13 UTC: claimed. Next: the brief.

## Result

`docs/design/protocol-metrics.md` corrected in place on `claude/messages-by-metrics` at `d9b23a625` (PR 826 into `claude/ideal-protocol`), not merged. Nothing run, no product code.
B1: §6's page loop now sends the want (at most one an animation frame) on fail, stop, timeout, decoder lost or cache let go when the frame is still wanted, as today's `fail` (`serveWant`) and `again` (`bytesAgain`) ask at once in `downloader.js` (read); the after-a-want rule then covers the skip that follows (theory). §3.1's third bullet and the plain words follow.
n1: the re-send rule fires only for a skip: a named frame not begun to land while one after it in the order has, or while no byte has landed for a round trip + 25 ms (theory); the plain timer's 35 to 40 wants behind 8 lost frames at r150 derived; one extra want from bytes already in the network named.
n2: "of A, A+ and C+" (C has 3 and 5 steps over 3 s, summary.py). n3: calibration one visit a window; A's row is 27.1 s (27 076 ms, recomputed), the 26.9 s quoted before was an r40 row, corrected in §3.2 and the advocate's line. n4: the slowest-step line in §6 is the trial's bar, not a prediction.
Checked: scratch merge onto `claude/ideal-protocol` clean, every line doc within 12 288 B (transport.md 12 287), comment budget passes. Gate not run (docs only).
For the owner: the proposed list design had a gap: when the page threw away an image and needed it again while the reader was still, it sent nothing and after 3 s would switch to the slower WebSocket. Now the page asks again at once, as today's code does, and asks once more only if that image is the one being skipped, so it no longer sends dozens of needless repeats while images merely wait their turn.
