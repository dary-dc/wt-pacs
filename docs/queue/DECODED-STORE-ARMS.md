state: started
started: 2026-12-07 17:37 UTC
heartbeat: 2026-12-07 17:47 UTC
by: fXMS5uRr
outputs: claude/cache-cold-read 999bbc104 (lab/decoded-store/: arm.js, reader.js, patch.mjs, run.mjs)
## Resume
2026-12-07 17:47 UTC: built (999bbc104) the arm as served edits of the tip (claude/release-v0 77ee2a51e), nothing in client/: arm.js (writer, D1/D3 readers), reader.js (DW), patch.mjs, run.mjs (arms C, AA, D1, D3, DW, M; movements 1-6; /proc CPU and RSS; adb battery on a phone). Fixtures: dbts_b1 fetched, ingest/tools.sh, scripts/demo-series.sh demo-series dbts_b1 (run with PYTHON unset, else numpy is missing).
Next: a smoke visit per arm (G 8, STEADY_S=20); unit tests for arm.js and patch.mjs with mutants; summary.mjs (rule (i) less queue and decode excess); the cloud run; cache-options §8.6 results and the phone's command.
Commands: git worktree add /tmp/v0 origin/claude/release-v0; in it cargo build --release -p series-server -p pack-series; bash client/transport/ts/build.sh; OUT=lab/av1/data lab/av1/fetch_data.sh dbts_b1; ingest/tools.sh; scripts/demo-series.sh demo-series dbts_b1; then TREE=/tmp/v0 DIR=/tmp/v0/demo-series ... node lab/decoded-store/run.mjs from claude/cache-cold-read.
