state: started
started: 2026-12-02 20:55 UTC
heartbeat: 2026-12-02 20:58 UTC
by: TjpmNzZk
outputs: claude/release-asks-first (PR 473)
## Resume
Done (claude/release-asks-first): 20010a21a merged claude/eval-release d5def12b7 in (clean); aa3c2d68a B2's five
passages; 6fb83e837 DEEP103/DEEP18 forms and an A6 arm in lab/asks-first/run.mjs, pre-registered in
docs/adr/stream-shape.md §Asks first (20:57 UTC, before any row).
Running: series-server release builds (A: this tree, target/; P: worktree of d5def12b7 at /home/user/parent,
CARGO_TARGET_DIR=/home/user/parent/target); fixtures dbts_b1 and dbts_b1-q8-g8 into demo-series/ (scripts/demo-series.sh's
steps for those two only).
Next: PARENT_BIN=/home/user/parent/target/release/series-server AF_BIN=target/release/series-server TREE=$PWD
DIR=demo-series ID=dbts_b1-q8-g8 FORMS=DEEP103,DEEP18 CELLS=J1,J3,F RUNS=9 OUT=lab/asks-first/rows-1202-deep.jsonl
NODE_PATH=$(npm root -g) node lab/asks-first/run.mjs; push rows as they land; summary.mjs; the rule.
## Result
