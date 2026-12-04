state: started
started: 2026-12-04 16:26 UTC
heartbeat: 2026-12-04 16:47 UTC
by: GnV9upHZ
outputs: claude/lossless-back (b367e5619 the fix and its test, be696483b the docs), from claude/release-2026-12-04 c299b0c32; rows and probes in docs/queue/LOSSLESS-BACK/
## Resume
Fix and docs pushed on claude/lossless-back (b367e5619, be696483b, then the line doc). probe.mjs round 1 (60 s outage): parent never back in 150 s (38 asks lost, each dial closed at 5 s); fix back 25.4 s after the server returned. Running: round 2, and scripts/gate.sh --quick (the WASM package and decoders fetched here first; one link fixed). Next: rows.txt, the result.
