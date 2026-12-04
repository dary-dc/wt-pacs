state: started
started: 2026-12-04 10:26 UTC
heartbeat: 2026-12-04 10:29 UTC
by: X7uxcshf
outputs: claude/pair-check-place 6493ee3f4 (merge 27c19d72d)
## Resume
Pushed: 27c19d72d merge of claude/release-2026-12-03 (1d02a7188), viewer.js conflict resolved with B2 (body.paired from pairOf(meta) at start) and B1 (pairing.catch(() => {}) where made); 78c00e8e6 M1 (both mutants killed); 356cf0665 B1's demo-check case (refused metadata answered at once, no pageerror); 6493ee3f4 B2's demo-check claim (paired kept while the pair is held) and client/README.md.
Running: ingest/tools.sh (aomenc, dav1d, OpenJPH) and client/transport/wasm/build.sh, to build a synthetic 8-bit pair (16 frames 128x128 PGM, scratch) with lab/av1/tools/ingest_coded.py, as scripts/demo-series.sh's ingest() does, then demo-check.mjs on it with and without each fix (mutants), the --phones check, gate --quick.
