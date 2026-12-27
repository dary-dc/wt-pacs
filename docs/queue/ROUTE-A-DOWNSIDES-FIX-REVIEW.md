state: done
started: 2026-12-27 19:03 UTC
heartbeat: 2026-12-27 19:06 UTC
by: dC4iSpNU
outputs: claude/route-a-downsides, 2ae664969, PR 1072 (reviewed, not merged); findings on claude/work-ledger cf1115eae

## Resume

2026-12-27 19:05 UTC: WebKit lines at 283b9ea4d and S25-S27 quotes verified; repo claims checked; next: scratch merge onto claude/app-docs-gather, link check, line-doc size, findings
2026-12-27 19:03 UTC: claimed; reading diff ffd7ff39d..2ae664969 (6 files) against findings B1, m1-m3, S25-S27; next: reopen WebKit lines at 283b9ea4d and new quotes
2026-12-27 19:03 UTC: claimed. Next: the brief.

## Result

Done 12-27: no blocker. Ready to merge: `claude/route-a-downsides`, `2ae664969` (PR 1072, draft into `claude/app-docs-gather`; not merged, as the row says). Read, not run.
B1 closed: every WebKit line reopened at `283b9ea4d` holds (the Linux-only `PERIODIC_MEMORY_MONITOR`, the UI process's `MemoryFootprintMonitor` at 30 s and `2 * GB` on an iPhone, the 3 GB and iPad moves to the task limit, the `ExceededMemoryLimit` termination). The figure reaches README, *RR* §5, `decision.md`, `ways-into-an-app.md`; the other "Apple does not document" lines still hold.
m1–m3 closed; S25, S26, S27 quoted verbatim (checked 19:04 UTC). Nothing else changed.
Scratch merge onto `claude/app-docs-gather`: line docs within 12 288 bytes, the same 3 unresolved links before and after. Full gate not run (docs only); no CI ran on the commit.
Three wording minors for the gathering row, no fix row: README open question 3 still reads as wholly open; a third r28 pin (`react-native-page.yml`) not named; the summary lines drop the 3 GB condition. `docs/queue/ROUTE-A-DOWNSIDES-FIX-REVIEW/findings.md`.
Line doc not touched: a review does not push to the author's branch, and a push would move the reviewed commit.
For the owner: the fix is right. On an iPhone, WebKit's own code checks the page's process every 30 seconds and ends it above 2 GB; the Linux-only limit we first quoted is gone from every page that used it. The two added costs, Google Play's 16 KB pages from February 2027 and the 15 % disk room for a web view in an app, are quoted exactly as their sources say.
