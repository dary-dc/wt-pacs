state: started
started: 2026-12-06 04:41 UTC
heartbeat: 2026-12-06 04:44 UTC
by: kT1KbvTU
outputs: claude/fsync-pack 236eb790c (8f6227817 the fsync and its test, 236eb790c the formatter undone); not merged
## Resume
Done (pushed): writer.rs fsyncs the file before the rename and the directory after it; test a_finished_bundle_is_on_the_device
(mutant without the file fsync: 0 of 4 MiB from the device, killed 5/5; real 10/10). Next: time `pack-series` on dbts_b1 before
(origin/claude/release-2026-12-07) and after, interleaved (lab/pack-durability/time.sh, pushed; dbts_b1 fetched to lab/av1/data, ingest/tools.sh building the coders, then
lab/av1/tools/ingest_coded.py for its exact HTJ2K frames), then correct docs/disk-layout/README.md
§The writer and docs/defaults.md's two rows, line doc, result.
## Result
