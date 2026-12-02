state: started
started: 2026-12-02 12:48 UTC
heartbeat: 2026-12-02 12:51 UTC
by: t4aLqgjT
outputs: (none yet)
## Resume
Done: claim; predictions.md (before any run); harness cells.mjs (not yet smoked). Rig being built: worktree of
claude/eval-release 13ddf0ffe at /tmp/claude-0/rel; `cargo build --release -p series-server`; fixtures by a copy of
scripts/demo-series.sh trimmed to SETS=(dbts_b1) QS=(8) GS=(8) into /tmp/claude-0/w/demo-series (builds aom, fetches
the data, ingests). Next: smoke one visit per arm, then the campaign:
  cd /tmp/claude-0/rel && unshare -rn sh -c 'ip link set lo up; TREE=$PWD DIR=/tmp/claude-0/w/demo-series \
    FORMS=CLEAN,LOSS CELLS=F,S RUNS=8 OUT=<ledger>/docs/queue/WS-VS-WT-CELLS/rows.jsonl NODE_PATH=$(npm root -g) \
    node <ledger>/docs/queue/WS-VS-WT-CELLS/cells.mjs'
Rows pushed as they land; summary by aa_rule.py (T ref, T2 aa, W arm).
## Result
