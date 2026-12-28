state: done
started: 2026-12-28 02:35 UTC
heartbeat: 2026-12-28 02:43 UTC
by: p1Wa1qwD
outputs: findings on claude/work-ledger; reviewed claude/iphone-scheme-check-stall 0ff7ceecea, PR 1084; fix row SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES-FIX

## Resume

2026-12-28 02:41 UTC: findings pushed (B1 S/W counts, M1, M2, m1-m4) with fix row SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES-FIX and its review; next: gate log, line doc, ledger done
2026-12-28 02:35 UTC: claimed; reading claude/iphone-scheme-check-stall 0ff7ceecea (PR 1084): the protocol at dfd847690f, run 52206518625's rows, recount of slow sessions. Next: findings in docs/queue/SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES-REVIEW/findings.md.
2026-12-28 02:35 UTC: claimed. Next: the brief.

## Result

Done. Not ready to merge: one blocker and two majors, all of them corrections in place. Findings: docs/queue/SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES-REVIEW/findings.md. Reviewed claude/iphone-scheme-check-stall 0ff7ceecea (PR 1084).
Holds: the protocol dfd847690f and the stop change 09b9163989 come before run 52206518625, and nothing else in lab/, server/ or .github/ changed. My own recount of the slow sessions matches the page: 11 of 26 and 4 of 8. The runner-stall chance holds when it is measured only over the time sessions were open (0.30 and 0.38), so P(at least 9 of 11) = 0.0005 stands. The verdict is marked provisional and its scope names the fixtures.
B1: path 8 of 52200230052 and path 6 of 52206518625 are W by the protocol's own 1 s threshold, the same rule that made path 4 W. Path 8's asks were still unwritten 3.27 s later, at the close. Path 6's frame 1 was written 2.66 s after its ask. The correct counts are S in 9, W in 4, cwnd/RTT under 1 MB/s in 2. The page says S in 11. All 4 W cases lie inside the runner's stalls, so the verdict's direction stands.
M1: P(4 of 4) = 0.03 counts one 25 s stall three times. As two stalls it is about 0.14.
M2: the "1 260 asks … up to 4.4 s" sentence flagged by the previous review is still uncorrected.
m1 to m4 (wording) are for the gathering row.
Fix row: SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES-FIX and its review, appended to the queue file.
Fixtures: as the page's, dbts_a1, the iOS 27.2 simulator on one xcode-27 runner, the loopback relay. Behaviour only, no iPhone's time.
Gate: --quick --no-browser --parts lab OK at 0ff7ceecea (its log is in this folder). CI's gate did not run. The line doc is not touched: the branch is not this row's, and the fix row edits it (m2).
For the owner: the earlier conclusion that the test machine pauses, and the server pauses with it, still looks right. But the page sorted a few slow moments into the wrong box by its own rules, overstated one probability, and left a sentence uncorrected. A short fix row corrects these numbers. No server change is needed.
