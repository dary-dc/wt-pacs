state: started
started: 2026-12-03 15:46 UTC
heartbeat: 2026-12-03 16:05 UTC
by: KyRLcxuQ
outputs: claude/memory-churn c43a0a871 (B2), 60a6cd1b3 (m6), and the rig commit after it (B1 probe, m3, m4, m5); rows pending
## Resume
Pushed on claude/memory-churn: B2, m1, m2, m3 (balanced order), m4, m5, m6, the rig's first-picture probe (its mutant, the
`shown` match broken, threw "no first picture": killed; unmutated smoke on dbts_a1 cut: first picture 280 ms, fill 1317 ms).
Fixtures built here in 256 s: /home/user/series (scripts/demo-series.sh /home/user/series dbts_b1 dbts_a1, after
`pip install meson` and lab/av1/.venv from lab/av1/requirements.txt). Running now (started at this heartbeat), on the branch's tree:
`NODE_PATH=$(npm root -g) node lab/viewer/memory-churn.mjs /home/user/series 8 s-b1=dbts_b1-q8-g1:10:shared t-b1=dbts_b1-q8-g1:10 s-a1=dbts_a1-q8-g1-cut:10:shared t-a1=dbts_a1-q8-g1-cut:10 >> lab/viewer/rows/memory-churn-fix-timing.jsonl`
A stalled resume: keep the rows pushed, run only the missing rounds (the order depends on the round index, so rerun whole and
drop duplicates by round is wrong: run the full 8 again into a new file if partial). Then section 7.2 rewritten from them, the old
rows kept and named, docs/lines/client.md, the gate (--quick), done.
