state: started
started: 2026-12-02 08:26 UTC
heartbeat: 2026-12-02 08:29 UTC
by: 4gb1n1uw
outputs: (pending) claude/window-v0-build, lab/window-v0/
## Resume
Rig being built (nothing measured yet). Worktrees: v0 = claude/window-v0-build dd17e31d8, parent = claude/eval-release
d15ef333c (PR 468's base). Fixtures: dbts_b1 and dbts_c1, exact + q8-g8 only, by a trimmed copy of
scripts/demo-series.sh (SETS b1 c1, Q 8, G 8) into demo-series/; server `cargo build --release -p series-server`,
`server/scripts/gen_dev_cert.sh`. Harness next: lab/window-v0/jump.mjs (steps.mjs's relay rig, worker view, the
view worker's shown/progress events read off Worker messages), cells J1 J2 J3 x CLEAN LTE LOSS (ask-model.md §12.6),
J1 first. Rows to lab/window-v0/jump-1202.jsonl on claude/window-v0-build, pushed as they land.
## Result
