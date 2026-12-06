# Level 1 on `ffdm_d`, 2026-12-06

[`docs/client/evidence/non-cine-series.md`](../../../../../../docs/client/evidence/non-cine-series.md) §11 reads these rows.
`ffdm_d` here is the source's version 2 of the same four views (frames digest `3bc89394…`, not the pinned `f81eb4ad…`;
§11 says how it was fetched).

* `variants-level1.json`, `variants-level2.json`, `variants-one-frame.json`: `make_frames.py` at `--screen 2048` (level 1),
  the default (level 2), and level 1 with `--frames 1`; then `prefix.mjs`: bytes, the smallest exact prefix, each truth.
* `probes.json`: [`../../probes.mjs`](../../probes.mjs), headless Chromium 158, the 4-core cloud host, SwiftShader WebGL.
* `links.jsonl` (the four views, 10 rounds) and `one-frame.jsonl` (frame 0 alone, 10 rounds): `run.mjs` with the client at
  `3d9e25c4e`, the last with the layer preview (`9cc11ddfe` removed it); `summary-*.txt`: `summary.mjs` on each.
  `links-round0-smoke.jsonl` is the smoke round, not counted.

```bash
git worktree add --detach ../prev 3d9e25c4e && cd ../prev     # the client with the layer preview
client/decode/wasm/fetch_openjph.sh && cargo build --release -p series-server -p pack-series && client/transport/ts/build.sh
# the frames: lab/av1/data/ffdm_d from version 2 (non-cine-series.md §11), then
lab/av1/.venv/bin/python lab/av1/decode/resolution-level/make_frames.py lab/.av1-build lab/.av1-work/l1 lab/av1/data/ffdm_d --screen 2048
node lab/av1/decode/resolution-level/prefix.mjs lab/.av1-build lab/.av1-work/l1      # add --frames 1 above for the one-frame cell
NODE_PATH=$(npm root -g) node lab/av1/delivery/total-time/run.mjs --frames lab/.av1-work/l1 --sets ffdm_d \
  --links r5000,r20000,r50000 --throttles 1 --rounds 10 --first-round 1 --out links.jsonl
```
