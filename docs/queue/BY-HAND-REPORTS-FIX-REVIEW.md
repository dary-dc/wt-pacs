state: done
started: 2026-12-23 18:13 UTC
heartbeat: 2026-12-23 18:16 UTC
by: 8yaX3HW8
outputs: docs/queue/BY-HAND-REPORTS-FIX-REVIEW/findings.md on claude/work-ledger; ready to merge claude/host-by-hand c1999ac38 (PR 758); BY-HAND-REPORTS-FIX-2 appended

## Plan

Decides: whether `claude/host-by-hand` at `c1999ac38` (BY-HAND-REPORTS-FIX: `f1f2f3084`, `c1999ac38`) closes B1-B3, m1, m2 of `docs/queue/BY-HAND-REPORTS-REVIEW/findings.md`, ready to merge or fix rows.
1. Read `07d98c371..c1999ac38` whole against each finding; anything outside them is a finding.
2. Claims rerun: read runs 51401377975 and 51402566338 via `gh api` (four jobs, the reopen, INNER=8766, /series/metadata steps).
3. Mutants redone: diff each `claude/host-by-hand-fix-mutant-*` against `f1f2f3084` (only its fix undone?), read its run red at the step named; render `page()` locally where the container can.
4. The simpler form looked for; comment budget, line doc size on a scratch merge. Findings in `docs/queue/BY-HAND-REPORTS-FIX-REVIEW/findings.md`.

## Resume

2026-12-23 18:14 UTC: 18:25 UTC: diff read, runs 51401377975/51402566338 green 4/4, mutants clean and red; M1 found (reopen() count check non-binding under set -e, folder mutant shows [ 0 = 1 ] passed). Next: gate size checks, findings.md, fix row, done
2026-12-23 18:13 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: `claude/host-by-hand`, `c1999ac38` (PR 758 into `claude/deploy-from-zero`); findings in `docs/queue/BY-HAND-REPORTS-FIX-REVIEW/findings.md`.
Closed (*measured*, job logs of runs 51401377975 at `f1f2f3084` and 51402566338 at `c1999ac38`, four jobs green each): B1 `/series/metadata` equals the series' file at every `check`; B2 worker user `www-data`/`nginx`/`www-data` (from `nginx -V` with no `user` line), after `mv` + `nginx -s reopen` new 1 line, renamed 2, no `[emerg]`; B3 reports 204 through `INNER=8766` with another server on 8765; m1 `VISIT_REPORTS` refused unless 0 or 1; m2 by B1's check.
Mutants redone: each differs from `f1f2f3084` only by its fix undone (and the matrix cut); studies red at the 404, inner red at the first report, folder red at four workers' `[emerg] … (13: Permission denied)`.
Nothing else changed (five files, each for a finding). Scratch merge onto `claude/deploy-from-zero`: no conflict, line docs within 12 288 (`release.md` exactly), comment budget ok, links as on the base. The page's blocks not rendered here (no Docker daemon): CI is the evidence.
M1 (not a blocker): `reopen()`'s two line counts are one `&&` list, so under `set -e` the first does not stop the script; the folder mutant shows `[ 0 = 1 ]` passed through and the `[emerg]` grep made it red. Appended BY-HAND-REPORTS-FIX-2 (two lines, mutant red at the count) and its review.
m1: the fix's owner line overstates what a nightly rotation did before the fix (theory: same file plus an `[emerg]`, unless `visits.log` itself was renamed); for the end-of-file minors row.
Line doc not touched: this review pushes nothing to the branch, and `release.md` is at its limit.
For the owner: the three gaps are closed and each was shown necessary by breaking it on purpose; you can follow the guide on a real host. One check in the robot's proof was written so it could not fail; the guide is right, and a one-line fix to the proof is queued.
