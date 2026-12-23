# The return's rig

[`docs/client/evidence/return-seen-wait.md`](../../docs/client/evidence/return-seen-wait.md) §3. `run.mjs` is
`claude/keep-ahead-depth:lab/keep-ahead-depth/run.mjs` with tree D (`stamps.patch`, lab only) and the fix's tree F.

```bash
git worktree add --detach /tmp/rsw/stamps HEAD && git -C /tmp/rsw/stamps apply "$PWD/lab/return-seen-wait/stamps.patch"
cargo build --release -p series-server && scripts/demo-series.sh demo-series dbts_b1
BASE=$PWD STAMPS=/tmp/rsw/stamps DIR=demo-series ARMS=N,D,DW CELLS=RETURN RUNS=6 OUT=lab/return-seen-wait/rows/diag.jsonl \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/return-seen-wait/run.mjs
```

§11, the rank-test run (trees `524e57ed0` at /tmp/rsw/base, `278ec340b` at /tmp/rsw/fix):

```bash
BASE=/tmp/rsw/base FIX=/tmp/rsw/fix DIR=/tmp/rsw/demo-series ARMS=N,N2,F CELLS=RETURN,JUMP FIRST=1 RUNS=32 \
  OUT=lab/return-seen-wait/rows/ranks.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/return-seen-wait/run.mjs
python3 lab/return-seen-wait/ranks.py lab/return-seen-wait/rows/ranks.jsonl
```
