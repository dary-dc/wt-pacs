state: started
started: 2026-12-06 23:28 UTC
heartbeat: 2026-12-06 23:41 UTC
by: gaT1sFta
outputs: claude/hardware-table dcc98c8b2 (§21.4 corrected), 2c7e27482, 9aff2b1bd (the arm), a110a99a6 (§23 pre-registered)
## Resume
Done: §21.4 corrected; the arm in lab/devices (make_dbt_units.py, hwdbt.html/js/mjs, hwdbt_log.py, hwdbt.test.mjs); §23 with predictions and the phone protocol pre-registered (a110a99a6). A dry run of 3 rounds passed all claims before the narrow window moved to the tissue's median. Next: rerun `node lab/devices/hwdbt.test.mjs --rounds 3 --out DIR` (units: `python3 lab/devices/make_dbt_units.py ingest/.build lab/av1/data/dbts_b1 --slices 12`), commit its rows under docs/decode/hardware-dbt/dry-run-2026-12-06/, write §23.3 (the dry run, M, software only), a mutated test (grey's nudge ignored must fail), codecs line, the comment budget.
