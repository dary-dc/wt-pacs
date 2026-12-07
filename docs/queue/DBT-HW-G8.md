state: started
started: 2026-12-07 16:41 UTC
heartbeat: 2026-12-07 16:57 UTC
by: 6QFLPpea
outputs: claude/hardware-table fc304326b (code 8b882e4a6; §23.4 theory pushed before any run; dry run running)
## Resume
2026-12-07 16:45 UTC: pushed 8b882e4a6 on claude/hardware-table: make_dbt_units.py writes G 1 and G 8 unit sets (G 8 one encoder run a group, each unit decoded back by dav1d, a sequence header on each key only); hwdbt.js chunks key/delta, latency `output` = the group's `own` from its key through the slice, fills dealt a group a decoder, `?g=` filter, mutant `nochain`; hwdbt.test.mjs claims for G 8.
Next: build tools (BUILD=ingest/.build ingest/tools.sh), data (PYTHON=python3 lab/av1/fetch_data.sh dbts_b1), then
  python3 lab/devices/make_dbt_units.py ingest/.build lab/av1/data/dbts_b1 --slices 12 && node lab/devices/hwdbt.test.mjs --rounds 2 --out docs/decode/hardware-dbt/g8-2026-12-07
then write §23.4 of docs/decode/hardware.md (theory before the phone row) and the results.
2026-12-07 16:57 UTC: first dry run (12 slices, 2 rounds) 19 of 20 pass; the fixed mutant's G 8 claim failed on its own arithmetic (median of sums), kept in hardware-dbt/g8-2026-12-07/first/; rewritten as a move a unit (21.9, 21.7 ms against 20 from the saved rows). Re-running the whole test as written into hardware-dbt/g8-2026-12-07/. Next: §23.4 results, codecs line, status done.
## Result
