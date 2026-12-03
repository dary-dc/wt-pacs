state: started
started: 2026-12-03 22:06 UTC
heartbeat: 2026-12-03 22:44 UTC
by: RMbMCdA1
outputs: claude/release-next c2176f34b (strip check M1 repaired on top of the eight merges), no PR yet
## Resume
**claude/release-next pushed with the client merges in it** (bba181ce2, 2026-12-03 22:08 UTC): FINGER-SCROLL may start from it.
The eight --no-ff merges in the brief's order. Conflicts and how they were settled: docs/lines/client.md and docs/lines/release.md, both
entries kept; client/viewer/index.html, the strip's CSS and canvas with the visit report's ask and button, the hidden rule covering both,
`#counts` placed before `#status` in the bar; deploy/web-files.sh, both strip.js and visit-report.js; client/viewer/viewer.js, the
Lossless press counted for the report and always `view.exact()` (Amendment 13: no way back to the view).
Done also: the strip check M1 (WINDOW-STRIP-FIX-REVIEW) repaired: settles on the line above the bar (c2176f34b).
Running: `PYTHON=.venv/bin/python scripts/gate.sh` whole on c2176f34b (the container needed README §Prerequisites and `git fetch --unshallow`:
check_links reads history). Fetched dbts_b1 and usb_cine (lab/av1/fetch_data.sh); their demo series made (scripts/demo-series.sh, 153 s: dbts_b1, -level, -q8-g1, -q8-g8; usb_cine, -level, -q8-g8).
A first gate run failed clock.test.mjs (a tick 7 ms late) while the encode ran beside it; alone, 3 of 3 pass; the gate is run again on a quiet host.
**Gate whole: GATE OK in 443 s on c2176f34b** (RELEASE-NEXT/gate-c2176f34b.txt; 4 skips by name). Docker Hub answered 429 to this host: the
deploy image builds with REGISTRY=mirror.gcr.io/library (the same digests, Containerfile's own mirror rule).
Memory, *measured* (lab/viewer/memory-churn.mjs on c2176f34b, 2 rounds, 90 s cine, renderer PSS; RELEASE-NEXT/memory-c2176f34b.jsonl): dbts_b1-q8-g1
peak 772 and 766 MiB, fill 1.6 and 1.4 s; dbts_b1-q8-g8 peak 1117 and 1117 MiB. Building the deploy image now. Next: the deploy image (EVERY_SERIES=1, VISIT_REPORTS=1 then unset) and `RELEASE-NEXT/together.mjs` against it;
memory-churn.mjs one cine arm on dbts_b1; then the draft PR into main; lines 481, 483, 484.
