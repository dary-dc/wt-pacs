# Level 1 on `ffdm_d`, 2026-12-06

`docs/client/evidence/non-cine-series.md` §11 reads these rows. `ffdm_d` here is the source's version 2 of the same four
views (frames digest `3bc89394…`, not the pinned `f81eb4ad…`; how it was fetched is in §11).

* `variants-level1.json`, `variants-level2.json`: `make_frames.py --screen 2048` (level 1) and the default (level 2),
  then `prefix.mjs`: bytes, the smallest exact prefix, each level's truth.
* `probes.json`: `../../probes.mjs` in headless Chromium 158 on the 4-core cloud host, SwiftShader WebGL.
* `links.jsonl`: `lab/av1/delivery/total-time/run.mjs` at `3d9e25c4e` (the last client with the layer preview).
