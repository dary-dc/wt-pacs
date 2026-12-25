# The far jump's rig

[`docs/client/evidence/far-jump-two-modes.md`](../../docs/client/evidence/far-jump-two-modes.md) §3, §4: the keep-ahead
depth's rig (its link, series and cells), with the relay's drop log, the jump's input time, a server pair per
congestion controller, and arm D's tree: the base with `stamps.patch` (one lab call reading each held frame's stamps).
Nothing here is proposed for the product.

```bash
cargo build --release -p series-server
git worktree add --detach /tmp/fj/stamps HEAD && git -C /tmp/fj/stamps apply "$PWD/lab/far-jump/stamps.patch"
BASE=$PWD STAMPS=/tmp/fj/stamps DIR=$PWD/demo-series ARMS=N,D CELLS=JUMP RUNS=12 FIRST=1 DROPS=$PWD/lab/far-jump/rows/drops \
  OUT=$PWD/lab/far-jump/rows/diag.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/far-jump/run.mjs
BASE=$PWD DIR=$PWD/demo-series ARMS=N,N2,C,B CELLS=SCROLL,SIL17,SIL30,JUMP,RETURN RUNS=8 FIRST=21 \
  OUT=$PWD/lab/far-jump/rows/arms.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/far-jump/run.mjs
python3 lab/far-jump/summary.py diag lab/far-jump/rows/diag.jsonl lab/far-jump/rows/drops
python3 lab/far-jump/summary.py arms lab/far-jump/rows/arms.jsonl
```

`DIR` is absolute: each tree's static host runs from its own root.
