state: started
started: 2026-12-06 07:21 UTC
heartbeat: 2026-12-06 07:27 UTC
by: 11BKBEmY
outputs: findings in this file; nothing merged
## Resume

Done so far (2026-12-06 07:27 UTC): probe suite 5/5 at 8506b0795; the fix's six mutants (R1-R5 killed, R6 survives, as F6); HEALTH-PROBE's
mutants.py M1-M5 killed, M6 survives, as reported; the four-way table by hand all exit 0, no server exit 1; compose renders
--addr 0.0.0.0:4433 and :4434; diff scope 4 files. Running: scripts/gate.sh --quick in a worktree of 8506b0795 (after
client/transport/wasm/build.sh and ts/build.sh). If lost: rerun those, then write the findings.
