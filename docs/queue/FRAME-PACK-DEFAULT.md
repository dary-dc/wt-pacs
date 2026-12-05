state: started
started: 2026-12-05 17:26 UTC
heartbeat: 2026-12-05 18:47 UTC
by: 31hkoosG
outputs: claude/frame-copy aab3de931 (from f4aee33b5), no PR, not merged
## Resume
2026-12-05 17:28 UTC: done `15e8b0819` on claude/frame-copy: D the default on both routes (`av1.js` init: `pack !== "loop"`), `{"pack":"loop"}` is A; test shows the native branch ran (rows counted through `subarray`), the default via `init`, an unsigned-offset cell; 8 mutants, 7 killed, the module's initial value equivalent (init always sets it). Review m1 closed.
Next: fixtures building (ingest/tools.sh, lab/av1/fetch_data.sh dbts_b1 dbts_a1 usb_cine, cargo release), then `scripts/demo-series.sh /tmp/series dbts_b1 dbts_a1 usb_cine`, then the run:
  pass T: `NODE_PATH=$(npm root -g) node lab/viewer/frame-copy.mjs /tmp/series 8 0 dbts_b1-q8-g1,dbts_a1-q8-g1-cut,usb_cine-q8-g8 'A@{"pack":"loop"}' 'A2@{"pack":"loop"}' D >> lab/viewer/rows/frame-pack-default-time.jsonl`
  pass M: the same with 3 90 >> frame-pack-default-memory.jsonl. Then evidence §3.5, m2 (dav1d route unmeasured), n1, n2, design line.
2026-12-05 17:34 UTC: §3.5 pre-registered and pushed (`df0dbcf1e`): passes T, M and W (the dav1d route under refuseWebCodecs). Tools, data, wasm and ts bundles built; demo-series.sh making the three sets. Next: the three passes, rows to lab/viewer/rows/frame-pack-default-{time,memory,dav1d}.jsonl, vmstat beside each.
17:38 UTC: the three passes running in one chain (scratchpad run.sh, not committed): time 8 rounds, dav1d 8 rounds, memory 3 rounds x 90 s, rows to lab/viewer/rows/frame-pack-default-{time,dav1d,memory}.jsonl and vmstat beside; smoke matched FRAME-COPY (A 278, D 146 ms a frame; dav1d route D 142). If this session ends: re-run a missing pass with the commands of evidence §3.5 (arms 'A@{"pack":"loop"}' 'A2@{"pack":"loop"}' D, with "refuseWebCodecs":true for dav1d).
2026-12-05 17:45 UTC: passes T (`20d1a1c09`) and W (`d597cff3c`) pushed, no error, digests the same. A/A resolves in every cell; D/A decode 0.555 dbts_b1, 0.477 dbts_a1 cut, 0.564 usb_cine, 0.521 on the dav1d route. Pass M (3 rounds x 90 s) running. Next: its rows, then §3.5 results, design line, line doc, gate --quick.
2026-12-05 17:55 UTC: pass M 8 of 30 rows landed and pushed; running.
2026-12-05 18:05 UTC: pass M 20 of 30 rows pushed; dbts_b1 D's PSS peak 1.036 x A so far.
2026-12-05 18:47 UTC: all three passes pushed (`9184d5e76`), §3.5 results and verdict, design Decided row, client line (`aab3de931`): adopted, no regression. Running scripts/gate.sh --quick (needed: fetch_openjph.sh, fetch_xxh3.sh, pip install -r ingest/requirements.txt). Next: the gate's result, then done.
