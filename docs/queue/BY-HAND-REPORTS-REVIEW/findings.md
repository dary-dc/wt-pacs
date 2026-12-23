# BY-HAND-REPORTS-REVIEW: findings

Reviewed 2026-12-23 by a session that wrote none of the work: `claude/host-by-hand` at `07d98c371` against BY-HAND-REPORTS's
brief and plan (`de2b231cb`, `07d98c371`; `ad50e4361` the line doc; `59896d4e3` another row's, read only for overlap).

## What holds (*measured*, read from the runs)

* Run 51397703449 (`by-hand.yml`, head `07d98c371`, attempt 1): four jobs green: x86-64 nginx 1.24.0 + Chromium, x86-64
  1.28.0 without HTTP/2 + Chromium, ARM64 nginx.org, x86-64 1.24.0 with `REPORTS=0`. Read from the job logs: eight `204`
  for `/visit-report` on each `REPORTS=1` job and eight `404` on the `REPORTS=0` job; `[ wc -l = $1 * REPORTS ]` passed
  after the update (1) and after the way back (2), and no `automated` line; `check.mjs` printed `3/3 received, 3 exact`
  for `client ts` and `client ws` on both browser jobs; `update: 4.2 s from docker stop to healthy` twice on every job.
* The mutant: `claude/host-by-hand-reports-mutant` `7b082f386` differs from its parent `de2b231cb` (an ancestor of the
  tip) only by `VISIT_REPORT=` emptied in `page()` and the workflow cut to one runner on its own branch; run 51395507554
  red in *The page, from its own blocks* (the 204 of `check`).
* Sources quoted on the page, found verbatim: certbot's `using.rst` ("any executable files found in
  ``/etc/letsencrypt/renewal-hooks/pre``, …") and its CLI help ("$RENEWED_LINEAGE will point to the config live
  subdirectory (for example, "/etc/letsencrypt/live/example.com") containing the new certificates and keys").
* The brief's plan is followed: `VISIT_REPORT` from the image's own `visit-report.conf`, `REPORTS=0` → 404, `check()`
  asks for it, the folder on *What lands*, the undo's copy line before a separate block, the log kept by update and way
  back, the certbot hook run with `RENEWED_LINEAGE` (also for another lineage), `NEW`/`OLD` as given, Chromium on 1.24.0
  and without HTTP/2. Nothing outside the brief changed in these commits.

## Blockers (the three the brief asked about, each absent from the page)

**B1. `/series/metadata` answers 404 on a by-hand host.** The image's template, kept by `page()`:
`location = /series/metadata { alias /studies/${SERIES}.metadata.json; … }` (`deploy/nginx/wt-pacs.conf.template` at
`f893d7743`, l. 79–80). `page()` rewrites only `/reports/`; the host has `/srv/wt-pacs-studies`, no `/studies`. The viewer
reads that address whenever it is opened with no `?series=` (`client/viewer/head.js` l. 9: `{ metadata:
"/series/metadata", … }`), e.g. `/client/viewer/index.html` itself. `/` itself is the list while `index.json` exists, so
the proof's `?series=grey` and `check()` never ask for it. Fix: `page()` rewrites `/studies/` to `/srv/wt-pacs-studies/`;
`check()` asks `/series/metadata` for 200.

**B2. After a log reopen, nginx's workers cannot open `visits.log`** (*theory*, from nginx's source and docs, not run).
nginx.org, *Controlling nginx*: "The master process will then re-open all currently open log files and assign them an
unprivileged user under which the worker processes are running, as an owner. After successful re-opening, the master
process closes all open files and sends the message to worker process to ask them to re-open files. Worker processes also
open new files and close old files right away." Workers reopen by path (`ngx_process_cycle.c`, 1.24.0:
`ngx_reopen_files(cycle, -1);`) and on failure keep the old descriptor (`ngx_cycle.c`: `ngx_log_error(NGX_LOG_EMERG, …
ngx_open_file_n " \"%s\" failed", …); continue;`). Step 2 makes `/var/lib/wt-pacs-reports` root's, `0700`, so a worker
(`www-data`, `nginx`) cannot reach the file: every USR1 (`nginx -s reopen`, the usual rotation) logs an `[emerg]`, and a
rotated `visits.log` keeps receiving the reports until the next reload. The master also chowns `visits.log` to the
worker user at that reopen, so "root only" does not hold after the first one either. The page says nothing of rotation.
Fix, simplest: the folder owned by nginx's worker user (from `nginx -T`'s `user`), `0700`; the page says the log is not
rotated by the page and what one rotation is (rename, then `nginx -s reopen`). Proof: on the runners, rename
`visits.log`, `nginx -s reopen`, a team's report is one line of the new file and no `[emerg]` in the error log.

**B3. The inner hop's port is fixed at 8765.** `HTTP_LISTEN=127.0.0.1:8765` in `page()` and, in the image's
`visit-report.conf`, `proxy_pass http://127.0.0.1:8765/visit-report-kept;`. Step 1 stops a host where 8765 is taken
(`empty 'ss -Hlntu | grep -E ":(4433|8765)\s"'`) and gives no way on; were the port the host nginx's own, the proxied
request (Host `127.0.0.1:8765`) would reach that port's default server, not `/visit-report-kept` (*theory*). Fix: a
setting (`INNER=8765`) that `page()` writes into both and step 1 checks.

## Minors

* m1. `REPORTS` is the image's `VISIT_REPORTS` (`deploy/nginx/entrypoint.sh`) under a second name, and any value but `1`
  turns reports off where the image refuses one that is neither `0` nor `1` (CLAUDE.md §Names: one concept, one name).
* m2. The proof opens the series only with `?series=`, which is how B1 passed four runners; B1's `check()` line closes it.

Fix rows appended: BY-HAND-REPORTS-FIX (B1–B3, m1, m2) and BY-HAND-REPORTS-FIX-REVIEW; BY-HAND-ANY-HOST now needs the
fix's review, since both push `claude/host-by-hand`.
