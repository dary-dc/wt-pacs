# BY-HAND-REPORTS-FIX-2-REVIEW: findings (2026-12-23)

Blind: BY-HAND-REPORTS-FIX-2 was written by session `L7haXYbo`; this review by `x8bG1hjz`. Reviewed: `claude/host-by-hand`
`c1999ac38..200ed05dc` (PR 758), against the brief and `docs/queue/BY-HAND-REPORTS-FIX-REVIEW/findings.md` M1.

## Verdict

No blocker. **Ready to merge: `claude/host-by-hand`, `200ed05dc`.**

## M1 closed

*The change.* Two commits, three files: `by-hand.yml` l. 189–190 (`reopen()`'s
`[ … visits.log = 1 ] && [ … visits.log.1 = 2 ]` becomes two lines, nothing added), `server-alone.md` §the fix's mutants
(the earlier folder mutant's sentence corrected in place: red at the `[emerg]` check, not the count; this rerun added),
`docs/lines/release.md` ("fixed 3 times" to "4", same byte count). Nothing else changed. `reopen()` is called as a plain
command of `/tmp/by-hand.sh`, which opens with `set -euxo pipefail`, so `set -e` is in force inside it (not suspended by
an `if`, `&&` or `||` caller).

*Measured here*, bash 5, this container: with a 0-line new file, the two-line form exits 1 before the next command; the
old `&&` form prints `continued-old-form` and exits 0.

*Measured, CI.* `by-hand.yml` green on all four jobs at `200ed05dc` (run 51412086949) and at `b7ce8da66` (run 51411305241).
Job logs at `200ed05dc`: the three reports-on jobs (x86-64 distro, x86-64 without HTTP/2, ARM64 nginx.org) each trace
`'[' 1 = 1 ']'` then `'[' 2 = 2 ']'` after the reopen, the folder `www-data 700` / `www-data 700` / `nginx 700`; the
reports-off job returns at `[ "$VISIT_REPORTS" = 1 ] || return 0`.

## Mutants redone

Each on its own branch from `200ed05dc`, one x86-64 distro runner (nginx 1.24.0), only the trigger, the matrix and the
fault changed:

| mutant | branch, commit | run | red at |
|---|---|---|---|
| FIX-2's own: folder root's again, on `b7ce8da66` | `claude/host-by-hand-fix-2-mutant-folder` `1469752a9` | 51411339463 | `'[' 0 = 1 ']'`, before `stat` and the `[emerg]` grep (log read) |
| folder root's again, at the tip | `claude/host-by-hand-fix-2-review-mutant-folder` `f7eac25af` | 51413531179 | `'[' 0 = 1 ']'`, the next line is the error |
| `nginx -s reopen` removed from `reopen()` (a report misses the new log) | `claude/host-by-hand-fix-2-review-mutant-noreopen` `8c5167712` | 51413538960 attempt 2 | `'[' '' = 1 ']'` (`visits.log: No such file`) |

The no-reopen run's attempt 1 failed in the workflow's own setup (`bind() to 0.0.0.0:443 failed (98: Address already in
use)` at nginx's restart, the flake `server-alone.md` already names), before the page ran; failed jobs rerun once.
No mutant here makes only the renamed file's count wrong: every fault in the page that empties or misses the new file
fails the first count, and the second's stop under `set -e` is the bash fact shown above.

## Simpler form

None simpler: two commands is the least change. The `mv … && nginx -s reopen && sleep 2` line is still an `&&` list; a
failure in it is caught by the counts that follow (the no-reopen mutant shows it), as FIX-2's Result says.

## Minor (for the end-of-file minors row; no fix row)

* m1. `server-alone.md`: "the four runners green, each `1 = 1` then `2 = 2`": the reports-off runner checks neither
  count; "the three with reports on" is what the logs show.

## Not run here

`scripts/gate.sh`: this container has no Docker daemon and no built client; the change is a workflow and docs, and CI's
runs above are the evidence. Fixtures: GitHub's standard runners only, one rotation by hand; no host, no phone.
