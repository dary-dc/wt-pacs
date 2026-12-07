state: started
started: 2026-12-07 00:45 UTC
heartbeat: 2026-12-07 00:50 UTC
by: qdohs2KG
outputs: claude/hardware-table bc8f4f1e6 (m1, m2 code and test), 46f73aa4b (§23.2-23.3: m1, m2, m3, n1)
## Resume
Claimed 00:45. Plan: build the units (ingest/tools.sh, lab/av1/fetch_data.sh dbts_b1, make_dbt_units.py --slices 12);
B1 a depth claim on the software arm against the view's luma in lab/devices/hwdbt.test.mjs, failing run with the `* 1024`
mutant first, then passing; m1 hwdbt_log.py attribution by half-open bounds, synthetic-log test; m2 command takes every
rows file; m3 and n1 wording in hardware.md §23.2-23.3; codecs line.

Done: m1, m2 in code (bc8f4f1e6): half-open bounds, majority name per run, every rows file; hwdbt_log_test.py failed on the old tool, passes, two mutants killed.
Next: tools build running (BUILD=ingest/.build ingest/tools.sh), dbts_b1 fetched; then make_dbt_units.py ingest/.build lab/av1/data/dbts_b1 --slices 12 and B1.
Done: 46f73aa4b, §23.2-23.3 m1 m2 m3 n1 in place, dated. Units rebuilt byte for byte (5 636 600, 2 656 487 B). Running: the B1 claim with the `* 1024` mutant in hwdbt.js line 147 (uncommitted), `node lab/devices/hwdbt.test.mjs --rounds 2`; then restore `* 1023`, rerun, commit the claim, §23.3 note, codecs line.
B1 first run with the mutant (00:53): the claim failed only on largest 3.00 against < 3 (mean signed 0.06 to 0.11, under 0.15): too thin; bound tightened to < 2.5 (half an 8-bit step, 2.0 codes, and half a code). Running: as-written then the mutant again, 2 rounds each; hwdbt.js restored to `* 1023` after.
