# HOST-BY-HAND-GUIDE-FIX-REVIEW: findings (2026-12-23)

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of the work. Read: PR 758, `claude/host-by-hand`
`d60d39fc6..9b10dfb64` (`.github/workflows/by-hand.yml`, `deploy/BY-HAND.md`, `docs/lines/release.md`), against the fix's brief
and `docs/queue/HOST-BY-HAND-GUIDE-REVIEW/findings.md`.

**Verdict: two blockers (B1, B2); not ready to merge.** The fix did what its brief listed, and B1 of the first review is closed.
But the class of defect it named, a check that fails in the middle of an `&&` list with nothing after to catch it, is still in
the page twice. Two new mutants stayed green.

## What was rerun (*measured*)

* **The fix, read.** The host-as-found `diff` is on its own line. Step 1's `openssl`/`test -r` and step 4's `cmp`/`cmp`/`ls` are
  one to a line. m1 to m6 are as worded; m1's pointer is right (`server-alone.md` §Run by hand, lines 113–115 at `9b10dfb64`).
  Nothing else changed.
* **`by-hand.yml` at `9b10dfb64`, run 51391786179**, read from its three jobs' logs. All green: x86-64 Ubuntu 1.24.0
  (`--cpus 2`: `quota=2000000000 pin=`, `0-3`), x86-64 1.28.0 without HTTP/2 (same), ARM64 nginx.org 1.31.11 (`http2 on;`,
  `--cpuset-cpus 2,3`: `quota=0 pin=2,3`, `2-3`). Each printed "the host is as found" and one answer throughout
  (191, 176 and 217 answers: `other 200 h1.1`, default server `CN=other.test`, `HTTP/1.1 200`).
* **Mutants, redone here.** `.github/workflows/by-hand-mutants.yml` on `claude/host-by-hand-fix-review-mutants`. It is
  `9b10dfb64`'s `by-hand.yml` with the first review's mutant step and matrix (`9be6e8517`) applied as a patch, and its trigger
  renamed. Two mutants are added. Fixture: x86-64 `ubuntu-24.04`, Ubuntu nginx 1.24.0, `--cpus 2` only.
  Runs 51393594512 (`bb628b2d0`) and 51394155878 (`4b2da2167`). Excerpts: `mutants-excerpts.txt`.

  | mutant | expected | run 51393594512 | run 51394155878 |
  | --- | --- | --- | --- |
  | none | green | green | green |
  | `step-2-undo-dropped` | red | red at "The host as it was found", 13 paths left | red, same |
  | `listen-http2` | red | red, step 8's diff: `HTTP/1.1` → `HTTP/2` | red, same |
  | `link-not-flipped` | red | red, `check "$NEW"`'s link test | red, same |
  | `viewer-missing`: the page's `client/viewer/index.html` removed after `page` | red (step 6's *Worked if*) | **green** | **green** |
  | `back-start-fails`: the way back's `docker start` fails | red | — | **green** |

## B1 (blocker): step 6's check cannot fail the proof

Step 6 is `ls …/client/viewer/index.html && readlink /srv/wt-pacs/wt && grep -n "server_name\|listen" …`. This is the same
pattern the first review's B1 named for steps 1 and 4. The `ls` printed `No such file or directory`, then `readlink` and
`grep` were skipped, and the job ran on to a green end. Nothing later in the proof looks at the viewer's page.
**Fix:** one check to a line, as in steps 1 and 4.

## B2 (blocker): the way back passes its check with no server running

`back`'s first line is `docker rm -f … && docker rename … && docker start wt-pacs-server && healthy`. With the start failing
(`No such container`), `healthy` was skipped. Then `check "$COMMIT"` passed: the container's configured image is right, the
link is right, and `dev-transport.json` is still served from `/srv/wt-pacs-wt`, written by the server just removed. The job
was green. So `check` does not show that a server runs, for the proof or for a person reading the page. Step 9's
*Worked if* ("the server runs `COMMIT`") claims more than `check` tests.
**Fix, simplest first:** (a) `check` tests that the container runs (for example `{{.State.Running}}` beside
`{{.Config.Image}}`, or `healthy` as its first line). That covers every `start … && healthy` list at once, by what the check
asserts and not by one more line. (b) Or the way back's chain one command to a line. (a) is preferred: it also makes the
page's own check true for a person.

## Minors (none blocks)

* **n1.** The page says nginx **1.24.0** warns `duplicate extension "js"`. Run 51391786179 shows the same warning on 1.28.0
  and on 1.31.11 too. This is wording only: "nginx warns" (1.24.0, 1.28.0 and 1.31.11, measured).
* **n2.** Step 8's undo, `rm -f … && nginx -t && nginx -s reload`: if `nginx -t` fails, the reload is skipped silently. The
  snapshot's `nginx -T` hash then still matches the files, while the running nginx keeps the site (*theory*, not run). It
  is listed for the fix row's audit and is not a blocker alone.

## Scratch merge onto `claude/deploy-from-zero` (`aac8a5790`)

No conflict. `docs/lines/release.md` is 12 283 bytes, within 12 288 (5 to spare: the fix row trims it if it grows). The
comment budget is ok. Links: 3 unresolved, the same 3 as on the base. The full gate was not run (no WASM build in this
container); `by-hand.yml` is the check that covers these files.

## For the owner, in plain words

The fix did what was asked: the robot now notices a forgotten clean-up. But I tried two more ways to break the guide,
and the robot missed both. In the first, the viewer's page went missing. In the second, the "way back" after a bad update
ended with no server running at all, and the guide's own final check still said all was well. That second one matters to
a person following the guide by hand too. Both fixes are small: the final check should confirm the server is actually
running, and step 6's check should be one test per line. A fix row and its review are queued.
