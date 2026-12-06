state: started
started: 2026-12-06 06:41 UTC
heartbeat: 2026-12-06 06:44 UTC
by: NGDSFg5Y
outputs: claude/exact-race-run (pending)
## Resume

2026-12-06 06:44 UTC: setup running in this container (EXACT-RACE-C's list: lab/av1/fetch_data.sh dbts_b1, ingest/tools.sh, wasm builds,
scripts/demo-series.sh OUT dbts_b1, warm.py, cargo build --release -p series-server, lab/exact-race/build.sh). Read so far: the
re-dial path (`downloader.js` resume/retire/connect), `one-session.ts` Owner/Guest, the relay. Plan: reproduce the failure on
loopback by a forced re-dial (the relay stopped with SIGSTOP for 4 s during the opening fill, then SIGCONT), find what leaves the
second session idle, fix it in `one-session.ts` (lab only), then one loopback load and one 1 % loss load (`--link "--rate-kbit 18000
--delay-ms 23 --queue-ms 20 --loss 1"` or as lab/scripts/link_impair.py names it), arms `Cpause`, one round, rows kept as diagnostics.
Nothing pushed to claude/exact-race-run yet.
