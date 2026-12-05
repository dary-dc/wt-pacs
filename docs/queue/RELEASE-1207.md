state: started
started: 2026-12-05 19:46 UTC
heartbeat: 2026-12-05 19:55 UTC
by: B7Te7ZzH
outputs: claude/release-2026-12-07 (to come)

## Resume

Done, pushed on claude/release-2026-12-07 (from claude/release-2026-12-04 abc59e2c7): --no-ff merges of lossless-back,
full-screen-check-fix, phone-screen-defects, frame-copy, list-preload, open-dial-first (ccb0683c5). Two merge fixes said in
their merge messages: viewer/fullscreen.js and viewer/dial-link.js added to the list's preload set (list.test.mjs failed).
Already in the base: design-map-stale (PR 486), hardware-table (PR 490). Left out: exact-levers (lab levers only), phone-build-m5
(lab only). Then 7fb8182a8 (open-dial-first M1, cacheOf keyed by the parsed URL) and 99c2e9201 (design-map-stale m1). The whole gate is
running on 99c2e9201 (PYTHON=.venv/bin/python scripts/gate.sh, dockerd started, README §Prerequisites). Next: its verdict,
then the draft PR into main, *Release 2026-12-07*. A resume: run the gate again on the tip; nothing else is owed before the PR.
