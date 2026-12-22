# The keep-ahead depth's rig

[`docs/client/evidence/keep-ahead-depth.md`](../../docs/client/evidence/keep-ahead-depth.md) §4. The arms' second tree
is `claude/release-v0` `55da266aa` with `stop-arm.patch` applied: `claude/jump-wait` `16f37f70d`'s client change and a
lab preset `keep-2s`. The third tree (`CAP=`, §7) is the second with `cap-arm.patch` on top; the fourth (`ONEWAY=`, §9) is the third with
`one-way-arm.patch` on top. For §9.2 the third and fourth take `no-stop-arm.patch` on top (no stop) and every server
`CONGESTION=cubic-restart`. None is proposed here.

```bash
git worktree add --detach /tmp/kad/stop 55da266aa && git -C /tmp/kad/stop apply "$PWD/lab/keep-ahead-depth/stop-arm.patch"
cargo build --release -p series-server
BASE=$PWD STOP=/tmp/kad/stop DIR=demo-series RUNS=8 OUT=lab/keep-ahead-depth/rows/rows.jsonl \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/keep-ahead-depth/run.mjs
python3 lab/keep-ahead-depth/summary.py lab/keep-ahead-depth/rows/rows.jsonl
# §9: the third and fourth trees, then
CAP=/tmp/kad/cap ONEWAY=/tmp/kad/oneway ARMS=N,N2,K2C,K2O CELLS=SCROLL,SIL17,JUMP,JUMPMOVE FIRST=21 RUNS=8 \
  OUT=lab/keep-ahead-depth/rows/one-way.jsonl BASE=$PWD STOP=/tmp/kad/stop DIR=demo-series \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/keep-ahead-depth/run.mjs
# §9.2: no-stop-arm.patch on the third and fourth trees, then
CONGESTION=cubic-restart CAP=/tmp/kad/cap ONEWAY=/tmp/kad/oneway ARMS=N,N2,K2C,K2O CELLS=SCROLL,SIL17,JUMP,JUMPMOVE FIRST=31 RUNS=8 \
  OUT=lab/keep-ahead-depth/rows/one-way-rerun.jsonl BASE=$PWD STOP=/tmp/kad/stop DIR=$PWD/demo-series \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/keep-ahead-depth/run.mjs
```
