# BY-HAND-RELOAD-HTTP2-REVIEW: findings (2026-12-28)

Blind review of PR 1091, `claude/by-hand-reload-http2` at `8218b82606` (into `claude/release-v0`), against its brief and plan (1)-(2).
Evidence read: `docs/design/deploy-from-zero/server-alone.md` §The other site's one miss on `claude/by-hand-other-site-miss-cause` `d032405d01` (PR 1089).

## Clauses against the evidence

| place | clause | evidence | verdict |
|---|---|---|---|
| `BY-HAND.md` head | "nothing else may be disturbed but by nginx's own reload"; each reload at §8, its undo, an update or way back that changes the site "can close a new HTTP/2 connection to any of its sites" | Verdict: "any `nginx -s reload` ... can fail a new HTTP/2 connection to any site of that nginx"; the page reloads at §8, §Update/way back when `cmp -s` differs, §8's undo | says only that |
| §8 | closed "opened in the instant the old workers stop, its request not yet read"; "1 in 50 to 1 in 100 reloads with a connection always opening, *measured* on the runner's nginx 1.24.0; none over HTTP/1.1" | *read*: "A connection that finished its handshake just before the old worker stopped, its request not yet read, is closed"; *measured* table (23/1,204, 21/1,199; HTTP/1.1 0 of 27,359) and Verdict's "1 in 50 to 1 in 100" | says only that, labelled |
| §8's undo | "The undo's reload is as step 8's." | the undo reloads (Verdict) | yes |
| §Update | "nginx is reloaded only when `cmp` finds the site changed, as at step 8" | page lines 346, 358: `cmp -s ... \|\| site` | yes (read in the page) |
| §What the proof ran | the watch's line: start (epoch s), phase, curl's exit code, answers alone compared | `by-hand.yml` lines 170-178, 378-380; identical to `by-hand-reruns.diff`'s watch lines | yes; m1 |
| `README.md` line 7 | as the head, linking §8 (`#8-the-nginx-site` resolves) | as above | yes |
| `README.md` §Renewal | "drops no page" corrected in place to "drops no request in flight" plus the HTTP/2 close, *measured* on 1.24.0 | as §8 | yes, in place (CLAUDE.md §Docs) |

Every reload the page makes is needed (*read*): `site` (§8, update, way back, the latter two behind `cmp -s`) and §8's undo; no other `nginx -s`. No flag, no retry; the proof's check is still `test "$(wc -l < /tmp/answers.txt)" = 1` on the answers.

## The watch read in the matrix run

Run 52213891253 at `40e4864f15` (attempt 1, 9 cells; attempt 2 the managed cell, its attempt 1 `curl: (22) ... 503` before the watch's summary): each cell's phase/exit summary summed from the job logs: **6,458 probes, all `curl-exit=0`**; the answers' lines sum to 6,458, one line per cell. `listen-http2-bbr`'s artifact `tmp/watch.log`: 598 lines, each with its epoch start, 0.255 s mean between lines (max 1.10 s). The trigger restored at `fbe452cee0` (no `branches` change in the PR's diff).

Mutant (local, the summary commands on a 3-line log with one `curl-exit=55 | other 000`): the exit code is listed and the strict check fails, as it must. `c=$(curl ...); e=$?` keeps curl's code (7 for a refused port, read locally); `watch.sh` runs under plain `bash`, no `set -e`, so a failing curl does not end the watch.

## Checks

* CI on `8218b82606`: gate (product), gate (lab), deploy, parts, gate-passed: success.
* Merge preview onto `claude/release-v0` (`origin` 2026-12-28 03:5x): clean; line docs within 12,288 B (`release.md` 12,196); link check 3 unresolved, the same 3 as on `claude/release-v0`.
* PR 1087 (`claude/by-hand-update-repeated`) merges cleanly on top. PR 1089 conflicts only in `docs/lines/release.md` (both add a sentence to the same line); resolved in a scratch tree as one sentence, "The other site's miss: nginx's reload (#1089), said on the pages (#1091).": 12,226 B, links unchanged.
* The local gate was not run (docs and the proof's watch only; CI's gate is green on the commit).

## Minors (for the gathering row; no fix row)

* m1: §What the proof ran says the watch asks "0.2 s apart"; the rows show 0.255 s a line (the two probes and a 0.2 s sleep), and the exit code is the other site's probe's only. "each 0.25 s or so, ... the other site's curl exit code" would be exact.
* m2: §8 "The reload, as any of nginx," reads as "as any reload of nginx".
* m3: `README.md` §Renewal's three new lines lose the bullet's two-space indent (renders the same).

## Verdict

No blocker. **Ready to merge: `claude/by-hand-reload-http2`, `8218b82606`**, after PR 1089, whose section the new links name (the `release.md` conflict resolved as above).
