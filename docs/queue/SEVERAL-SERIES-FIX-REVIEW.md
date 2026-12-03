state: done
started: 2026-12-03 03:26 UTC
heartbeat: 2026-12-03 03:55 UTC
by: oSwzSrpw
outputs: PR 476 merged --no-ff into claude/eval-release 759e4a11a (branch claude/several-series ba8a36381: claude/eval-release b390ad038 merged in, 4de4e8bbc, and the line doc); PR 476 body §Fix review; docs/queue/SEVERAL-SERIES-FIX-REVIEW/ (gate.log, gate-429.log, check-equivalence.log)
## Resume
Done. Nothing more is owed by this row. No blocker, so no fix row appended. RELEASE-REVIEW's needs now lack PR 476 no longer.
## Result
1. B1 closed (measured): the review's b1.sh, as root with nginx 1.24 workers as nobody, answers 403 for
   /wt/dev-transport.json with 81317d41e's server-start.sh and 200 with 9281373a3's. The new check fails with the chmod
   dropped (got '600'); the N1 check fails with the old rm -f restored.
2. Nothing beyond B1, N1 to N3 and Amendment 7 in git diff 81317d41e..9281373a3 (13 files). The page gains one hidden
   link and one line; the fix timed it a tie, not timed again here.
3. check_equivalence.sh --local on the merged tree: equivalent on 19 paths, 27 hidden, /list among them.
4. N1 of this review, not a blocker (measured): nginx's if ($arg_series) is false for "0", so /?series=0 lists on
   nginx and opens on dev-server.py; id 0 is valid, no fixture uses it. One line, if ($arg_series != ""), after the release.
5. Full gate on the merged tree: GATE OK in 305 s, five skips by name (the decoders' rebuild among them: Docker Hub
   answered 429 for the pinned base image on a first run that passed every earlier step; no client/decode file differs
   from the release tip). Merged --no-ff, 759e4a11a, before RELEASE-REVIEW's claim (Amendment 8).
6. Fixtures and limits: the contract's grey 160x160 frame in the page check; loopback, one 4-core container, SwiftShader;
   nginx 1.24 where the image has 1.29; the image not built or run; no real series, phone, link or GPU.

For the owner: the permissions slip that broke the plain page on a box serving every series is fixed. I reproduced the
failure with the old start script (the web server was refused) and saw it pass with the new one, and its test fails if
the fix is removed. A box with several series opens on their list, and the dev server and the web image answer alike
on every path checked. The change is now in the release. One small difference remains: a series named exactly "0"
would show the list instead of opening on the web image. No real series is named so; one line fixes it later. No
owner decision.
