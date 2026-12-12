state: started
started: 2026-12-12 14:06 UTC
heartbeat: 2026-12-12 14:21 UTC
by: 4Ab8wXbK
outputs: claude/policer-cause f7097bac4 (from claude/release-v0 ec48c80dd); claude/policer-cause-doc 942938e89 (from claude/h2-arm-build 12c6a0093)
## Resume
2026-12-12 14:21 UTC: step 1 read (0482043e9): **not reproduced** for either arm (P POL10 / SH10: AB x1.55, R x1.12; x4 asked), so by the rule
no intervention runs. The dated section on claude/policer-cause-doc 942938e89 (h3-fetch.md, from claude/h2-arm-build, which
is not in claude/release-v0), the transport line on claude/policer-cause 26b1c191e. Gate --quick running on claude/policer-cause.
Next: the gate's verdict, then done.
2026-12-12 14:17 UTC: rule amendment 1 (2fbddcc81, before any row): the measure is cell P (frame 0 shown; the 23.2 MB fill is too long under a
collapse), 7 rounds. Rig built (server sha256 a9211b99..., banners in lab/policer-cause/banners-1212.txt). Smoke visit: POL10
policed 1 581 packets, SH10 none; one MTU black hole in the POL10 session. **Step 1 running**: AB,R x POL10,SH10 x P, 7 rounds,
OUT=/home/user/pc/lab/policer-cause/rows-step1.jsonl (run from /home/user/rs/client with run.mjs and link_impair.py copied into
its lab/). Read with `python3 -I lab/policer-cause/read.py lab/policer-cause/rows-step1.jsonl`.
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
