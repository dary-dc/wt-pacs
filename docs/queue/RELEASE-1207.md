state: started
started: 2026-12-05 19:46 UTC
heartbeat: 2026-12-05 20:08 UTC
by: B7Te7ZzH
outputs: claude/release-2026-12-07 (to come)

## Resume

Done, pushed on claude/release-2026-12-07 (from claude/release-2026-12-04 abc59e2c7): --no-ff merges of lossless-back,
full-screen-check-fix, phone-screen-defects, frame-copy, list-preload, open-dial-first (ccb0683c5). Two merge fixes said in
their merge messages: viewer/fullscreen.js and viewer/dial-link.js added to the list's preload set (list.test.mjs failed).
Already in the base: design-map-stale (PR 486), hardware-table (PR 490). Left out: exact-levers (lab levers only), phone-build-m5
(lab only). Then 7fb8182a8 (open-dial-first M1, cacheOf keyed by the parsed URL) and 99c2e9201 (design-map-stale m1). The whole gate on 99c2e9201 failed at
lab/page-open/stale-port.mjs (open-dial-first's browser step): on the merged tree an AV1 view whose metadata names no valid exact
series threw at load (viewer.js, the bar's paired shape from the start, `Boolean(pairOf(meta))`, from claude/release-2026-12-04,
so PR 493 carries it too) and stayed at 'loading…'. Passes on open-dial-first alone. Fixed in e6121d69a
(`meta.lossy !== undefined`, the same shape for every valid series); the step fails without it and passes with it.
(First, this container's Playwright 1.56.1 found no browser of its build: the pre-installed build linked by hand; not a tree matter.)
The whole gate is running again on e6121d69a. Next: its verdict, then the draft PR into main, *Release 2026-12-07*
(body drafted in this session's scratch; a resume writes it again from this file and the merge messages).
