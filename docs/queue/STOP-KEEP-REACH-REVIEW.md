state: done
started: 2026-12-22 20:14 UTC
heartbeat: 2026-12-22 20:18 UTC
by: fM9vrvpx
outputs: review of claude/stop-keep-reach c1f4a5123, PR 664; findings f2be1a25a

## Plan

Decided: review `claude/stop-keep-reach` c1f4a5123 (PR 664) blind against STOP-KEEP-REACH's brief and §Reviews.
1. The test: `downloader.test.mjs` run on the branch (passes), with `downloader.js` at the parent c795c2248 (fails), and on
   two mutants of `keepReach()` (groups dropped; reach off by one group) — each must fail.
2. The page: §8's protocol commit 819153f2f is an ancestor of the first counted rows' commit; rows are what §8 says (arms,
   rounds, seeded order, fixtures).
3. The verdict recomputed from `rows.jsonl` by an independent script (medians, slow-mode counts, Fisher), then against §8's rule.
4. Code: nothing outside the brief changed, the simpler form looked for, comment budget.
Ends "ready to merge: claude/stop-keep-reach, c1f4a5123" or fix rows appended with their review. Findings in
`docs/queue/STOP-KEEP-REACH-REVIEW/findings.md`.

## Resume

2026-12-22 20:17 UTC: Test re-run (fails on parent, 6 mutants killed), page-before-rows checked, verdict recomputed (matches). Next: findings on the DROP outcome not enacted, the review page, done
2026-12-22 20:14 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. Blind review of `claude/stop-keep-reach` c1f4a5123 (PR 664): not ready to merge, one blocker; findings and recomputation in `docs/queue/STOP-KEEP-REACH-REVIEW/` (findings.md, recompute.py).
Held: the new test fails on the parent c795c2248 and kills the groups-not-widened, whole-keep-order and reach-dropped mutants (reach +1 within a group escapes it, m1); the protocol 819153f2f precedes the first counted row (19:24 UTC), rig unchanged since; 192 rows in Williams order, 2 void as stated.
Recomputed independently (cloud container, dbts_b1-q8-g8, 20 Mbit/s, 40 ms, no loss, n 16 an arm): JUMP medians N 722, N2 579, S 1051, W 1241, WS 666, WC 664 ms; slow mode 7, 6, 11, 11, 6, 5; S worse than N by the rule, outcome DROP — as the page says.
B1: §8's own DROP outcome says the stop's call is removed from the downloader; the branch keeps it and hands the choice to the owner. Fix row STOP-KEEP-REACH-FIX (remove the call as no-stop.patch does, correct the page in place) and its review appended.
Gate: check_personal_paths and 3 link failures are the same on the parent, not this change. No line doc change: the review pushes no branch; the fix row updates the transport line.
In plain words: the measurement was done honestly and its numbers check out. The rule written before the test said that if the stop made jumps worse on the real viewer, the stop would be taken out. By that rule it did, and the stop was not taken out. The next row takes it out.
Owner: none needed; to keep the stop despite the rule, say so before STOP-KEEP-REACH-FIX runs.
