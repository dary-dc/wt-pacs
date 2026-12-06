state: started
started: 2026-12-06 15:12 UTC
heartbeat: 2026-12-06 15:23 UTC
by: voYoojaE
outputs: claude/client-calls-t (from claude/release-2026-12-07 972b5fe3b): 8b679c4c3 registration, d43e886fa rule (3) re-read, f3b9084c8 the rig's SLOW switch, 4f0230af1 the registration's time corrected
## Resume
2026-12-06 15:23 UTC. Done: both registered (8b679c4c3); the rule (3) re-read written (d43e886fa): fails on its letter by one frame, settles nothing; memory-churn.mjs takes SLOW (f3b9084c8). Running since 15:22: cell T at 4x, 9 rounds x 6 loads, rows into lab/viewer/rows/client-calls-t-4x.jsonl on the branch (not yet pushed). If this session dies: rebuild as the outputs' setup (lab/av1/fetch_data.sh dbts_b1 dbts_a1; pip install meson ninja; ingest/tools.sh; cargo build --release -p series-server -p pack-series; scripts/demo-series.sh /tmp/series dbts_b1 dbts_a1), then SLOW=4 NODE_PATH=$(npm root -g) node lab/viewer/memory-churn.mjs /tmp/series 9 t=dbts_b1-q8-g1:10 s=dbts_b1-q8-g1:10:shared s2=dbts_b1-q8-g1:10:shared ta=dbts_a1-q8-g1-cut:10 sa=dbts_a1-q8-g1-cut:10:shared sa2=dbts_a1-q8-g1-cut:10:shared; then python3 lab/client-calls/cell_t_summary.py on the rows, the result in transferred-buffer-per-frame.md, the line doc, CLIENT-CALLS-T-REVIEW appended.
