# HOST-BY-HAND-GUIDE-FIX-2-REVIEW: findings (2026-12-23)

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of the work. Read: `claude/host-by-hand`
`de2b231cb..ad50e4361` (fix `59896d4e3`, line doc `ad50e4361`; `de2b231cb` is another row's and not judged here) against the
fix's brief and `docs/queue/HOST-BY-HAND-GUIDE-FIX-REVIEW/findings.md`.

**Verdict: no blocker. Ready to merge: `claude/host-by-hand`, `ad50e4361`** (PR 758).

## The fix, read

* **B2 closed.** `check`'s first test is `docker inspect -f '{{.State.Running}} {{.Config.Image}}' … | grep -Fx "true <image>"`:
  the brief's simplest form (a), one word, no line added. Step 9's *Worked if* ("the server runs `COMMIT`") is now what
  `check` tests.
* **B1 closed.** Step 6's `ls`, `readlink`, `grep` one to a line.
* **n1 closed** as worded; **n2 closed**: step 8's undo one command to a line. The keep's `docker rm && docker rmi` also
  split (found by the fix's own pass; inside the brief's "fix it the same way").
* **Nothing else changed**: the diff is `deploy/BY-HAND.md` (4 hunks) and one line of `docs/lines/release.md`.
* **The `&&` pass, redone here** (*read*): every list left either ends in a check (its last command fails the line under
  `-e`), or a later check catches it: `page`'s body (step 6's `ls`/`grep`; in the update it ends its line), the update's
  `docker pull && page`, `docker stop && docker rename` and `start && healthy && link` (`check "$NEW"`), the way back's
  first line (`healthy` ends it; a skipped `start` is `check "$COMMIT"`'s running test), step 7's `start && healthy`, the
  certbot hook (its status is certbot's; the proof compares the served leaf). `[ … ] &&` and `if … &&` are conditions.
  This agrees with the fix's list item by item; none is left that does neither.
* **Simpler form looked for**: none simpler than one word in `check`.

## What was rerun (*measured*)

* **`by-hand.yml` at `ad50e4361`, run 51396700054**: all four jobs green (x86-64 Ubuntu nginx `--cpus 2`, reports on with
  Chromium and reports off; x86-64 nginx without HTTP/2; ARM64 nginx.org `--cpuset-cpus 2,3`). Each log: `check`'s
  `true ghcr.io/…` at every check, "the host is as found" printed; update 4.2–4.3 s from `docker stop` to `healthy`
  (behaviour only: a runner's time).
* **Mutants**, `.github/workflows/by-hand-mutants.yml` on `claude/host-by-hand-fix-2-review-mutants` (`f61f32b7a`):
  `ad50e4361`'s `by-hand.yml` with the mutant step of `claude/host-by-hand-fix-review-mutants` copied unchanged, two
  mutants of this review's own added, trigger renamed. Fixture: x86-64 `ubuntu-24.04`, Ubuntu nginx 1.24.0, `--cpus 2`,
  reports on, no browser, one runner per mutant. Run 51397643928; excerpts `mutants-excerpts.txt`.

  | mutant | expected | result |
  | --- | --- | --- |
  | none | green | green, "the host is as found" |
  | `step-2-undo-dropped` | red | red at "The host as it was found", the left paths in the diff |
  | `listen-http2` | red | red, step 8's diff `HTTP/1.1` → `HTTP/2` |
  | `link-not-flipped` | red | red, `check "$NEW"`'s link test |
  | `viewer-missing` | red | red, step 6's `ls` |
  | `back-start-fails` | red | red, `check "$COMMIT"`'s running test |
  | `keep-rm-fails` (new): the keep's `docker rm` names a missing container | red | red, on that line |
  | `undo-reload-fails` (new): step 8's undo `nginx -t` fails | red | red at "Every undo", on that line |

  The two new mutants would have passed the `&&` form silently at their line; whether a later check caught them there
  was not run (*theory*: the host-as-found diff likely catches the keep's, not the undo's reload).

## Scratch merge onto `claude/deploy-from-zero`

No conflict. `docs/lines/release.md` 12 285 bytes at `ad50e4361` (12 282 with this review's line, on the mutants branch);
comment budget ok. Full gate not run here (no WASM build in this container); `by-hand.yml` is the check that covers
these files.

## Minors

None.

## For the owner, in plain words

The second fix does what the last review asked. The guide's final check now confirms the server is actually running,
and step 6 checks one thing per line. I reran the robot's six ways of breaking the guide on the fixed version, plus
two new ones of my own (a clean-up command that fails, and an undo whose nginx test fails): the robot caught all
eight, and the unbroken guide still passes on all four machines. Nothing blocks: `claude/host-by-hand` at `ad50e4361`
is ready to merge into the deploy branch when you say so.
