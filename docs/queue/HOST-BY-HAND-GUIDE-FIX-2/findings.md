# HOST-BY-HAND-GUIDE-FIX-2 (2026-12-23)

From `docs/queue/HOST-BY-HAND-GUIDE-FIX-REVIEW/findings.md`, on `claude/host-by-hand` (tip `de2b231cb` when started, a
commit pushed at 17:32 by another session, read as the base). Fix: `59896d4e3`; line doc: `ad50e4361`. PR 758 updated.

## What changed

* **B2**, the simplest form (a): `check`'s first test is `docker inspect -f '{{.State.Running}} {{.Config.Image}}'`
  matched to `true <image>`. One word added; no line added; the way back's chain stays one line.
* **B1**: step 6's `ls`, `readlink`, `grep` one to a line.
* **n1**: "nginx warns … (*measured* on 1.24.0, 1.28.0 and 1.31.11, the proof's runs)".
* **The pass over the remaining `&&` lists** (at `59896d4e3`; *read*, the two marked *measured* by the mutants):
  * `page`'s body: a mid-list failure returns non-zero; in step 6 the next lines' `ls`/`readlink` catch it
    (*measured*, `viewer-missing`); in the update `page "$NEW"` ends its line, so `-e` stops.
  * `docker pull … && page "$NEW"`: the pull's failure skips `page`; the `site "$NEW"` after it fails on the missing
    file and `check "$NEW"` on the page.
  * `site`, `link`, `check`: called as their line's last command, so a non-zero return stops.
  * Step 7's `start && healthy`: `healthy` ends it; `start`'s failure is caught by the next line's `docker logs | grep`
    and by `check`'s running test.
  * `docker stop && docker rename`: a failed stop leaves the name taken, `start "$NEW"` fails, `check "$NEW"` catches it.
  * `start "$NEW" && healthy && link "$NEW"`: `check "$NEW"`'s link test catches any skip (*measured*, `link-not-flipped`).
  * The way back's first line: `check "$COMMIT"`'s running test (*measured*, `back-start-fails`).
  * The certbot hook's `install && install && docker restart`: its exit status is the list's, which certbot reports;
    the proof then compares the served leaf with the renewed one.
  * **Neither ending in a check nor caught later, fixed one to a line:** step 8's undo (n2, `rm -f && nginx -t &&
    nginx -s reload`) and the keep's `docker rm wt-pacs-server-previous && docker rmi …` (nothing after it looks at
    either).
  * Conditionals, not checks: step 0's `if nginx -V … && [ … ]`, `[ "$REPORTS" = 1 ] && …`, `healthy`'s poll.

## Runs (*measured*)

* `by-hand.yml` at `59896d4e3`, run 51395958999: all four jobs green (x86-64 Ubuntu nginx `--cpus 2` with reports and
  without; x86-64 nginx without HTTP/2; ARM64 nginx.org `--cpuset-cpus 2,3`). The previous run at `de2b231cb`
  (51395469936) had its reports-off job red before the page ran: nginx could not bind 443 on that runner while the
  fixture started ("Address already in use"), a runner state, not the page; not seen at `59896d4e3`.
* Mutants: `.github/workflows/by-hand-mutants.yml` on `claude/host-by-hand-fix-2-mutants` (`1db83e009`): `59896d4e3`'s
  `by-hand.yml` with the mutant step of `claude/host-by-hand-fix-review-mutants` copied unchanged, its matrix one runner
  (x86-64 `ubuntu-24.04`, Ubuntu nginx, `--cpus 2`, reports on, no browser), trigger this branch. Run 51396083309:

  | mutant | expected | result |
  | --- | --- | --- |
  | none | green | green |
  | `step-2-undo-dropped` | red | red at "The host as it was found" |
  | `listen-http2` | red | red, step 8's diff `HTTP/1.1` → `HTTP/2` |
  | `link-not-flipped` | red | red, `check "$NEW"`'s link test |
  | `viewer-missing` | red | **red**, step 6's `ls` (green before the fix) |
  | `back-start-fails` | red | **red**, `check "$COMMIT"`'s running test (green before the fix) |

  Excerpts: `mutants-excerpts.txt`. Fixture limits: GitHub runners, one runner per mutant, no browser in the mutants.

## Scratch merge onto `claude/deploy-from-zero`

No conflict; `docs/lines/release.md` 12 285 bytes (3 to spare); comment budget ok. Full gate not run (no WASM build in
this container); `by-hand.yml` covers these files.

## For the owner, in plain words

The guide's final check now asks "is the server actually running?", not only "which version is it set to run?". So a
way back that leaves no server running is caught, by the robot and by a person reading the check. Step 6 checks one
thing per line, so a missing viewer page now stops the run. I also went through every other place where commands were
chained so a failure could slip past silently; two could (removing the site, and the final clean-up after an update),
and both are now one command per line. All five ways of breaking the guide are caught, and the real runs on three
machines are green.
