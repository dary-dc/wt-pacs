state: started
started: 2026-12-02 08:26 UTC
heartbeat: 2026-12-02 10:43 UTC
by: 4gb1n1uw
outputs: claude/window-v0-timed (from claude/window-v0-build dd17e31d8): lab/window-v0/jump.mjs 6f809f3cc, rows jump-1202.jsonl
## Resume
J cells done (J1 J3 J2 pushed); campaign 2 running since 10:43 UTC (S on b1 LTE 9, LOSS 9, CLEAN 5; c1 J1 J2 LTE LOSS 9; c1 S LTE 5; arms P V). Campaign 1 ran from 08:34 UTC (/tmp/claude-0/s/campaign.sh, lost with the container): cells J1, J3, J2 in that order,
each LTE (21 runs, arms P V F), LOSS (21, P AA V F), CLEAN (9, P V F); P = parent d15ef333c default, AA = P again,
V = dd17e31d8 ?window=v0, F = parent ?fill=0; dbts_b1-q8-g8 + dbts_b1 exact. Rows to lab/window-v0/jump-1202.jsonl on
claude/window-v0-timed, committed as they land. A resume: rebuild the rig (worktrees /home/user/v0 =
claude/window-v0-timed, /home/user/parent = d15ef333c; `cargo build --release -p series-server`,
`server/scripts/gen_dev_cert.sh`; fixtures by scripts/demo-series.sh with SETS=(dbts_b1 dbts_c1) QS=(8) GS=(8)), then
rerun jump.mjs with FIRST= the next round for the cells missing in the pushed rows (each visit ~5-10 s).
Next: summarise per cell (median, ratio V/P against tolerance max(30 ms, 5 %, |AA/P - 1|)), verdict by §12.6, §12.14.
## Result
