state: done
started: 2026-12-06 04:46 UTC
heartbeat: 2026-12-06 05:04 UTC
by: LdUNo7da
outputs: claude/ci-release-trigger 7c6f83612 (0492a60ae gate.yml, 7c6f83612 line doc), from claude/release-2026-12-07 972b5fe3b; probe branch claude/release-ci-probe at 0492a60ae; no PR; not merged
## Resume
Done. Nothing to resume.
## Result
* Change (*measured* below): `.github/workflows/gate.yml` adds `'claude/release-*'` to `on.push.branches`, one line, commit 0492a60ae.
* Shown: the same commit pushed as `claude/release-ci-probe` (04:47 UTC) started push run 47609948165: `deploy` success
  (04:47-04:52), `gate` success (04:47-05:03, scripts/gate.sh in full on the runner). Control: the API lists 0 push runs ever on
  `claude/release-2026-12-07`, `claude/release-2026-12-04` and on `claude/ci-release-trigger` (a name the glob does not match).
* Retired bases NOT dropped: each is still the base of open PRs that no release branch carries (heads checked with
  `git merge-base --is-ancestor` against `claude/release-2026-12-07`): `claude/av1-unified-mainbase` 9 open (379 309 217 205 193 96
  40 39 37, none carried); `claude/core` 12 open (382 367 363 355 351 349 337 336 330 328 303 265, none carried); `claude/unified`
  10 open (not carried: 420 409 408 406 405 404; carried: 438 424 412 411); `claude/eval-release` 4 open (not carried: 473; carried:
  484 483 481). Dropping a base turns off the gate for those PRs; closing them is PR-BASES's, with the owner's yes. Once they are
  closed, the four names can go from both lists in one commit.
* Found, not changed (outside the brief): `on.pull_request.branches` does not list `claude/release-*`, so the 4 PRs open into
  `claude/release-2026-12-07` get no CI on their own; adding it is one more word, the owner's or a follow-up row's call.
* Gate: the full gate ran in CI on the change (above); not run locally (the diff touches only the workflow file).
* Left behind: branch `claude/release-ci-probe` (never deleted by rule); it matches `claude/release-*` but is not a release:
  RELEASE-V0-GATHER and PR-BASES should ignore it; the owner may remove it.

For the owner, in plain words: GitHub runs the project's checks (the "gate" and the deployment image) only for branches named in
the workflow file. The dated release branches, where each release is gathered before it reaches main, were not named, so a
push there ran nothing ~~and every release was checked only by hand~~ (corrected 2026-12-06 by CI-RELEASE-TRIGGER-FIX: each release
was checked in CI through its pull request into `main`, event `pull_request`, *measured* by the API's `actions/runs?branch=` at
05:55 UTC: `claude/release-2026-12-03` 4 runs, 2 success and 2 cancelled; `-04` 3 runs, 2 success and 1 cancelled, PR 493; `-07` 8
runs, 2 success, 1 failure and 5 cancelled, PR 494; the control above counted push runs only). Now any branch called
`claude/release-<something>` runs both checks on every push, which adds a run before a release's pull request exists and a run of
the branch's own tip, where a pull-request run checks its merge with `main`. I proved it with a throwaway branch of that name: both checks ran and passed in 16 minutes. The four old
integration branches stay in the list for now, because 35 open PRs still point at them and would lose their checks; once
those PRs are closed, the names can be removed.
