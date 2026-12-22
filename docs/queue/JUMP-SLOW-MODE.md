state: started
started: 2026-12-22 18:42 UTC
heartbeat: 2026-12-22 18:48 UTC
by: 4A5fo37t
outputs: claude/jump-slow-mode 103f4dd65

## Resume

2026-12-22 18:48 UTC: page and rig pushed 103f4dd65 (claude/jump-slow-mode) before any visit; lead: every slow JUMP in the keep-ahead rows has 4000+ server datagrams overflowed at the relay; next: build (series-server, demo-series dbts_b1), stamps tree at /tmp/fj/stamps (git worktree + apply lab/far-jump/stamps.patch), run §3: BASE=$PWD STAMPS=/tmp/fj/stamps DIR=demo-series ARMS=N,D CELLS=JUMP RUNS=12 FIRST=1 DROPS=lab/far-jump/rows/drops OUT=lab/far-jump/rows/diag.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/far-jump/run.mjs
2026-12-22 18:42 UTC: claimed; building the rig (series-server, dbts_b1-q8-g8 via scripts/demo-series.sh demo-series dbts_b1, transport wasm, dev cert) on claude/jump-slow-mode from release-v0 524e57ed0; next: diagnostic page then instrumented JUMP visits
2026-12-22 18:42 UTC: claimed. Next: the brief.

## Result
