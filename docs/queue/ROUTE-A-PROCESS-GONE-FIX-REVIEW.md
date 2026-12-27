state: done
started: 2026-12-27 22:13 UTC
heartbeat: 2026-12-27 22:17 UTC
by: SEML1js6
outputs: claude/work-ledger, docs/queue/ROUTE-A-PROCESS-GONE-FIX-REVIEW/findings.md; reviewed claude/route-a-process-gone ed2e2f31e, PR 1077

## Plan

Blind review of `claude/route-a-process-gone` 4003359539..ed2e2f31e (PR 1077), against ROUTE-A-PROCESS-GONE-FIX's brief and
`docs/queue/ROUTE-A-PROCESS-GONE-REVIEW/findings.md`. (1) The amendment's commit time against the counted run's start
(run 52175369409, `a9602d9f7`); §3 not changed after it. (2) Each counted iOS fill kill shown mid-wire from the committed
relay log, recomputed by hand and by `gone_read.py`; the frames re-sent after. (3) The diff's scope: only the page, its rows,
`gone.sh`, `gone_read.py`, the README row; the driver change read for an added cost. (4) m1-m5 each read. (5) The merged tree
onto `claude/app-docs-gather`: `check_links.py`, comment budget, line-doc size. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-27 22:17 UTC: 2026-12-27 22:17 UTC: findings pushed (docs/queue/ROUTE-A-PROCESS-GONE-FIX-REVIEW/findings.md): no blocker, m1-m5. Next: ledger.py done.
2026-12-27 22:13 UTC: claimed. Next: the brief.

## Result

Done 12-27: blind review of `claude/route-a-process-gone` `4003359539..ed2e2f31e` (PR 1077): no blocker. ready to merge: claude/route-a-process-gone, ed2e2f31e
B1 closed: §3's iOS fill cell amended at `57e8cb63f` (21:06 UTC), before both reruns (21:06:47, 21:38:39), old words quoted. Each counted iOS fill death mid-wire, recomputed by hand from run 52175369409's relay log (*measured*): 28, 30, 17 of 56 sent at the kill, 31, 33, 18 by the death, each dead life's frames all sent again to the next page life; the mutant killed at 20. The two fills with no slice asked back are consistent with the wire (frame 17 reached the page 1.04 s before the kill, and 5 ms after it).
m1-m5 of the earlier review closed as worded. Nothing else changed: no workflow, Android or shell code touched. Merged tree onto `claude/app-docs-gather`: link check the base's same 3 unresolved, comment budget ok, line docs within size. Neither CI's gate nor the local gate ran.
Minors, no fix row, for the row that gathers them (`docs/queue/ROUTE-A-PROCESS-GONE-FIX-REVIEW/findings.md`): the amendment's time given as 21:15; the cell names the trigger, while the kills came 1.2 to 4.7 s after the first frame; "27 of 27 back" is not §4's reading (by §4: 25 of 27, 2 not readable); the new run's screenshots unlinked; the redial's "about a second" was 0.26 s in one run.
Not pushed to the branch, which is not this row's: its line doc was not touched.
Fixture limits: iOS 26.2 simulator, forced deaths only, 56-frame `dbts_a1`; nothing rerun here.
For the owner: the fix does what the review asked. On iPhone the page now dies while pictures are still arriving, and the app still comes back each time. Only small wording points remain, and they are listed for the end-of-queue tidy-up. The branch can be merged.
