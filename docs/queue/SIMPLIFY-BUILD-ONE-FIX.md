state: done
started: 2026-12-02 17:27 UTC
heartbeat: 2026-12-02 18:20 UTC
by: PAsJDMck
outputs: claude/simplify-build-one fb829a5ad (merge 7d77de704 of claude/eval-release 86f19817d; 03a48bba2 demo-series.sh; bbb9de479 decoder own now; fb829a5ad line doc), PR 462 body §Fix; rows docs/queue/SIMPLIFY-BUILD-ONE-FIX/
## Resume
Done. Nothing more is owed by this row; its review is SIMPLIFY-BUILD-ONE-FIX-REVIEW (already in the table), which runs the gate on the merged tree and merges by the rule.
## Result
B1 closed: claude/eval-release 86f19817d merged in (no force-push); the cache read's two abs() now now(); no abs left in client/. Full gate on 03a48bba2 OK to the decoders' docker rebuild, which failed on Docker Hub 429 (not this diff); absence checks OK by hand. On the final tip, node tests, run_browser.sh and run_check.sh (the cache across tabs, 2 of 3 read back) OK; mutant cacheRead = abs() fails run_check ("abs is not defined").
B2 closed (measured, 120 ABBA rounds a cell, three separate worktrees, A/A beside): with clock.js imported in the decoder, fill pooled 1.010 [0.993, 1.028] but first picture pooled 1.026 [1.003, 1.049] (worker 1.029 [1.001, 1.059]); so the decoder keeps its own now, as the downloader does. Timed again: fill pooled 1.013 [0.996, 1.031], first picture 1.017 [0.994, 1.042], every cell's interval includes 1. The page view, whose run-time code is the tip's (derived), reads 1.017 [0.991, 1.043]: about 2 % is this rig's floor. A/A page fill 0.998 [0.972, 1.024].
Minor taken: demo-series.sh names -cut from ingest.cut on the set's data, CUT_SETS gone (checked on synthetic metadata; not re-run on DBT).
Fixtures and limits: one 200-frame 160x160 16-bit HTJ2K series, loopback, headless Chromium on SwiftShader, one 4-vCPU container; no DBT, AV1, link, Firefox or phone timed.
In plain words: the branch now sits on today's release with the cache, and the cache's read uses the one clock name left, which the browser check proves by reading frames back (and failing if the old name returns). On speed, the fill is a tie; the first picture leaned about 3 % slower while the decoder loaded the shared clock file, so the decoder keeps its own one-line clock like the downloader, after which nothing reads slower beyond the 2 % this machine cannot resolve.
Owner decisions: none.
