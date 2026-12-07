state: started
started: 2026-12-07 01:46 UTC
heartbeat: 2026-12-07 01:57 UTC
by: 5BsF2dcz
outputs: claude/window-size-trade 944612ae9 (docs/client/evidence/window-size.md: theory, protocol pre-registered; lab/window-size/run.mjs)
## Resume
Protocol pre-registered and pushed (claude/window-size-trade 944612ae9). Fixtures built in the container (scripts/demo-series.sh dbts_b1
with the venv's python; G 16 by ingest_coded.py --lossy 8 16; server/scripts/gen_dev_cert.sh; client/transport/ts/build.sh). Smoke
round ok (G 1: W 8 back 262 ms, W 50 24 ms held). Running: 6 rounds x G 1/8/16 x W 8/15/30/50 + AA, rows to
lab/window-size/rows/cloud-2026-12-07.jsonl (~35 min). If stalled: rerun with FIRST=<next round> into the same file, then summarise
(lab/window-size/summary.mjs, to write) and §3 of docs/client/evidence/window-size.md.
## Result
