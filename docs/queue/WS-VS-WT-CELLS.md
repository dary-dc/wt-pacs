state: started
started: 2026-12-02 12:48 UTC
heartbeat: 2026-12-02 13:08 UTC
by: t4aLqgjT
outputs: (none yet)
## Resume
Done: claim; predictions.md; harness cells.mjs smoked (smoke.jsonl: 4 visits, T and W on CLEAN and LOSS, all paint
98/98 steps). Rig: worktree of claude/eval-release 13ddf0ffe at /tmp/claude-0/rel, `cargo build --release -p
series-server`, `pip install meson ninja` and `apt-get install iproute2` (the container lacked them), fixtures by a
copy of scripts/demo-series.sh trimmed to SETS=(dbts_b1) QS=(8) GS=(8) into /tmp/claude-0/w/demo-series (171 s).
Relay pinned to CPU 3, the rest to 0-2 (no chrt inside unshare -rn). Campaign running (started ~13:00 UTC):
  cd /tmp/claude-0/rel && unshare -rn sh -c 'ip link set lo up; TREE=$PWD DIR=/tmp/claude-0/w/demo-series \
    FORMS=CLEAN,LOSS CELLS=S RUNS=12 OUT=<ledger>/docs/queue/WS-VS-WT-CELLS/rows.jsonl NODE_PATH=$(npm root -g) \
    taskset -c 0-2 node <ledger>/docs/queue/WS-VS-WT-CELLS/cells.mjs'
A resume continues with FIRST=<next round> and the same OUT. Then: summary by aa_rule.py (T ref, T2 aa, W arm),
VOID rows dropped; verdict and owner's explanation here; docs/lines/client.md §Open item 6.
## Result
