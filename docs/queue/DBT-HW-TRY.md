state: started
started: 2026-12-06 23:28 UTC
heartbeat: 2026-12-06 23:29 UTC
by: gaT1sFta
outputs: claude/hardware-table dcc98c8b2 (§21.4 corrected in place)
## Resume
Done: §21.4 corrected in place (`dcc98c8b2` on claude/hardware-table). Next: the arm in lab/devices (make_dbt_units.py: dbts_b1 Q 8 G 1 as 10-bit 4:2:0 neutral, full size and a 1920 x 1080 centre crop; hwdbt.html/js/mjs: latency at depth 1 with a texImage2D RGBA16F draw, fill at 1 and 3 instances, the depth read with our window table; hwdbt.test.mjs headless dry run with mutants `fixed` and `grey`), then §23 pre-registered in hardware.md, the dry run's rows, codecs line. Build: `bash ingest/tools.sh`; data: `bash lab/av1/fetch_data.sh dbts_b1` (lab/av1/data/dbts_b1).
