# The keep-ahead depth's rig

[`docs/client/evidence/keep-ahead-depth.md`](../../docs/client/evidence/keep-ahead-depth.md) §4. The arms' second tree
is `claude/release-v0` `55da266aa` with `stop-arm.patch` applied: `claude/jump-wait` `16f37f70d`'s client change and a
lab preset `keep-2s`. The third tree (`CAP=`, §7) is the second with `cap-arm.patch` on top. None is proposed here.

```bash
git worktree add --detach /tmp/kad/stop 55da266aa && git -C /tmp/kad/stop apply "$PWD/lab/keep-ahead-depth/stop-arm.patch"
cargo build --release -p series-server
BASE=$PWD STOP=/tmp/kad/stop DIR=demo-series RUNS=8 OUT=lab/keep-ahead-depth/rows/rows.jsonl \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/keep-ahead-depth/run.mjs
python3 lab/keep-ahead-depth/summary.py lab/keep-ahead-depth/rows/rows.jsonl
```
