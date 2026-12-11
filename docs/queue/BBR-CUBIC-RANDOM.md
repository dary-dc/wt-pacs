state: started
started: 2026-12-11 16:33 UTC
heartbeat: 2026-12-11 16:41 UTC
by: kSDhzJFM
outputs: claude/bbr-cubic-random 4b6ff239f (the rule), e53fd2249 (instrument)

## Resume

2026-12-11 16:41 UTC: step 1 running (lab/loss-class/run.py rounds 0-5, rows to lab/bbr-cubic-random/rows/classifier-1211.jsonl, read by lab/bbr-cubic-random/classifier.py); 18 of 36 visits in, no C->R miss so far. If this session dies: rerun the missing rounds with --first-round, read, commit the rows. Next: mutants.sh, then the rig (lab/ranked-adopt/build-rig.sh, plus this branch with log.patch built --features lab-classify,telemetry as CLS_BIN), run.mjs ARMS=B,R,C FORMS=LOSS,DEEP18,JIT20 CELLS=J1,J3,K,X RUNS=5, read by lab/bbr-cubic-random/arms.py.
2026-12-11 16:36 UTC: option 10 is already built (`--congestion cubic-classify`, lab/cc-classify, feature lab-classify); the rule committed at claude/bbr-cubic-random 4b6ff239f (bbr-cost.md, dated section). Next: step 1, lab/loss-class/run.py with cells loss, deep18, j20 (added), depth 48, cubic-restart and cubic-classify, 6 rounds; then the crate's mutants; then run.mjs arms B, R, C.
2026-12-11 16:33 UTC: claimed. Next: read `docs/transport/bbr-cost.md` §3 and `transport-conclusions.md` §1 on `claude/bbr-cost` `cfe3acf7a`, branch `claude/bbr-cubic-random` from it, commit the classifier's rule before any row.
