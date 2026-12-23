# HOST-BY-HAND-GUIDE-REVIEW: findings (2026-12-23)

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of the work. Read: PR 758,
`claude/host-by-hand` at `d60d39fc6` against `claude/deploy-from-zero` (`deploy/BY-HAND.md`, `.github/workflows/by-hand.yml`,
`deploy/README.md`, `docs/design/deploy-from-zero.md`, `server-alone.md` §Run by hand, `docs/lines/release.md`), against the brief
and the five parts of its plan.

**Verdict: one blocker (B1); not ready to merge.** The page is what the brief asks for, and its recorded run stands. But
the proof's own "host left as found" check cannot fail a job, shown by a mutant.

## What was rerun (*measured*)

* **The recorded run (51377141928, at `f46849111`).** Recomputed from the raw rows on this branch: 203, 184 and 175
  answers (x86-64 Ubuntu 1.24.0, ARM64 nginx.org 1.31.11, x86-64 1.28.0 without HTTP/2), each one answer throughout
  (`other 200 h1.1` and the default server `CN=other.test`, `HTTP/1.1 200`). `before.txt` and `after.txt` are byte-identical
  on all three. `quota=2000000000 pin=` and `Cpus_allowed_list: 0-3` at `--cpus 2`. `quota=0 pin=2,3` and `2-3` at
  `--cpuset-cpus 2,3`. HTTP/2 for the site was `no`, `http2 on;` and `no`. All as the result says.
* **The `http2` finding.** The jobs' logs show it: `unknown directive "http2"` on 1.24.0 and on the build without the module.
  A `listen 443 ssl http2;` site turned the other site from `h1.1` to `h2` on 1.24.0 and on 1.31.11. That step's output
  is not in the run's artifact, so it is kept here: `http2-step-run-51377141928.txt`.
* **Mutants**, on `claude/host-by-hand-review` `9be6e8517`: `.github/workflows/by-hand-mutants.yml`, a copy of
  `by-hand.yml` that changes the page in the job before running it. x86-64 runner, Ubuntu nginx 1.24.0, `--cpus 2`. Run 51379312528, two attempts:

  | mutant | expected | attempt 1 | attempt 2 |
  | --- | --- | --- | --- |
  | none | green | green | green |
  | `link-not-flipped` (update's `link "$NEW"` dropped) | red | red, `check "$NEW"` | red, `check "$NEW"` |
  | `listen-http2` (the old fallback restored) | red | setup's nginx restart failed twice (no page step ran) | red, step 8's `diff`: default server `HTTP/1.1` became `HTTP/2` |
  | `step-2-undo-dropped` | red | **green** | **green** |

  Excerpts: `mutants-run-51379312528.txt`.

## B1 (blocker): the host-as-found check cannot fail

`by-hand.yml`, step "The host as it was found": `diff /tmp/before.txt /tmp/after.txt && echo "the host is as found"`.
The step runs under bash's `-e`. A failing command that is not last in an `&&` list does not stop the shell, so the step
takes its status from the final `test` of the answers. With step 2's undo removed, the diff printed 13 paths left behind
(`/etc/wt-pacs`, `/etc/wt-pacs/tls`, `/srv/wt-pacs-{pages,studies,wt}` and the server's files). The job was green on both
attempts. The brief's part (4), "the host left as it was found", is therefore not checked by the workflow. The recorded
claim still holds, because its before/after files are identical (above). **Fix:** make the diff fatal (its own line), then
show that the `step-2-undo-dropped` mutant goes red. The same `&&` pattern in the page's `install` blocks is
not fatal under the proof's `-e` where an earlier member fails and nothing later checks it: step 1's
`openssl … && test -r "$KEY"` and step 4's `cmp … && cmp … && ls`. Each such check goes on its own line.

## Minors (none blocks)

* **m1.** `BY-HAND.md` §0 calls the effect of `listen … http2` *theory, … not run here*. The proof's last step measured
  it (above), and `server-alone.md` §Run by hand says so. The page should say *measured* and point there.
* **m2.** §What lands on the host leaves out `/etc/wt-pacs/site-<commit>.conf`, one file per commit held, which step 6 writes
  and the update keeps. It also leaves out `/tmp/wt-pacs-default.before`, which stays until step 1's undo.
* **m3.** `keep` sets `COMMIT=$NEW` only in the open shell. A new shell runs §0 again with the old `COMMIT` unless the
  reader edits it, and the page does not say so.
* **m4.** "Undo everything" during an update is not covered and not run (*theory*). At that point
  `wt-pacs-server-previous` and NEW's image and page are also present. The way back comes first, and the page should
  say so in one line.
* **m5.** The rendered site makes Ubuntu's 1.24.0 warn `duplicate extension "js"` on every `nginx -t` and reload of the
  host (seen in the mutant job's log). This is harmless, but the host's owner sees it.
* **m6.** The setup's `systemctl restart nginx` failed twice in a row on 1 of 8 Ubuntu-nginx jobs here, after the
  author's retry. This is fixture flakiness and not the page. Printing `journalctl -u nginx` on failure would show the cause.

## Kept to the brief

Read-only checks and a stop before anything another service can notice; command, check and undo for each step; cores
said to be chosen at start, with `--cpus` pinning nothing; update beside the old one, the way back, and the drop;
a README pointer and no second copy; one rule for a managed nginx; no host named. Nothing outside the brief was changed.
The comment budget is fine. Links on the merged tree: 3 unresolved, the same 3 as on `claude/deploy-from-zero`. On the
scratch merge onto `claude/deploy-from-zero` (no conflict), `docs/lines/release.md` is 12 270 bytes, within 12 288. A
simpler form was looked for and none found: the page renders the site inside the web image, so the host needs no
`envsubst`.

## For the owner, in plain words

The by-hand guide itself is sound, and its recorded run really did leave the test machines as it found them: I checked
the before and after lists myself. However, the robot that re-runs the guide on each push has a hole. If a future edit
to the guide forgot to clean something up, the robot would still report success. I proved this by deliberately
breaking one clean-up step, and the robot stayed green. The fix is a one-line change in the robot plus two small
splits in the guide. A fix row and its review are queued.
