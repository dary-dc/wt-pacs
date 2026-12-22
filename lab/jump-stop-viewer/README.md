# The stop on the product's viewer

[`docs/transport/evidence/a-jump-during-a-fill.md`](../../docs/transport/evidence/a-jump-during-a-fill.md) §8. Three
client trees: `c795c2248` with `no-stop.patch` (no stop), `c795c2248` (the stop), and this branch (the capped stop).

```bash
for t in nostop stop; do git worktree add --detach /tmp/jsv/$t c795c2248; done
git -C /tmp/jsv/nostop apply "$PWD/lab/jump-stop-viewer/no-stop.patch"
cargo build --release -p series-server && ./server/scripts/gen_dev_cert.sh && scripts/demo-series.sh dbts_b1
BASE=$PWD NOSTOP=/tmp/jsv/nostop STOP=/tmp/jsv/stop CAP=$PWD DIR=$PWD/demo-series OUT=lab/jump-stop-viewer/rows/rows.jsonl \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/jump-stop-viewer/run.mjs
python3 lab/jump-stop-viewer/summary.py lab/jump-stop-viewer/rows/rows.jsonl
```
