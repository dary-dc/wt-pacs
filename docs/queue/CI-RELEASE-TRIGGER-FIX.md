state: done
started: 2026-12-06 05:46 UTC
heartbeat: 2026-12-06 05:47 UTC
by: i7GDKqaU
outputs: claude/ci-release-trigger 8c5770f03 (9a8384e7c README.md, 8c5770f03 docs/lines/release.md), from 7c6f83612; docs/queue/CI-RELEASE-TRIGGER.md corrected in place on claude/work-ledger; no PR; not merged
## Resume
Done. Nothing to resume.
## Result
* **B1 closed.** `README.md` §Quick start now reads: "The same gate runs in CI, `.github/workflows/gate.yml`, on every pull
  request into and every push to `main` and the older integration branches the workflow lists, and on every push to a
  `claude/release-*` branch". The paragraph re-wrapped; nothing else in it changed.
* **B2 closed.** `docs/queue/CI-RELEASE-TRIGGER.md`'s "and every release was checked only by hand" struck through in place,
  the correction beside it. Numbers re-read (*measured*, GitHub API `actions/runs?branch=`, 05:47 UTC), all event
  `pull_request`, workflow `gate`: `claude/release-2026-12-03` 4 (2 success, 2 cancelled; the PR, 487, merged so the API
  no longer links it), `-04` 3 (2 success, 1 cancelled, PR 493), `-07` 8 (2 success, 1 failure, 5 cancelled, PR 494).
  They match the review's counts exactly. What the push trigger adds is now said there and in the line doc: a run before a
  release's PR exists, and a run of the branch's own tip (a PR run checks its merge with `main`).
* Line doc `docs/lines/release.md`: the CI-RELEASE-TRIGGER entry gains that clause; a CI-RELEASE-TRIGGER-FIX entry added.
* Not touched: `gate.yml`, and the minors M1 to M3 (the owner's, by the brief).
* Checks: `scripts/check_links.py` and `scripts/comment_budget.sh` pass on the branch; the full gate not run (two prose
  files changed). The branch push itself does not run CI (its name is outside `claude/release-*`).
* Fixtures and limits: the GitHub API's view of the repository at 05:47 UTC; no workflow run of mine.

For the owner, in plain words: the README now tells the truth about where GitHub runs the checks: every pull request into
and push to main and the old integration branches, plus every push to a branch named claude/release-something. The earlier
write-up said releases had been "checked only by hand"; that was wrong, and it is now struck through with the correction
beside it: each release's pull request into main ran the full checks (4, 3 and 8 runs on the three release branches). The
new trigger adds a check before the pull request exists and a check of the branch exactly as pushed.
