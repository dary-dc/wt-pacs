state: done
started: 2026-12-27 15:09 UTC
heartbeat: 2026-12-27 15:14 UTC
by: bWmncSYz
outputs: docs/queue/LINKS-LEANEST-FIRST-REVIEW/findings.md; reviewed claude/links-leanest-first 390b08a33c, PR 1067; B1, fix rows appended; not merged

## Resume

2026-12-27 15:12 UTC: figures traced (Rerun 3 table; S23 rows.jsonl and visits recomputed: all match); code pieces checked at 90916d34fe (gap confirmed); found B1 (page-kept-whole plain words still say socket cheapest, shared memory costlier); next: open official pages, write findings
2026-12-27 15:10 UTC: claimed; reviewing PR 1067 at 390b08a33c against claude/app-docs-gather 90916d34fe; next: trace figures to runs, check code pieces, open official quotes, findings in docs/queue/LINKS-LEANEST-FIRST-REVIEW/findings.md
2026-12-27 15:09 UTC: claimed. Next: the brief.

## Result

Done 2026-12-27: blind review of `claude/links-leanest-first` at `390b08a33c` (draft PR 1067 into `claude/app-docs-gather`), read, recomputed and opened, not merged: `docs/queue/LINKS-LEANEST-FIRST-REVIEW/findings.md`.
* Figures: every ratio, thread time and asked frame matches `ring-fewer-notices.md` §Rerun 3 (run 51896160970); all 50 cells of the S23 table recomputed from the sitting's `rows.jsonl` and `visits.tar.gz` and match.
* Code at `90916d34fe`: each piece of the two designs is as the page says; the lab shell's gap (shared memory on the feature flag alone) is real.
* Official pages (androidx webkit releases, `SharedArrayBuffer`, `Profile`, `WebViewCompat`, `WKURLSchemeTask`, TN2277) opened 12-27: every quote word for word.
* B1 (blocker): `page-kept-whole.md` §In plain words still tells the owner the socket is the only way that costs no more and that shared memory costs more in total; §The decision counts the loopback's form as the design. Fix rows appended: LINKS-LEANEST-FIRST-FIX, LINKS-LEANEST-FIRST-FIX-REVIEW.
* Minors m1–m4 (a stale "WebView 162 only" on two pages, the browser-side helpers in `downloader.js`, Android's scheme copies, the line doc at 12 262 of 12 288 bytes).
* Scratch merge: no conflict; links 3 unresolved, the base's 3; line docs within size; comment budget ok. Gate not run in full (documents only); CI did not run.
Fixtures and limits: documents, raw rows and official pages only; the numbers are one API 36 emulator's ratios and one S23's two rounds, as the pages say.
For the owner, in plain words: the corrected section is right, its numbers check out to the raw data, and its quotes match Apple's and Google's pages. But the same page's summary written for you still says the old thing, that the local socket is cheapest and shared memory costs more. One short fix round corrects that before it joins the app documents.
