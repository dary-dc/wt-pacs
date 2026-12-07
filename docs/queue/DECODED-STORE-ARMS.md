state: started
started: 2026-12-07 17:37 UTC
heartbeat: 2026-12-07 18:34 UTC
by: fXMS5uRr
outputs: claude/cache-cold-read 4779925f1 (lab/decoded-store/: arm.js, reader.js, patch.mjs, run.mjs, summary.mjs, arm.test.mjs, mut.sh)
## Resume
2026-12-07 17:59 UTC: built and pushed (1f001ac9a): the arm as served edits of the tip (claude/release-v0 77ee2a51e, nothing in client/); 6 tests on the tip's FrameStore with D's edits, 7 of 7 mutants killed (mut.sh); a smoke visit each of C and D1 at G 8 green. Running since 17:59 UTC: the cloud run, GS=1,8, RUNS=3, STEADY_S=120 (a deviation from 12 rounds and 10 minutes, recorded), rows to lab/decoded-store/rows/cloud-2026-12-07.jsonl, about 40 min a round.
Next: push the rows as they land; summary.mjs on them; cache-options.md §8.7 (results, deviations, the phone's command and time) and lab/decoded-store/README.md; docs/lines/client.md; append DECODED-STORE-ARMS-REVIEW is already a row.
Resume a lost run: the setup commands below, then the same run command with FIRST=<the next round> and the same OUT.
Setup: git worktree add /tmp/v0 origin/claude/release-v0; in it cargo build --release -p series-server -p pack-series; bash client/transport/ts/build.sh; server/scripts/gen_dev_cert.sh; OUT=lab/av1/data lab/av1/fetch_data.sh dbts_b1; ingest/tools.sh (pip install meson first); scripts/demo-series.sh demo-series dbts_b1 (PYTHON unset). Run from claude/cache-cold-read: TREE=/tmp/v0 DIR=/tmp/v0/demo-series GS=1,8 RUNS=3 STEADY_S=120 OUT=lab/decoded-store/rows/cloud-2026-12-07.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/decoded-store/run.mjs
2026-12-07 18:34 UTC: round 0 of 3 landed (rows pushed); DW failed once in round 0 at G 1 (its reader worker, a worker of a worker, was not routed: fixed at 2c2f75129 by serving it from the tree), a deviation.
