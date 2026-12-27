state: done
started: 2026-12-27 02:16 UTC
heartbeat: 2026-12-27 02:20 UTC
by: uJyEndnz
outputs: docs/queue/RELEASE-NEXT-WHOLE-REVIEW/findings.md, recheck.py; rows FULL-SERVER-FIRST-DIAL-WAITS(-REVIEW) appended; no PR

## Plan
Blind (I wrote none of RELEASE-NEXT-WHOLE; its by: is PQJU2rj4). Read against its brief and §Reviews:
(1) the protocol (91becd76a) is an ancestor of every counted row's commit and older than the first counted row;
(2) the rows are what protocol.md says: arms' commits and controllers off the banners, the seeded order, void rule;
(3) every number in page.md and the Result recomputed from the rows by a script of my own, not summary.py;
(4) the verdict rule applied as written (10 % and 50 ms, 4 of 5 pairs);
(5) ancestry claims checked with git merge-base --is-ancestor; (6) claims inside the fixtures and below the edge;
(7) any arm below its best (build flags, the controller each arm runs).
Ends "ready to merge: branch, commit" or fix rows (blockers only); merges nothing.

## Resume

2026-12-27 02:18 UTC: 02:40 UTC: protocol before counted rows, seeded order, banners, ancestry, all page medians recomputed by /tmp/rv/recompute.py: they hold. Next: findings.md on the ledger and the verdict
2026-12-27 02:16 UTC: claimed. Next: the brief.

## Result

Done. Blind review of RELEASE-NEXT-WHOLE (findings: docs/queue/RELEASE-NEXT-WHOLE-REVIEW/findings.md; own recomputation: recheck.py beside it; rows read at claude/release-next-whole e64156c69).
Checked: protocol 91becd76a (00:34) before the first counted row (00:47); harness commits after it change no read; every round's order equals the seeded shuffle, recomputed in Python; banners bbr/bbr/cubic-restart, 30 each per link; void exactly where relay p99 > 1 ms (1/90 cellular, 9/90 Wi-Fi, 17/18 edge); ancestry of 972, 975, 994, 999, 959 by git merge-base; every summary median, paired difference and pair count recomputes.
Measured, stronger than stated: under PR 959 the page's first picture is later than gather 13's in 25 of 25 cellular pairs across five cells (+71 to +222 ms); on Wi-Fi mixed (13 of 22).
No blocker. Not acted on by the row: a reader turned away by a full server never recovers (29 of 29 visits, all arms): appended FULL-SERVER-FIRST-DIAL-WAITS and its review.
Minors m1-m6 for the gathering row: the first-picture row mixes two reads; bytes range is 1.02-1.19 (one visit 1.21), not 1.18; rows lack each arm's commit; the Wi-Fi open cell is undecided for gather 13 (+106 ms, 3 of 4 pairs) rather than "no loss"; docs/defaults.md says tries 5, code 6; "--congestion bbr takes the cost back" is derived, not run.
Limits: the row's own (one 4-core cloud container, headless Chromium, software WebGL, userspace relay, one synthetic 0.97 MB-a-frame series, host bound below 2 Gbit/s); nothing rerun on a link.
ready to merge: claude/release-next-whole, cd94d98ec.
For the owner, in plain words: the measurement is sound and its numbers check out; its advice stands (take gather 13, take PR 959). The first-picture cost of PR 959 is real on every kind of visit on cellular, not just one. Separately, in every version a reader turned away by a full server stays stuck until they reload; a fix row is queued.
