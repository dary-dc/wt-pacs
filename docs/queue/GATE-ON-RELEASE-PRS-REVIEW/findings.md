# GATE-ON-RELEASE-PRS-REVIEW: findings, 2026-12-25

Blind review of PR 849 (`claude/gate-on-release-prs` at `850e867ae`, into `claude/release-v0` at `2b7610d05`). The reviewer
wrote none of the work.

## The change, read

`gate.yml`'s `on:` block is the only workflow change: `pull_request` and `push` both `[claude/release-v0, main]`. No other
workflow on the release names a `claude/release-*` branch: of the 25 workflow files, only `image.yml` names a release branch
(`push: [claude/release-v0]`). `gate-parts.sh` reads no branch name. The simpler form was looked for: nothing smaller does the job.
PRs into any branch were rejected for a stated reason (runner time; the gate runs against the wrong tip), and the review agrees.

## Claims rerun (measured, GitHub's API, 2026-12-25 02:20 UTC)

* Run 51696467482 (`pull_request`, 5eca22ce1): cancelled, with only `parts` finished. Run 51696640317 (`pull_request`, f24dc6985,
  a README-only push): cancelled, and all three legs started. This matches "parts from the PR's whole diff", because the
  whole diff holds `gate.yml`, which both the lab regex and the native regex match.
* Run 51697083194 (850e867ae): attempt 1 has `gate (product)` failure. Attempt 2 has all five jobs success. The commit's
  check runs read success on every job. The red was in the release's code (FILL-NOT-ASKED-AGAIN-FLAKE, already appended).
* The base's `gate.yml` lists no `claude/release-v0`, yet the PR's runs started. So the trigger list is read from the merge commit, as claimed.
* README §5 sentences checked against the YAML. Concurrency for `pull_request` is `gate-<ref>-pull_request`, cancel on.
  For `push`, the group holds the sha, so a push run is never cancelled. `pull_request`'s default types do not include `edited`.
  So the retarget sentence holds.
* The procedure's sentence is on the ledger ("CI's gate runs on the draft PR into `claude/release-v0` (2026-12-25): no
  copy of a branch is pushed to start it.").

## Copies, sampled

`copies.md` lists the same 87 copies `git ls-remote` gives, besides `claude/release-v0`. One more ref, `claude/release-gather-7`,
appeared after it (01:52 UTC). It is a gather branch with its own PR 854 into the release, not a copy.
14 rows were drawn with a seeded `shuf`. Containment was recomputed at `2b7610d05` (`merge-base --is-ancestor`, `branch -r --contains`
minus copies, `rev-list --count --cherry-pick --right-only --no-merges`). All 14 match: 9 in the release, 3 in a living branch, 2 in no other
branch with unique counts 5 and 12, as listed. Totals 53/17/17 recounted from the table.

## Paths by which a red change still reaches the release

Scope: GitHub's behaviour from its docs (sourced) and the repository's settings as the API shows them. Nothing was pushed to test them.

1. **No required check on `claude/release-v0`.** `branches/claude%2Frelease-v0` reads `protected: false`. The rulesets are `main`
   (active) and `protect main` (disabled). So a PR into the release can be merged with its run red, pending or absent, and
   absence looks like "not yet". A PR that edits `gate.yml` runs under its own edited workflow (the merge commit's, shown
   above). A PR that drops the trigger would get no run at all.
2. **Skip markers.** GitHub, verbatim: "Workflows that would otherwise be triggered using `on: push` or `on: pull_request` won't be
   triggered if you add any of the following strings to the commit message in a push, or the HEAD commit of a pull request:".
   Measured: 3 commits in the release's history carry `[skip ci]` or a like marker (e.g. `2d194d39f`, `d1b5d1c1e`, raw rows on row branches).
   A PR whose head commit is one of these, or a push to the release that holds one, gets no gate run.
   GitHub, verbatim: "If a workflow is skipped due to path filtering, branch filtering or a commit message (see below), then checks
   associated with that workflow will remain in a "Pending" state." and "A pull request that requires those checks to be successful
   will be blocked from merging." So a required check closes path 2 for PRs as well.
3. **Seen only after landing.** Two cases reach the release before any run reads them:
   * a direct push or local `--no-ff` merge to the release, which is how the coordinator merges;
   * a PR merged green on a base that has moved since.
   Both are read by the push run on the release afterwards, so they are not unseen. `image.yml` publishes the images on that
   same push without waiting for `gate`.

None of these is introduced by PR 849: each existed before it, with worse coverage. PR 849 closes what its brief named.

## Verdict

No blocker in PR 849. It is ready to merge: `claude/gate-on-release-prs`, `850e867ae` (not merged here; the coordinator merges
at the owner's word). Paths 1 and 2 close together with one repository setting that no session can make (`branches/.../protection`
answers 403 here). That setting is a ruleset on `claude/release-v0` requiring 793's `gate-passed`. It is appended as RELEASE-REQUIRES-GATE
(**the owner's**) with its check row.

Minors (for the end-of-file gathering row):
* m1: some instructions still tell a row to push a `claude/release-*` copy. They are network-change §Merges ("CI's gate runs
  on a push to a branch named `claude/release-*`"), `coordination.md:395`, and the briefs of WEB-HOST-TUNNEL-READER and
  APP-SHELL-PHONE-CELL-FIX. Once 849 lands, such a copy gets no run. This file's 12-25 rule overrides them.
* m2: 17 open PRs are stacked into `claude/release-*` bases other than the release (`release-gather-2` ×4, `release-2026-12-07`
  ×5, …). Their bases lose push runs after 849 lands, as README's stacked-PR sentence says. Nothing to do.
* m3: `copies.md` is a snapshot. Note `claude/release-gather-7` in it if it is ever refreshed.
