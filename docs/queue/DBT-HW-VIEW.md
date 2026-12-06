state: started
started: 2026-12-06 16:20 UTC
heartbeat: 2026-12-06 16:25 UTC
by: ffWQZQ6A
outputs: claude/hardware-table b11f99cb7 (lab/av1/bytes/view-420/view420.py)
## Resume
16:25 UTC: sources read and quoted (AV1 annex A at 5e04f3f75e73; MediaCodecInfo.java at 1cdfff555f4a). view420.py pushed
(b11f99cb7). The cell runs: `python3 lab/av1/bytes/view-420/view420.py ingest/.build lab/av1/data/dbts_b1
lab/av1/bytes/view-420/rows/dbts_b1-q8-2026-12-06 8 8 1` (BUILD from ingest/tools.sh, pip meson scipy xxhash; ~8 min),
then the same with --mutate into rows/mutate-g8 with G 8 only. The section §20 is drafted (not pushed): if lost, rewrite from
the brief. Next: push the rows, §20 into docs/decode/hardware.md, docs/lines/codecs.md, then done.
