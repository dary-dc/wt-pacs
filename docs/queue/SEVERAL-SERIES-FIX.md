state: started
started: 2026-12-03 02:46 UTC
heartbeat: 2026-12-03 02:50 UTC
by: jUAvJ5Wr
outputs: claude/several-series (PR 476)
## Resume
Pushed on claude/several-series: 8b736202e (B1 chmod 0644 + N1 volume emptied every start; server_start_test.sh checks, both mutants caught); N2+N3 (dev-server.test.py, mutants `if false` and `\w` caught); 71cda1110 Amendment 7 (`/` is the list on a host of several series, `?series=<id>` the viewer with a link back `#list`, `/list` gone; nginx `location = /` by `$arg_series` and `-f index.json`; dev-server by --series-dir; series-check.mjs reworked; docs). dev-server mutants caught. Not yet run: series-check.mjs in Chromium, check_equivalence.sh --local (nginx installed by apt), mutants of the page link and nginx; then timing of the default page against 81317d41e (docs/queue/SEVERAL-SERIES/time-default.mjs) and the full gate. Builds (wasm-pack, wasm client, vendor, release server) were running in this container; a resume must redo them (README.md §Prerequisites).
## Result
