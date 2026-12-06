state: done
started: 2026-12-06 05:21 UTC
heartbeat: 2026-12-06 05:24 UTC
by: LSbqtEgR
outputs: findings here; CI-RELEASE-TRIGGER-FIX and CI-RELEASE-TRIGGER-FIX-REVIEW appended to docs/queue-2026-11-30.md; nothing pushed to claude/ci-release-trigger; not merged
## Resume
Done. Nothing to resume. (Claimed 05:21, 16 minutes after CI-RELEASE-TRIGGER's done at 05:05; the reviewed branch had not moved
since 04:48.)
## Result

Reviewed `claude/ci-release-trigger` at `7c6f83612` against its base `claude/release-2026-12-07` `972b5fe3b` (the merge base), blind:
two commits, `.github/workflows/gate.yml` one line (`0492a60ae`) and the line doc's entry (`7c6f83612`). Nothing else touched.

1. **Held (*measured*, GitHub API, 05:25 UTC).** The YAML parses; `on.push.branches` gains `'claude/release-*'`. Run 47609948165:
   event `push`, branch `claude/release-ci-probe`, sha `0492a60ae`, `gate` success 04:47:53-05:03:56, `deploy` success
   04:47:53-04:52:17. Zero push runs on `claude/release-2026-12-03`, `-04`, `-07`. The retired-base counts hold exactly:
   `claude/av1-unified-mainbase` 9 open, none carried; `claude/core` 12, none carried; `claude/unified` 10 (411 412 424 438 carried);
   `claude/eval-release` 4 (481 483 484 carried, 473 not); carried checked with `git merge-base --is-ancestor` on each PR's head.
   Keeping the four bases is right: dropping one turns the gate off for open PRs.
2. **B1 (blocker).** `README.md` §Quick start: *"The same gate runs in CI, `.github/workflows/gate.yml`, on every pull request into
   `claude/av1-unified-mainbase` and `main` and every push to them"*. It was already short of the three later bases; the change
   moves the trigger list and leaves the one sentence a reader learns it from untrue (CLAUDE.md §Docs, *Keeping it true*).
3. **B2 (blocker).** The Result's *"a push there ran nothing and every release was checked only by hand"* is not so. The full gate
   ran on each release branch through its PR into `main`, event `pull_request` (API, `actions/runs?branch=`):
   `claude/release-2026-12-03` 4 runs (2 success, 2 cancelled), `-04` 3 (2 success), `-07` 8 (2 success, 1 failure, 5 cancelled).
   The control counted push runs only. What the push trigger adds: a run before a release's PR exists, and a run of the branch's own
   tip (a PR run checks its merge with `main`). The value is smaller than told; the change still stands.
4. **M1 (minor, the owner's).** The glob matches 19 branches on origin, 3 of them dated releases; the other 16 are row branches
   (`claude/release-next`, `-next-fix`, `-port-378`, `-ws-switch-merged-2`, `-ci-probe`, ...). A push to any of them now runs both
   jobs (about 16 min of runner). The brief says "a dated release branch": `'claude/release-20[0-9][0-9]-*'` would match only those
   (GitHub's filter syntax has `[]` ranges; *theory*, not run).
5. **M2 (minor, *derived* from `concurrency: gate-${{ github.ref }}`).** A push to a release branch with an open PR into `main` now
   starts two full runs (refs/heads/... and refs/pull/N/merge are different groups), neither cancelling the other.
6. **M3 (minor, confirmed).** `on.pull_request.branches` lacks `claude/release-*`: PRs 498 to 502 into `claude/release-2026-12-07`
   (5 today, the Result said 4) and 495, 496 into `-04` show 0 check runs on their heads. The merge rule asks the gate green on the
   merged tree; today only a local gate gives it.
7. **Not checked.** No run on a real dated release branch (none was pushed since); no local gate (the diff is a workflow line).

Fixtures and limits: the GitHub API's view of `dary-dc/wt-pacs` at 05:25 UTC (open PRs read in two pages of 100, 109 open); one
probe run; no workflow run of my own.

**For the owner, in plain words.** The change is right and small: pushes to the release branches now run the project's checks on
GitHub. Two things block it, both words. The README still says the checks run only for `main` and one old branch, and the
original write-up told you releases were "checked only by hand" before; they were not: each release's pull request into `main`
ran the full checks (the green ticks you saw on PRs 487, 493, 494). What the new trigger adds is a check before that pull request
is opened and a check of the branch exactly as it stands. Three choices are yours, none blocking: the pattern also catches sixteen
working branches whose names start with "release-" (a tighter pattern catches only dated ones); a release with an open PR now runs
the checks twice per push; and the fix PRs into a release branch still get no checks at all, which is the larger gap (one more word
in the pull-request list closes it).
