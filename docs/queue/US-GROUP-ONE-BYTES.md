state: started
started: 2026-12-11 17:42 UTC
heartbeat: 2026-12-11 18:13 UTC
by: 646bBL9q
outputs: claude/us-group-one-bytes c615ba0c9 (the rule in docs/av1/groups.md, before any encode)

## Resume

17:51 UTC: fixtures fetched (7 sets, digests pinned); smoke: usb_cine G16 Q8 403 348 B (= groups-1 row), G1 1 451 820 (-0.02 %).
Running in the worktree of claude/us-group-one-bytes: lab/av1/group-one/run.sh usb_cine uscine_crc1 uscine_crc2 uscine_crc3
usb_cine_long ustrus_1 ustrus_2 (rows to lab/av1/group-one/rows/timed.jsonl, ladder.jsonl; about an hour). If stalled: rerun
the cells missing from the rows only (bytes.py SET:G:Q:REPEAT), then write report.py (checks, tables, link seconds).

17:46 UTC: the rule pushed (claude/us-group-one-bytes c615ba0c9, docs/av1/groups.md last section). aomenc/aomdec 3.15.1 built
by ingest/tools.sh (dav1d step fails: no meson; not needed). Next: OUT=lab/av1/data lab/av1/fetch_data.sh usb_cine usb_cine_long
uscine_crc1 uscine_crc2 uscine_crc3 ustrus_1 ustrus_2; then lab/av1/group-one/bytes.py (the cells of the rule), rows pushed as
they land under lab/av1/group-one/rows/.
