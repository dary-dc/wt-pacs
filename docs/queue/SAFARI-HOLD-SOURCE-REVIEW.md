state: done
started: 2026-12-23 13:38 UTC
heartbeat: 2026-12-23 13:43 UTC
by: wpQPegLC
outputs: docs/queue/SAFARI-HOLD-SOURCE-REVIEW/findings.md on claude/work-ledger; PR 742 not merged; SAFARI-HOLD-SOURCE-FIX appended

## Plan

Decides: whether PR 742 (`where-safari-holds-the-asks.md` §14–§16 on `claude/safari-hold-source`) can stand as the source reading the brief asks for, and whether its recommendation (build the bitmap hand-off now) follows.
1. Measurement (§15): pre-registration commit before run 51339378722's first counted round; rows committed match the artifacts; the 8/8, 4/4, 15.01–15.03 s figures recomputed from rows; claims kept inside runners (VMs, no Apple GPU).
2. Source (§14): each quoted file:line re-read at the named WebKit commits (sparse fetch); the 15 s constant and the FlushContextSync path checked; what the source leaves undecided said.
3. Brief coverage: (1)–(4) each answered or marked not done (WebKit bugs/tests, other viewers, our call order).
4. Code: new arm and scripts read, nothing outside the brief changed, comment budget.
Output: `docs/queue/SAFARI-HOLD-SOURCE-REVIEW/findings.md` on the ledger; blockers append FIX rows; else "ready to merge" (not merged, per the row).

## Resume

2026-12-23 13:42 UTC: read: pre-reg ok (run head = 54f0ec093), table recomputed from rows, WebKit lines re-read at d953bbedb, artifacts recounted. B1 (worker-side bitmaprenderer arm missing before the recommendation), M1 (brief (3) viewers not surveyed), m1-m9. Next: findings.md, fix rows
2026-12-23 13:38 UTC: plan pushed; reading PR 742 (claude/safari-hold-source bdb6858bb): §15 rows and run timing, then WebKit lines at d953bbedb/2c302603f. Next: findings.md in /tmp/wt-ledger/docs/queue/SAFARI-HOLD-SOURCE-REVIEW/
2026-12-23 13:38 UTC: claimed. Next: the brief.

## Result

Done: review of PR 742 (`claude/safari-hold-source` `bdb6858bb`); not merged; findings in `docs/queue/SAFARI-HOLD-SOURCE-REVIEW/findings.md`.
Holds (checked): §15 pushed at `54f0ec093` before run 51339378722 (run created 4 s later on that commit); rows equal the artifacts; every table cell recomputed; the log's FlushContextSync failure at 15.02 s and the GPU process terminated, 8 of 8 held rounds; both GPU work queues idle in every sample (recounted from the full spindumps); WebKit lines re-read at `d953bbedb` (625.2.8.18.4, the runners') and `2c302603f`.
B1 (blocker): §16 recommends §11's hand-off (frames via the page's thread) without the worker-side rival the source points to: `transferToImageBitmap` onto a `bitmaprenderer` context of the transferred canvas in the same worker (no flush in `ImageBitmapRenderingContext.cpp:110–120`, theory), which keeps `view.js` as it is.
M1: brief (3)'s survey of other viewers not done. m1–m9: one wrong count ("243 samples": 200–344), logs that overlap the previous round, source-line precision, labels in design.md.
Appended: SAFARI-HOLD-SOURCE-FIX (one pre-registered arm `worker-bitmap` on the existing rig, the survey, the minors) and its review. Line doc not touched: the branch is the author's; the fix row updates it.
Fixtures and limits: the hand-off stand-in; GitHub's macOS runners (VMs, no Apple GPU), Safari 27.2, Chrome 159; behaviour only; nothing run by this review.
For the owner: the source reading and the measurement are sound: Safari's worker waits on a request its idle GPU process never answers. Before choosing which hand-off to build, one cheap run tries the variant that keeps the drawing entirely in the worker; it is queued.
