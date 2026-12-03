state: done
started: 2026-12-03 02:11 UTC
heartbeat: 2026-12-03 02:33 UTC
by: w4QJxhF9
outputs: PR 476 body §Review (not merged: blocker B1); docs/queue/SEVERAL-SERIES-REVIEW/ (findings.md, b1.sh, gate.log, gate-full-429.log); rows SEVERAL-SERIES-FIX and -FIX-REVIEW appended
## Resume
Done. Nothing more is owed by this row. SEVERAL-SERIES-FIX is due from 12-03 02:45 (latest 04:30), then its review
(07:00). The line doc (`docs/lines/client.md` on `claude/several-series`) is left to the FIX row, which owns that
branch's next commit. The merged tree was built locally only and not pushed.
## Result
1. Blind review of PR 476 at 81317d41e (parent `claude/eval-release` ca3383225, unmoved). Not merged.
2. **B1 (blocker, measured):** under `EVERY_SERIES`, `server-start.sh` copies the default transport file under
   `umask 077`, so it is 0600. A local nginx 1.24 whose workers run as another user answers 403 for
   `/wt/dev-transport.json` (200 after `chmod 0644`; `b1.sh`), so the page without `?series=` cannot open. The
   image's own nginx user is theory: the image was not built, because Docker Hub answered 429.
3. Not blockers: N1, ids from an earlier `EVERY_SERIES` start stay in the volume, listed and served; N2,
   `series-root.sh`'s id check is untested (an `if false` mutant passes every test); N3, `dev-server.py`'s `\w` is
   Unicode.
4. Holding: the default path is unchanged (the same preloaded strings); bad ids are refused before any fetch; only
   the listed files are reachable on either host; the cache is keyed by `.../id/<hex>`; the timing rows reproduce
   exactly (60 pairs; first picture 0 ms, CI -9..9; fill +7.5 ms, CI -7..24; a tie).
5. Full gate on the merged tree: GATE OK in 306 s, 12 skips by name. The decoders' rebuild was skipped because Docker
   Hub answered 429.
6. Fixtures and limits: the contract's grey 160x160 frame (x24 timed, x3 and x5 in the page check), loopback, one
   4-core container, SwiftShader. No real series, phone, link or GPU, and no image run.

For the owner: the change works, and the plain page is untouched and timed a tie. But when the box serves every
series, the plain page `/` fails to open: the start script leaves the default series' "where to dial" file readable
by the transport server's user alone, and the web server reads it as another user. Links from `/list` still work.
The fix is a one-line `chmod` and a test, and its two rows are appended. No owner decision.
