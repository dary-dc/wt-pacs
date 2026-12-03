state: done
started: 2026-12-03 02:46 UTC
heartbeat: 2026-12-03 03:15 UTC
by: jUAvJ5Wr
outputs: claude/several-series 9281373a3 (PR 476, draft into claude/eval-release; body §Fix); docs/queue/SEVERAL-SERIES-FIX/ (timing.md, time-rows.jsonl, time-default.mjs, gate.log, gate-no-dockerd.log)
## Resume
Done. Nothing more is owed by this row. SEVERAL-SERIES-FIX-REVIEW is due (a session that wrote none of SEVERAL-SERIES, its fix or review): `git diff 81317d41e..9281373a3`, b1.sh on the branch, the full gate on the merged tree, then merge by the rule (before RELEASE-REVIEW's claim, Amendment 8).
## Result
1. B1 closed: `server-start.sh` makes the default transport file `0644` under `EVERY_SERIES`; `server_start_test.sh`
   checks it, mutated (`chmod` dropped: got 600).
2. N1: the transport volume emptied on every start; N2: `series-root.sh`'s id check tested (a dotted and a
   23-character id skipped by name); N3: `dev-server.py`'s ids ASCII. Each tested and mutated.
3. Amendment 7: a host of several series opens on their list at `/`; `?series=<id>` is the viewer with a link back;
   `/list` is gone; a host of one series opens it at `/` with no link (dev-server by `--series-dir`, nginx by
   `$arg_series` and `-f index.json`). Checked in headless Chromium, `dev-server.test.py` and `check_equivalence.sh
   --local` (nginx 1.24), seven mutants caught.
4. The one-series `/` timed against `81317d41e`, 60 pairs, a tie (*measured*: first picture +0.5 ms, 95 % CI -4.0 to
   3.0; fill +2.0 ms, -4.5 to 4.0).
5. Full gate on `9281373a3`, which is the merged tree: GATE OK in 456 s, decoders rebuilt with Docker, 11 steps
   skipped by name.
6. Fixtures and limits: the contract's grey 160x160 frame (x24 timed, x3 and x5 in the page check), loopback, one
   4-core container, SwiftShader, nginx 1.24 where the image has 1.29. No real series, phone, link or GPU, and no image
   built or run.

For the owner: when the box served every series, the plain page failed because a small "where to dial" file was
readable only by the server's own user and the web server was refused it. That file is now readable, and a test
guards it. As you asked, a box with several series now opens on their list. Each series opens from the list, and the
viewer has a "← series" link back. A box with one series opens it directly, as before, and timed against the page
before the change it is a tie. Every start now clears what an earlier start wrote, so an old list cannot linger. No
owner decision. Next: SEVERAL-SERIES-FIX-REVIEW.
