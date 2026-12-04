state: started
started: 2026-12-04 10:52 UTC
heartbeat: 2026-12-04 10:49 UTC
by: jzLVJUZX
outputs: findings in this file
## Resume
Read: the diff (5 files) against main cf8e0176a; downstream copiers (ingest_coded.py, level-series.mjs, demo-series.sh) carry the set's keys; viewer.js:254 reads frameTimeMs then cineRate. fetch_data_test.py 4/4 on the branch; mutants: rate dropped, names swapped, archive rate dropped, rate inverted, still keeping its rate, container also as frameTimeMs: all killed; the empty-string guard dropped survives (pydicom reads an empty DS as None, so the guard is dead: a nit).
Next: scripts/demo-series.sh /tmp/... uscine_crc1 (running), then scripts/gate.sh --quick on review-clip-rate (= origin/claude/clip-rate 0c2feb7d5), then the findings.
Since: the AVI headers read through HTTP ranges (strh vids dwScale 1, dwRate 25 and 30; avih 40000 and 33333 us): the file's own rates, not FFmpeg's 25/1 fallback. demo-series.sh uscine_crc1 rerunning (meson was missing; installed with pip). Then gate --quick.
