state: started
started: 2026-12-04 02:06 UTC
heartbeat: 2026-12-04 02:10 UTC
by: N9r8niVz
outputs: claude/clip-rate (from main), not merged
## Resume
Pushed on claude/clip-rate: fetch_data.py writes frameTimeMs/cineRate from the source (DICOM FrameTime/CineRate, a clip's ffprobe avg_frame_rate); lab/av1/fetch_data_test.py (4 cases, 5 mutants killed), in the gate; docs/FIXTURES.md §AV1 data. Real fetch of uscine_crc1 and us_liver carries the rate.
Next: demo-series.sh uscine_crc1 end to end (BUILD via ingest/tools.sh), check the exact, level and view metadata carry it; then the line doc, the result.
