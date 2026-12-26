state: done
started: 2026-12-26 01:13 UTC
heartbeat: 2026-12-26 02:19 UTC
by: V2KrmiPW
outputs: claude/under-page-whole-fix-2-review c60eae4c6, CI 51876047069; findings docs/queue/UNDER-PAGE-WHOLE-FIX-2-REVIEW/findings.md; appended UNDER-PAGE-WHOLE-FIX-3, UNDER-PAGE-WHOLE-RESTART-UNHEARD and reviews

## Resume

2026-12-26 01:59 UTC: 01:59 UTC: line doc pushed c60eae4c6 on claude/under-page-whole-fix-2-review. Waiting on CI 51876047069 iOS job; then its artifact into docs/queue/UNDER-PAGE-WHOLE-FIX-2-REVIEW/, findings IOS placeholder, result, ledger.py done --state done
2026-12-26 01:59 UTC: 01:59 UTC: Android rerun committed (ledger), findings updated, RESTART-UNHEARD appended. Next: iOS job of CI 51876047069, then line doc on claude/under-page-whole-fix-2-review, done
2026-12-26 01:38 UTC: 01:38 UTC: waiting on CI 51876047069 android and ios (series done). Next: artifacts under-page-whole-fix-2-android/-ios into docs/queue/UNDER-PAGE-WHOLE-FIX-2-REVIEW/, findings §mutants rerun, line doc, done
2026-12-26 01:28 UTC: 01:28 UTC: findings.md pushed (B1, m1-m2), fix row UNDER-PAGE-WHOLE-FIX-3 and review appended. Next: CI 51876047069's android/ios verdicts into findings §mutants rerun and rows under docs/queue/UNDER-PAGE-WHOLE-FIX-2-REVIEW/, line doc on the review branch, done
2026-12-26 01:26 UTC: 01:26 UTC: CI 51876047069 still running; numbers of 51870236459 recomputed from rows.jsonl (match the table); protocol a9fccb026 parent of the measured 88fe143dc, unchanged since. Next: read the rerun's verdicts, write findings.md (B1 dial-site failures stall), append fix row and review
2026-12-26 01:14 UTC: 01:32 UTC: rerun pushed on claude/under-page-whole-fix-2-review 38d445b2d (workflow copy only), CI run 51876047069 in progress. Next: gh api run 51876047069 jobs; download under-page-whole-fix-2-android/-ios artifacts; commit rows under docs/queue/UNDER-PAGE-WHOLE-FIX-2-REVIEW/; write findings (B: dial-site ask/fill failure waits in select! with no redial)
2026-12-26 01:14 UTC: 01:25 UTC: read the diff at e94159f0c; found by reading: a failed fill/ask right after a dial leaves no vs/es branch in select!, so no redial until the next ask (B1 not closed at the dial sites). Next: rerun both mutants on CI from claude/under-page-whole-fix-2-review (a copy of the workflow triggered by that branch), then findings
2026-12-26 01:13 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/under-page-whole-fix-2` `e94159f0c` (draft PR 947). Findings: `docs/queue/UNDER-PAGE-WHOLE-FIX-2-REVIEW/findings.md`. Not ready to merge: one blocker.
Checked: the protocol (`a9fccb026`) was pushed with the measured code and before CI 51870236459. The `ended` and `dead-ask` numbers were recomputed from its rows and match the page. Nothing outside the brief changed. Option (1) was built, with no flag.
B1 is closed at four of the six asks and fills of `serve` (*theory*, by reading): the two asks inside `select!`. **B1 (blocker, theory)**: at the two dial sites (`whole.rs` 330–333 and 346–349), a session whose first fill or asks fail is dropped, but the loop then waits in `select!` until the next ask arrives. So a fill stalls, or a lossless press waits, where the view used to end. Appended: UNDER-PAGE-WHOLE-FIX-3 and its review, after UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX because they change the same lines.
Mutants rerun (*measured*, CI 51876047069 from `claude/under-page-whole-fix-2-review` `38d445b2d`, an unchanged copy of the workflow; one Android 36 emulator, loopback servers, behaviour only): `unwired` killed (30 025 ms). `change` 3/3 (≤194 ms). `ended` failed 3/3 by its own clause (no ask met the ended session) and `dead-ask` survived again. iOS: 11/12 trials passed, 4 mutants killed (m3: one scroll mark).
New (*measured*, 2 of 3 rounds): the app never heard the server's close and waited out the 30 s idle timeout (fill whole at 32 s against about 4 s). The cause is not known; theory says the restarted server's reset cannot be matched. Appended: UNDER-PAGE-WHOLE-RESTART-UNHEARD and its review.
Minors m1–m3 for the gathering row. Gate: not run (a review; this container cannot build the decoders).
For the owner: the second fix is mostly right. When a request to a dead connection fails, the app now reconnects instead of giving up. But in one spot, a connection that dies right after it is opened, the app now waits until the reader does something, instead of giving up. A small follow-up fix is queued.
Rerunning the test also showed something new. When the server restarts, the app sometimes does not notice for 30 seconds, so the study stalls that long. That is queued too, to find out why first.
The test still cannot hit the split-second moment the first bug needs.
