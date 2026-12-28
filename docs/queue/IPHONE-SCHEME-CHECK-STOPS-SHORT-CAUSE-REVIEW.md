state: done
started: 2026-12-28 00:34 UTC
heartbeat: 2026-12-28 00:39 UTC
by: bEzXuQmE
outputs: claude/work-ledger b5d549c30c (findings, fix rows); reviewed PR 1084 at 94f45a5ed, not merged

## Resume

2026-12-28 00:37 UTC: 2026-12-28 00:50 UTC: read PR 1084 at 94f45a5ed; counts, asks, path, CPU recomputed (scratchpad sess.py, path.py). Found B1 (bytes ratios: path session 8 put in visit 2), B2 (control visit as saturated). Next: findings.md, fix rows, done.
2026-12-28 00:34 UTC: claimed. Next: the brief.

## Result

Not ready to merge: two blockers; fix rows appended (blind, PR 1084 at `94f45a5ed`; `docs/queue/IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-REVIEW/findings.md`).
Holds, recomputed from the committed rows of run 52192452484: protocol `ac7176ed6` before the run's `f63dc6a3f`; 56, 21, 18 of 56, 0 inexact; 182 asks and 17 dials within 8 ms; 0 packets lost, 0 UDP drops.
The cause holds: the relay reads a whole envelope before passing it on (source), 0-frame sessions closed at 6.0-6.5 s with 0.63-1.09 MB of a 1.21 MB frame sent, the same pattern in run 52178820880; RELAY-BYTES-AS-THEY-LAND stands, not held.
B1: path session 8 counted in the wrong visit; bytes sent for each byte kept are 1.14x and 1.19x (control 1.04x), not 1.23x and 1.11x.
B2: "the runner saturates; no product fix" is not shown: the 56-of-56 control ran at the same summed CPU (209-263 %), and the slow sessions sent 0.12-0.17 MB/s against a cwnd/RTT of 1.9-3.5 MB/s, so neither window nor loss limited the sender; the server's write times, which would decide it, were not logged.
Minors m1-m3 (the doubled 6 s wait unnamed; one new unresolved path for check_links, whose step is red on the base too; a cwnd range).
Appended: IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX and its review. Gate not run here (no output branch; comment budget and line-doc size pass on the PR's tree); CI's gate not run. Line doc not changed: the review pushes no branch.
Fixtures: one xcode-27 runner, iOS 27.2 simulator, three visits; behaviour only, no iPhone's time.

In plain words: the reason found for the stalls is right: the test's stand-in for the app's network part holds each picture until it is complete, so the page thinks the line is dead and starts over. But two things in the write-up need fixing: a byte count was added to the wrong visit, and the claim that the slow data is only the busy test machine's fault is not proven, since the visit that worked was just as busy. A follow-up row checks where the server's data slows down.
