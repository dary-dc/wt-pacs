# The return's rig

[`docs/client/evidence/return-seen-wait.md`](../../docs/client/evidence/return-seen-wait.md) §3. `run.mjs` is
`claude/keep-ahead-depth`'s `lab/keep-ahead-depth/run.mjs` with tree D (`stamps.patch`, lab only) and the fix's tree F.

```bash
git worktree add --detach /tmp/rsw/stamps HEAD && git -C /tmp/rsw/stamps apply "$PWD/lab/return-seen-wait/stamps.patch"
cargo build --release -p series-server && scripts/demo-series.sh demo-series dbts_b1
BASE=$PWD STAMPS=/tmp/rsw/stamps DIR=demo-series ARMS=N,D,DW CELLS=RETURN RUNS=6 OUT=lab/return-seen-wait/rows/diag.jsonl \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/return-seen-wait/run.mjs
```
