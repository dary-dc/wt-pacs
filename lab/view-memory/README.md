# The memory window under a memory limit

[`docs/client/evidence/memory-window-by-device.md`](../../docs/client/evidence/memory-window-by-device.md) §0, §2. Needs a
cgroup v1 memory hierarchy the shell can write, the built series server and `scripts/demo-series.sh demo-series dbts_b_max`.

```bash
DIR=demo-series ID=dbts_b_max-q8-g1 RUNS=3 OUT=lab/view-memory/rows/rows.jsonl NODE_PATH=$(npm root -g) node lab/view-memory/run.mjs
python3 lab/view-memory/summary.py lab/view-memory/rows/rows.jsonl
```
