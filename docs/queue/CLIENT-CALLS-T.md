state: started
started: 2026-12-06 15:12 UTC
heartbeat: 2026-12-06 15:15 UTC
by: voYoojaE
outputs: claude/client-calls-t (from claude/release-2026-12-07 972b5fe3b): 8b679c4c3 registration, d43e886fa rule (3) re-read
## Resume
2026-12-06 15:15 UTC. Scope read: client-calls item 1 cell T (pixels transfer) and item 3's rule (3) re-read (dav1d fetched on need). Done: both registered (8b679c4c3, sections appended to docs/client/evidence/transferred-buffer-per-frame.md and dav1d-fetched-on-need.md); the re-read computed and written (d43e886fa, lab/client-calls/): fails on its letter by one frame, settles nothing. Next: cell T at 4x on Chromium (no Firefox in the container) with lab/viewer/memory-churn.mjs plus a throttle switch, arms transfer/shared/shared-prime, dbts_b1-q8-g1 and dbts_a1-q8-g1-cut, 9 rounds. Setup: lab/av1/fetch_data.sh dbts_b1 dbts_a1; ingest/tools.sh; cargo build --release -p series-server -p pack-series; scripts/demo-series.sh /tmp/series dbts_b1 dbts_a1.
