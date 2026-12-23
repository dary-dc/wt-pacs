# BY-HAND-REPORTS-FIX-REVIEW: findings

Reviewed 2026-12-23 by a session that wrote none of the work nor of BY-HAND-REPORTS-REVIEW: `claude/host-by-hand` at
`c1999ac38` (`f1f2f3084` page and proof, `c1999ac38` results and line doc) against `07d98c371`, the findings of
`docs/queue/BY-HAND-REPORTS-REVIEW/findings.md` and BY-HAND-REPORTS-FIX's brief.

## Closed (*measured*, read from the job logs of runs 51401377975 at `f1f2f3084` and 51402566338 at `c1999ac38`)

Both runs: four jobs green (x86-64 1.24.0 + Chromium; ARM64 nginx.org, `INNER=8766`, the host's nginx answering on
`127.0.0.1:8765`; x86-64 1.28.0 without HTTP/2 nor a `user` line + Chromium; x86-64 1.24.0 `VISIT_REPORTS=0`).

* **B1.** `page()` adds `-e "s#alias /studies/#alias /srv/wt-pacs-studies/#"`; the template has the alias on two lines
  (l. 80 `/series/metadata`, l. 89 the exact series', empty here), both at `f893d7743` and `d38be878b`, one per line, so
  the per-line `s` covers both images. `check()` now `curl -fsS https://$NAME/series/metadata | cmp - <the series' file>`,
  passed at every `check` of every job.
* **B2.** Step 2: `WORKER` from `nginx -T`'s `user`, else `nginx -V`'s `--user=`, else `nobody`; `install -d -o "$WORKER" -m 0700`.
  Logs: `id www-data` / `id nginx` / `id www-data` (no `user` line: from `-V`). After `mv` + `nginx -s reopen` + one team's
  report: `[ 1 = 1 ]`, `[ 2 = 2 ]`, `stat` `www-data 700` / `www-data 644`, no `[emerg]` naming `visits.log`. The page's
  nginx.org quote found as written. *What lands*, the step's reason, the undo's `visits.log*` and the rotation line read.
* **B3.** `INNER` goes into `HTTP_LISTEN` and into the report's `proxy_pass` (`s#127.0.0.1:8765/#127.0.0.1:$INNER/#`, the
  one occurrence in `visit-report.conf` at both commits); step 1's `ss` check names `$INNER`. ARM64 job: 204s through 8766
  with another server answering 200 on 8765.
* **m1.** `VISIT_REPORTS`, refused unless `0` or `1` (`case` at the head of `page()`), as the image's `entrypoint.sh` does.
* **m2.** Closed by B1's `check()` line.

## The mutants, redone

Each `claude/host-by-hand-fix-mutant-*` differs from `f1f2f3084` only by its fix undone in `deploy/BY-HAND.md` and the
matrix cut to one runner on its own branch (diffs read whole). *studies* (`caaa2e5a4`, run 51401421576): red at
`curl -fsS …/series/metadata` → 404. *inner* (`5d20d1976`, run 51401434054, ARM64): red at the first team's report, not
204. *folder* (`dc5d5afaf`, run 51401431649 attempt 2): red, four workers' `[emerg] open() "/var/lib/wt-pacs-reports/visits.log"
failed (13: Permission denied)`; attempt 1's failure was in the workflow's own setup, as the fix says.

## Nothing else changed

`07d98c371..c1999ac38` touches only `by-hand.yml`, `deploy/BY-HAND.md`, `docs/design/deploy-from-zero.md`,
`server-alone.md` and `docs/lines/release.md`, each line for a finding or its result. Merged in a scratch tree onto
`claude/deploy-from-zero` (no conflict): line docs within 12 288 bytes (`release.md` exactly 12 288), comment budget
ok, links 3 unresolved as on the base itself (`docs/cloud-queue.md`). The page's blocks were not rendered here (no Docker
daemon in this container); CI's runs above are the evidence.

## Major

**M1. The reopen's line counts do not assert.** `by-hand.yml` l. 189, inside `reopen()`:
`[ "$(wc -l < …/visits.log)" = 1 ] && [ "$(wc -l < …/visits.log.1)" = 2 ]`. Under `set -e`, a failing test that is not the last of an `&&` list does not exit the shell (bash manual, *The Set
Builtin*, `-e`; not quoted here: no copy in this container). *Measured* here, bash 5: `bash -c 'set -e; f(){ [ 0 = 1 ] && [ 2 = 2 ];
echo continued; }; f'` prints `continued`. The folder
mutant's log shows it: `+ '[' 0 = 1 ']'`, then `stat` ran and the script went on to the `[emerg]` grep, which is what made
it red. So the brief's "a team's report is one line of the new file" is checked only by the browser jobs' later
`= 1`, and the renamed file's 2 nowhere; the ARM64 job checks neither. The counts held in every green job (read above),
so no claim of the fix is wrong; the proof is weaker than written, and `server-alone.md`'s "red at the reopen: the new file
0 lines" names a line that did not stop it. Fix, simplest: the two tests on two lines; the folder mutant rerun red at
the first of them. Not a blocker: B2 is shown by the binding `[emerg]` check.

## Minor

* m1. The fix's plain-prose line for the owner (its status file) says that before the fix reports "would have gone to the
  old file" when the host's nightly rotation runs. *Theory:* a rotation that does not rename `visits.log` (the host's
  logrotate of `/var/log/nginx/*.log`) left the workers on the same file, logging an `[emerg]` per reopen; reports went
  to a renamed file only when `visits.log` itself was renamed. Wording; for the end-of-file minors row.

Ready to merge: `claude/host-by-hand`, `c1999ac38`. Appended: BY-HAND-REPORTS-FIX-2 (M1) and its review.
