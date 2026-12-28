state: done
started: 2026-12-28 03:03 UTC
heartbeat: 2026-12-28 03:09 UTC
by: 8GrNZXaX
outputs: findings on claude/work-ledger 23c42e09b1; reviewed claude/iphone-scheme-check-stall dcc6b77b79, PR 1084

## Resume

2026-12-28 03:04 UTC: B1, M1, M2 recomputed from the rows at 1d19f94763: all three closed; next: findings file, gate --quick --no-browser --parts lab, done.
2026-12-28 03:03 UTC: claimed. Next: the brief.

## Result

Done. ready to merge: claude/iphone-scheme-check-stall, dcc6b77b79 (PR 1084), for this fix (B1, M1, M2); not merged. The probe commits 253844e2ab, bdca38b44d on that branch go by their own review. Findings: docs/queue/SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES-FIX-REVIEW/findings.md.
Nothing else changed: the fix is 1d19f94763 (strike-and-date corrections on the page only) and a line-doc pair with a nil net diff.
B1 closed: relay session 9's asks for 7, 8, 9, 15, 17 were not written in the 2.93 to 3.27 s to its close (8, 9, 15, 17 only at 420.56, after session 10 asked for them); session 7's frame 1 was written 2.66 s after its ask, before its close, with no other session open. S in 9, W in 4, cwnd/RTT under 1 MB/s in 2 (paths 1 and 14), recomputed by slow_sessions_logs.py. All 4 W windows overlap ps gaps of 9 to 27 s. The ledger's earlier Result is corrected too.
M1 closed: P(4 of 4) 0.03 struck, two stalls P about 0.14 to 0.17, no evidence on its own; P(at least 9 of 11) 0.0005 stands.
M2 closed: my own matcher gives 1 263 asks, 1 260 within 5 s, median 0.29 s, 445 over 0.5 s, max 4.42 s, unmatched 45.3, 5.71, 5.17 s. That matches the page.
Verdict direction kept (provisional: the runner stalls and the server stalls with it; no server fix due).
Minor n1 (line 237 wording) is for the gathering row, along with the earlier m1 to m4.
Fixtures: dbts_a1, iOS 27.2 simulator, one xcode-27 runner, loopback relay; behaviour only, no iPhone's time.
Gate --quick --no-browser --parts lab OK at dcc6b77b79 (pydicom/FFmpeg and netem tests skipped). CI's gate did not run.
For the owner: the corrections the last review asked for are now right. I recounted each one from the raw logs and got the same numbers. The conclusion is unchanged: the slow moments come when the test machine itself freezes, so the server needs no change for now.
