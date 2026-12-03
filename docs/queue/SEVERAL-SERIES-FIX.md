state: started
started: 2026-12-03 02:46 UTC
heartbeat: 2026-12-03 02:48 UTC
by: jUAvJ5Wr
outputs: claude/several-series (PR 476)
## Resume
Pushed on claude/several-series: 8b736202e (B1 chmod 0644 + N1 volume emptied every start; server_start_test.sh checks, both mutants caught), then N2+N3 (dev-server.test.py: a dotted and a 23-char id skipped by name; a non-ASCII id not served; mutants `if false` and `\w` caught). Next: Amendment 7 (`/` is the list on a host of several series, `/?series=<id>` the viewer with a link back; `/list` gone; one series as before): dev-server.py, nginx template (`location = /` by `-f index.json` and `$arg_series`), index.html/viewer.js back link, series-check.mjs, check_equivalence.sh, docs; then timing of the default page (docs/queue/SEVERAL-SERIES/time-default.mjs) and the full gate.
## Result
