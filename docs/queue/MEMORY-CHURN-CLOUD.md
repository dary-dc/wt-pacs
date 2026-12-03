state: started
started: 2026-12-03 13:35 UTC
heartbeat: 2026-12-03 13:37 UTC
by: QoY2cwfH
outputs: claude/memory-churn (to come)
## Resume
Branch claude/memory-churn from claude/eval-release c5b811b9b, worktree /home/user/mc. Fixtures building:
`PYTHON=/usr/bin/python3.11 scripts/demo-series.sh /home/user/series dbts_b1 dbts_a1` (needs `pip install meson`).
Rig written: lab/viewer/memory-churn.mjs (fresh browser a load, arms off/cine10/cine30/cine90/transfer90/g8-cine90/
whole-cine90 on dbts_a1, interleaved). Next: predictions in navigation-memory.md §7, then
`NODE_PATH=$(npm root -g) node lab/viewer/memory-churn.mjs /home/user/series 3 >> lab/viewer/rows/memory-churn.jsonl`.
## Result
