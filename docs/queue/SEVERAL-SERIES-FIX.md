state: started
started: 2026-12-03 02:46 UTC
heartbeat: 2026-12-03 02:56 UTC
by: jUAvJ5Wr
outputs: claude/several-series (PR 476)
## Resume
Pushed on claude/several-series: 8b736202e (B1, N1), the N2+N3 commit, 71cda1110 (Amendment 7: the list at `/`), 8bf7f6552 (check_equivalence: one-series `/`). Checked: server_start_test.sh, dev-server.test.py, series-check.mjs in headless Chromium, check_equivalence.sh --local (nginx 1.24 by apt); each new check mutated and caught. Timing of the one-series `/` against 81317d41e: 60 pairs, a tie (docs/queue/SEVERAL-SERIES-FIX/timing.md). Running: the full gate on 8bf7f6552 (= the merged tree; claude/eval-release is its ancestor). Next: gate log to docs/queue/SEVERAL-SERIES-FIX/gate.log, PR 476 body §Fix, line doc docs/lines/client.md, result. A resume redoes the builds (README.md §Prerequisites) and `PATH=$PATH:/usr/sbin scripts/gate.sh`.
## Result
