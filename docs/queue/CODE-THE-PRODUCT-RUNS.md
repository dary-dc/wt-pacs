state: done
started: 2026-12-25 01:18 UTC
heartbeat: 2026-12-25 01:58 UTC
by: jxp6oqSr
outputs: claude/code-the-product-runs, b1caadc78, PR 858

## Resume

2026-12-25 01:57 UTC: ledger b98a6fb78 (census, fix rows held); gate --quick running on b1caadc78, log to docs/queue/CODE-THE-PRODUCT-RUNS/gate.log; next: draft PR into claude/release-v0, done
2026-12-25 01:57 UTC: results pushed at b1caadc78; next: census + fix rows on the ledger, gate --quick, draft PR
2026-12-25 01:50 UTC: guard scripts/unset_settings.sh (51 lines) + gate step at 6c7a8e634; visits re-running with per-length keys (scratch runvisits.sh); next: report, classification, page, fix rows LAB-FLAGS-OWNED on the ledger (the guard needs it live)
2026-12-25 01:45 UTC: visits 1 and 2 run under coverage (raw in scratch, to commit as docs/what-the-product-runs/ rows); lab/coverage/visit.mjs at dc08d2350; report.mjs written; next: server llvm-cov report, classification, page
2026-12-25 01:33 UTC: pre-registered at 248a88af1 (docs/what-the-product-runs.md); coverage preload e5db3700d tested and mutated; census of removal findings in scratch (to commit); next: lab/coverage/visit.mjs, run visit 1 (run_check.sh under coverage with CARGO_TARGET_DIR=target-cov) and visit 2
2026-12-25 01:25 UTC: branch claude/code-the-product-runs at 887542341 (release-v0 + leftovers-census merged, pushed); clients, ingest tools and an instrumented server (CARGO_TARGET_DIR=target-cov, -C instrument-coverage -C llvm-args=-runtime-counter-relocation, LLVM_PROFILE_FILE=%c) built locally; next: lab/coverage/ browser coverage preload, pre-register the visits page, push, then run
2026-12-25 01:18 UTC: claimed. Next: the brief.

## Result

done 12-25: `docs/what-the-product-runs.md` on `claude/code-the-product-runs` b1caadc78 (pre-registered at 248a88af1 before the first counted run), draft PR 858 into `claude/release-v0`, with `claude/leftovers-census` merged in.
Measured by coverage (V8 block coverage on every page and worker; rustc -C instrument-coverage) on two visits: the viewer's page check as the gate runs it, and a reader's visit with the server as the deploy starts it. Fixtures were synthetic (the contract frame, and a 24-frame set in its exact, level and AV1 view forms). One container, headless Chromium, all reads hot.
Server (default build): 1 341 of 2 175 lines ran (62 %). Of the rest, 322 are lab arms or second ways reached by flags nobody sets (bbr-bound, cubic-restart, cubic, the lab tuning, --raw-quic), 165 are the cold read, about 255 are error handling, 84 are the ingest's writer and 8 are dead.
Page: 4 092 of the 4 820 lines it loads ran (85 %). Unloaded by any product page: client/telemetry/ (1 342 lines) and client/paint/painter.js (72). valueAt is dead in three files. Of ten "dead" verdicts attacked by hand, six were not dead.
Guard: scripts/unset_settings.sh (51 lines) is in the gate. With no owners it catches 16 flags and `threads`, including --hold-sessions and --fill-resumes-after-asks. scripts/settings-owners.txt gives each an owner: SIMPLIFY-NOW, LAB-FLAGS-OWNED or deploy/README.md.
Findings that waited: 54 items (docs/queue/CODE-THE-PRODUCT-RUNS/findings-census.md). 21 are removed, 13 wait on the owner, 9 on nobody, 6 on unqueued runs and 4 were refused. The median wait is 4 days and the longest 44. They waited because every inventory was barred from removing and the held removals were never asked on TO-DECIDE.
Fix rows appended, held: LAB-FLAGS-OWNED and UNCALLED-CODE, with their reviews.
Gate --quick: red only at the links step, on three links already red on claude/release-v0 2b7610d05. The steps after it were not run locally. CI did not run. The browser checks ran under coverage and were green.
Owner decision: say yes or no to SIMPLIFY-NOW, LAB-FLAGS-OWNED and UNCALLED-CODE, per flag where asked. Until LAB-FLAGS-OWNED ends, the gate accepts those flags.
