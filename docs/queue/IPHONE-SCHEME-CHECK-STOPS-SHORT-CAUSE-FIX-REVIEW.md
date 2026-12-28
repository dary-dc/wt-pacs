state: done
started: 2026-12-28 01:51 UTC
heartbeat: 2026-12-28 01:56 UTC
by: x4W5ztLX
outputs: claude/work-ledger 0eca61deb0 (findings, fix rows); reviewed PR 1084 at d88c05ddec, not merged

## Resume

2026-12-28 01:56 UTC: 2026-12-28 01:56 UTC: findings and FIX-2 rows pushed (0eca61deb0). Next: ledger.py done --state done.
2026-12-28 01:51 UTC: claimed. Next: the brief.

## Result

Not ready to merge: one blocker; fix row and review appended (blind, PR 1084 at `d88c05ddec`; `docs/queue/IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX-REVIEW/findings.md`).
Holds, recomputed from the committed rows: B1's ratios 1.036×, 1.139×, 1.194× (run 52192452484); m1 to m3 closed (check_links back to the base's 3); the protocol `e8d1e4ba84` pushed 01:05:10, only the log's file name amended at 01:10:14, run 52200230052 created 01:10:19; 24 of 24 whole; 1 258 `ask written` kept; frames twice 1 to 12 a visit, 1.07× to 1.25× the series; client/ and server/ unchanged, the relay's stamp only, its test passes.
B1: the run's one stall is unread and the page says there was none. Visit 9: the page closed relay session 9 after 3.05 s with no frame and redialled; its path session sent 0.28 MB/s for 3.1 s at cwnd/RTT 1.2 to 6.8 MB/s, 0 lost, samples 1.13 and 1.38 s apart (median 525 ms, outside the page's 259 to 336); `ask written` for frame 6 came 0.51 s after the ask, and none for 7, 8, 9, 15, 17 in 3.3 s. That is outcome S at its edge, n = 1. Theory: frame 6 had already reached the page, and the duplicate ask, ranked above the fill, went ahead of the frame the page was waiting for.
m1: run 52195231955's rows are not committed; they show the duplicates too (22 of 24 visits). m2: the ratio's denominator counts duplicates; name it.
Appended: IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX-2 and its review, no new run; a dated note on SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES's brief.
Gate not run here (the review pushes no branch); CI's gate not run. Line doc unchanged: no output branch.
Fixtures: `dbts_a1`, iOS 27.2 simulator, one `xcode-27` runner (3 cores), loopback relay; behaviour only, no iPhone's time.
In plain words: the follow-up run had one moment where the page again hung up on a connection whose data was still trickling in, and the server's timing log for it was kept. The write-up said no such moment happened, so the one useful case went unread. In that case the server was busy re-sending a picture the page already had. A fix row reads that case and corrects the page. No new run is needed.
