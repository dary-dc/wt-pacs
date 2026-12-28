state: done
started: 2026-12-28 02:43 UTC
heartbeat: 2026-12-28 02:51 UTC
by: wh5fTg3Q
outputs: claude/iphone-scheme-check-stall 1d19f94763, dcc6b77b79 (PR 1084)

## Resume

2026-12-28 02:47 UTC: Page corrected at 1d19f94763 (B1, M1, M2). Gate --quick --no-browser --parts lab running. Next: SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES.md Result corrected in place on the ledger, docs/lines/app.md, gate log, done.
2026-12-28 02:44 UTC: B1, M1, M2 recomputed from the committed rows (slow_sessions_logs.py, slow_sessions_runner.py, an asks matcher): all three reproduce. Next: correct docs/app/evidence/scheme-check-stops-short.md in place on claude/iphone-scheme-check-stall, gate --quick --no-browser, push, status-file Result.
2026-12-28 02:43 UTC: claimed. Next: the brief.

## Result

Done. B1, M1, M2 of the write-times review corrected in place (struck and dated) in docs/app/evidence/scheme-check-stops-short.md on claude/iphone-scheme-check-stall at 1d19f94763 (PR 1084); no new run, no code.
B1: by the protocol's own W (written over 1 s after the ask), path 8 of 52200230052 (asks 7, 8, 9, 15, 17 unwritten 2.9 to 3.3 s to the close) and path 6 of 52206518625 (frame 1 written 2.66 s after its ask) are W. The 15 slow sessions: S in 9, W in 4, cwnd/RTT under 1 MB/s in 2 (was S 11, W 2). Corrected in the results, visit 9's reading, both verdicts and SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES.md's Result. All 4 W windows lie inside a ps gap over 8 s, so the verdict's direction stands (provisional).
M1: 52206518625's paths 4 to 6 share one 25 s ps gap: two stalls, P about 0.14 to 0.17 (derived), no evidence on its own; P(at least 9 of 11) 0.0005 stands.
M2: 1 263 asks, 1 260 matched within 5 s (median 0.29 s, 445 over 0.5 s, up to 4.42 s); the 3 unmatched waited 5.17, 5.71 and 45.3 s; matched by frame across sessions (the server's log names no session).
Checked: each count recomputed from the committed rows with slow_sessions_logs.py, slow_sessions_runner.py and an asks matcher, quoted in the commit.
Fixtures: dbts_a1, iOS 27.2 simulator, one xcode-27 runner (3 cores), loopback relay; behaviour only, no iPhone's time.
Gate --quick --no-browser --parts lab OK (two lab tests skipped: pydicom/FFmpeg, netem). CI's gate did not run (PR 1084's base is not claude/release-v0). Merged in a scratch tree onto claude/iphone-named-buffer-link: no conflict, line docs within size; a line-doc date change conflicted there and was taken back (dcc6b77b79). Minors m1 to m4 left for the gathering row.
For the owner: the earlier write-up miscounted how often the server itself wrote late, by its own rule. The corrected count has 4 of 15 slow cases as late writes instead of 2, but every late write still fell inside moments when the test machine itself froze. So the conclusion is the same: no server change is due yet, pending the finer timer.
