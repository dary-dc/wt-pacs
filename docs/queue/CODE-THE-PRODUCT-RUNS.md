state: started
started: 2026-12-25 01:18 UTC
heartbeat: 2026-12-25 01:57 UTC
by: jxp6oqSr
outputs: (none yet)

## Resume

2026-12-25 01:57 UTC: ledger b98a6fb78 (census, fix rows held); gate --quick running on b1caadc78, log to docs/queue/CODE-THE-PRODUCT-RUNS/gate.log; next: draft PR into claude/release-v0, done
2026-12-25 01:57 UTC: results pushed at b1caadc78; next: census + fix rows on the ledger, gate --quick, draft PR
2026-12-25 01:50 UTC: guard scripts/unset_settings.sh (51 lines) + gate step at 6c7a8e634; visits re-running with per-length keys (scratch runvisits.sh); next: report, classification, page, fix rows LAB-FLAGS-OWNED on the ledger (the guard needs it live)
2026-12-25 01:45 UTC: visits 1 and 2 run under coverage (raw in scratch, to commit as docs/what-the-product-runs/ rows); lab/coverage/visit.mjs at dc08d2350; report.mjs written; next: server llvm-cov report, classification, page
2026-12-25 01:33 UTC: pre-registered at 248a88af1 (docs/what-the-product-runs.md); coverage preload e5db3700d tested and mutated; census of removal findings in scratch (to commit); next: lab/coverage/visit.mjs, run visit 1 (run_check.sh under coverage with CARGO_TARGET_DIR=target-cov) and visit 2
2026-12-25 01:25 UTC: branch claude/code-the-product-runs at 887542341 (release-v0 + leftovers-census merged, pushed); clients, ingest tools and an instrumented server (CARGO_TARGET_DIR=target-cov, -C instrument-coverage -C llvm-args=-runtime-counter-relocation, LLVM_PROFILE_FILE=%c) built locally; next: lab/coverage/ browser coverage preload, pre-register the visits page, push, then run
2026-12-25 01:18 UTC: claimed. Next: the brief.

## Result
