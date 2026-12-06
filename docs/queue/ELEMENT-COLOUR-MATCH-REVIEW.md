state: started
started: 2026-12-06 10:46 UTC
heartbeat: 2026-12-06 10:50 UTC
by: QZmiUQgU
outputs: findings in this file; nothing merged
## Resume
2026-12-06 10:50 UTC: done so far, in a scratch folder only (nothing to push yet): protocol unchanged since a137105cf (diff adds only the deviations);
§2's table re-derived from the committed scores.jsonl (matches, two rows omitted); CIEDE2000 matches Sharma's 34 pairs to 5e-5;
a fresh `colour.sh dry` (fetch, colour.py) and Chromium's 2 rounds running; colr-box forms built (colr removed/added/flipped,
AV1 bytes untouched). Next: score the fresh run, play the colr forms, mutate the scorer, write findings.
Commands: OUT=$D/av1 lab/av1/fetch_data.sh uscine_crc1 usrgb_crc usrgb_apollo; lab/av1/.venv/bin/python lab/element/colour.py $D/av1 $D/colour ...;
NODE_PATH=/opt/node-tools/node_modules node lab/element/colour.mjs $D/colour $D/run 2 chromium
## Result
