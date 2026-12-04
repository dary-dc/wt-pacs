state: done
started: 2026-12-04 00:06 UTC
heartbeat: 2026-12-04 00:08 UTC
by: huG6qaQZ
outputs: findings in PR 486's body (section "Review (DESIGN-MAP-STALE-REVIEW, 2026-12-04, blind)"); not merged; no branch of this row's own
## Resume
Done. Read PR 486 at d7346b4b5 against main cf8e0176a and claude/release-2026-12-03 328ddf081. The line doc is not updated, because the only branch the change sits on is PR 486's and this row does not push to another row's branch. The verdict is here and in the PR.
## Result
Verdict: **no blocker**. Not merged: main is the owner's word (Amendment 13).
1. Every changed line holds at its source. Row 1: ?delivery=exact|level is in pair.js/viewer.js, PR 474 merged 2a0d571bb on 12-03. Row 3: PR 471 0d50cafd5, PR 478 0d3f342f4 (serveKept drops a frame read from the cache that no decoder has yet). Row 4: DEVICE-ROUND-RELEASE at 0f042888f, 16 of 16 frames from the cache on one phone. Row 5: PR 466 fa513fc8f, ?view= refused by name, tag view/page-last 23367a270. Row 9: demo-series.sh at G 1 and 8, PR 479 d2385e9c5. What it does: PR 476 759e4a11a. The downloader keeps the coded bytes since PR 458 f4d17359f.
2. check_links: 0 unresolved. comment_budget passes. The PR merges clean into main and into claude/release-2026-12-03.
3. m1: design/client.md §4 Open still says a phone's revisit is untimed, which now contradicts this page.
4. m2: the state stamp, 23:45, is later than its commit at 23:28.
5. m3: the page goes stale again when the 12-03 release merges: one list row a study, lossless stays, the finger scroll, the live strip and the visit report. Nothing under docs/design changes on that branch.
6. m4, already on main: two row names linked from docs/ (WINDOW-V0-TIMED, DEVICE-ROUND-RELEASE).
Fixtures and limits: none. Nothing was measured. The check was a reading of the code, the merge commits and the cited status files.

**For the owner, in plain words.** The front page of the design had fallen a day behind. It said the switch between the three ways of sending a series was not yet in, and that the old in-page view was still the default. PR 486 corrects that. I checked each corrected sentence against the code and the commit that merged it, and each one holds. Two small things are left. The client page still says the cache was never timed on a phone, although one phone did time it. And this front page will need the same pass once the 12-03 release reaches main, because that release changes the list, the lossless rule and scrolling by finger. Nothing here was measured or decided. It is a text correction, ready for your word.
