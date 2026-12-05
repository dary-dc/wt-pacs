state: started
started: 2026-12-05 23:08 UTC
heartbeat: 2026-12-05 23:16 UTC
by: s6HKqSrC
outputs: docs/queue/COLOUR-PIXELS/ on claude/work-ledger (protocol, sample, scripts, rows)
## Resume
23:16 UTC: protocol pre-registered (`COLOUR-PIXELS/protocol.md`) with the header listing and the sample (182 clips), no pixel read yet.
Next: `pixels.py` reads 16 frames a clip by byte range and writes `rows/pixels-2026-12-05.jsonl`; then `summary.py`.
Tools: a venv with idc-index-data 25.0.5, pydicom 3.0.2, numpy, pandas, duckdb (`python -m venv v && v/bin/pip install ...`).
