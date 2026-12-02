state: started
started: 2026-12-02 20:55 UTC
heartbeat: 2026-12-02 21:02 UTC
by: TjpmNzZk
outputs: claude/release-asks-first (PR 473)
## Resume
Done (claude/release-asks-first): 20010a21a merged claude/eval-release d5def12b7 in (clean); aa3c2d68a B2's five
passages; 6fb83e837 DEEP103/DEEP18 forms and an A6 arm in lab/asks-first/run.mjs, pre-registered in
docs/adr/stream-shape.md §Asks first (20:57 UTC, before any row).
Built: both servers; fixtures dbts_b1 (107 410 091 B) and dbts_b1-q8-g8 (23 208 296 B) by demo-series.sh's steps;
the TS client (wasm-pack absent here, not needed by the worker view); gen_dev_cert.sh. One uncounted smoke round
(DEEP103 J1, without taskset on node: 2 of 3 VOID) to scratch, not in the rows.
Running since 21:06 UTC, counted (rows pushed as they land), about 45 min: PARENT_BIN=/home/user/parent/target/release/series-server AF_BIN=target/release/series-server TREE=$PWD
DIR=demo-series ID=dbts_b1-q8-g8 FORMS=DEEP103,DEEP18 CELLS=J1,J3,F RUNS=9 OUT=lab/asks-first/rows-1202-deep.jsonl
NODE_PATH=$(npm root -g) node lab/asks-first/run.mjs; push rows as they land; summary.mjs; the rule.
## Result
