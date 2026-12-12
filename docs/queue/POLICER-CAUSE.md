state: started
started: 2026-12-12 14:06 UTC
heartbeat: 2026-12-12 14:13 UTC
by: 4Ab8wXbK
outputs: claude/policer-cause 7ca57b7fd (from claude/release-v0 ec48c80dd)
## Resume
2026-12-12 14:13 UTC: pushed claude/policer-cause 3bf4a786b (the relay's token-bucket policer `--police-kbit/--police-burst`, server->client,
lab/policer-cause/policer_test.py, six mutants killed) and 7ca57b7fd (lab/policer-cause/rule.md: theory quoted from quinn-proto
0.11.19, nginx 1.29.8, tc-tbf(8), RFC 9002; candidates C1-C6; **the rule, committed before any row**; run.mjs; stats.patch).
Rig building: `R=/home/user/rs A=ec48c80dd bash lab/policer-cause/build-rig.sh` (log in /home/user/rs/build.log), then
`cd /home/user/rs/srv && git apply /home/user/pc/lab/policer-cause/stats.patch && CARGO_TARGET_DIR=/home/user/rs/tgt cargo build
--release -p series-server --features lab-levers,telemetry,lab-classify`. Next: step 1 (rule.md), from /home/user/rs/client:
`BIN=/home/user/rs/tgt/release/series-server TREE=/home/user/rs/client DIR=/home/user/rs/demo-series FORMS=POL10,SH10 CELLS=F
ARMS=AB,R RUNS=5 OUT=/home/user/pc/lab/policer-cause/rows-step1.jsonl DROPS=/home/user/pc/lab/policer-cause/drops NODE_PATH=$(npm
root -g) taskset -c 0-2 node /home/user/pc/lab/policer-cause/run.mjs` (run.mjs imports ../ranked-deep-cause from its own tree: copy
it into the client tree's lab/policer-cause first). A resume adds FIRST=<next round> and appends to the same OUT.
2026-12-12 14:06 UTC: claimed. Next: read H2-ARM-EXT's section in docs/transport/evidence/h3-fetch.md and BBR-HOST-THREE's policer rows, the
relay (lab/scripts/link_impair.py), then the theory with quoted sources and the rule, committed before any row.
## Result
