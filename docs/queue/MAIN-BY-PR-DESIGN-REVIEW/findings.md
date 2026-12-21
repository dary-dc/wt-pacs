# MAIN-BY-PR-DESIGN-REVIEW: findings

A blind review of PR 578 (`claude/main-by-pr-design` `f97866294`, into `claude/release-v0`), 2026-12-21 00:49-01:20 UTC,
by a session that wrote none of it. Not merged: the owner reads the design first.

## What was checked, and holds

* **Every GitHub quote re-fetched** 2026-12-21 from `docs.github.com/api/article/body` (six pages) and compared after
  whitespace folding: all 14 present verbatim. Two differences of form only: the `--no-ff` quotes drop the pages' link
  markup around "the `--no-ff` option"; "Restrict updates: If selected, …" joins a heading (`## Restrict updates`) to its
  body. The merge-queue quote is absent from the article body and present on the rendered page, as the evidence says.
* **Repository claims, at the branch:** `image.yml` triggers (`push: [claude/release-v0]`, `workflow_dispatch`), the
  `manifest` job's `needs: [image, server-tests-arm64]`, the default shallow checkout (so (b) needs history);
  `deploy.sh` `on_branch`, the exit-3 refusal, the hand-over to the target's own `deploy.sh`; `Containerfile` line 51's
  unpinned `apt-get install openssl`, bases pinned by digest, `--locked`, `npm ci`; `gate.yml` on PRs into and pushes to
  `main`. True.
* **API, re-read:** ruleset 29030190 `main` active on `~DEFAULT_BRANCH`, rules `deletion`, `non_fast_forward`, `update`,
  bypass `RepositoryRole` 5 `always`; `protect main` disabled; owner a `User`; all three merge methods on; `main` =
  `claude/release-v0` = `0318beb2d`, tree `efa504dae`. True.
* **CI times re-derived** (same method, last 30 successful runs, 01:05 UTC): `image.yml` 4.8 / 5.7 / 6.7 min, `gate.yml`
  16.2 / 18.0 / 41.0 (the evidence: 18.3; the window moved by a run or so). Holds.
* **§3 re-shown** (throwaway repository, git 2.43): `--no-ff`, `--squash` and `rebase --force-rebase` of a branch onto its
  ancestor base all give the tip's tree. This also settles §3's **theory** line on rebase for that case.

## B1 (blocker): "the PR merges with any method" fails from the second release on, under squash (shown) and likely rebase

§6 recommends (b) with "the PR merges with any method". `claude/release-v0` is long-lived: it is merged into `main`
release after release. **Shown** (throwaway repository, 2026-12-21): base `v1`; the release changes a line to `v2`,
squash-merged into `main`; the release then changes the same line to `v3`; the second `git merge --squash` stops with a
conflict (`UU a`). A squash leaves the release's commits off `main`, so every later PR merges from the old base and
re-applies changes `main` already holds in another commit. With `--no-ff` the same sequence merges cleanly and `main`'s
tree equals the release tip's. **Theory**: rebase and merge, which "creates new commit SHAs" always, leaves `main` the
same way off the release's history; whether GitHub's rebase skips the already-applied commits was not tried. Effect on
(b): each conflicting release PR either blocks on the button or, resolved by hand, can leave a tree no release commit
has, and the copy refuses. **Fix:** require the merge-commit method in §4's ruleset ("Optionally, you can require a
merge type of merge, squash, or rebase", already quoted) and say why in §5/§6 and `design.md`.

## M1: "the tested bytes" overstates what CI tests on the images

§5 (a) "not the tested image", (b) "the layers … are the ones `server-tests-arm64` and the lab-module check passed on".
**Read**: `server-tests-arm64` runs `cargo test --locked -p series-server` on a fresh checkout, not in or on the image; the
gate's `deploy` job builds its own images (`docker compose … build`) and checks those, which are never pushed. The pushed
images' only check in `image.yml` is the absence of lab modules in the prod web image. So (b)'s gain over (a) is
*the same bytes the release already ran* (on the release's deploy, and any check made there), not bytes CI tested; (a)'s
loss is a second build that may differ (line 51), not an untested one versus a tested one. The ranking may stand; the
reason given does not, and `design.md`'s "not the tested bytes" carries it.

## M2: "Rarely (today: once, PR 566)" miscounts what decides the recommendation

**Read** (`GET pulls?state=closed&base=main`, 2026-12-21): PRs merged into `main` from branches other than a release in
the release's last week: 528 (`claude/usage-settings`, 12-16), 532 (`claude/start-worker`, 12-16), 534
(`claude/settings-cap`, 12-16), 566 (`claude/start-schedule`, 12-17). Four in two days, the worker's own tooling. The
evidence makes this the deciding input ("how often `main` takes a change that did not come through the release") and
then reads it as rare. Either these move to the release branch's flow (a rule for the queue's tooling, the owner's
call), or "often" holds and §6's own answer is (b) with (a) as fallback, or (b) with "merge `main` into the release
first" made a step of every release.

## M3: (c)'s cost "the first deploy of a `main` commit only works once a release containing the lookup is deployed" is wrong

**Read** (`deploy.sh` lines 55-59, `deploy/README.md` §From an empty host to the internet): for a commit not behind the
clone's `HEAD`, the running `deploy.sh` hands over to the target commit's own `deploy.sh` before any `docker pull`. A
`main` commit whose `deploy.sh` holds the lookup therefore runs the lookup on its first deploy. (c)'s remaining costs
(the registry never names `main`'s commit; the lookup on the host; a rollback to a commit whose script lacks it) stand.

## Minors

* **m1** §1: "`<commit>-stats`" is pushed for `wt-pacs-server` only (`image.yml`, the `manifest` job's last line), not
  for `wt-pacs-web`; (b)'s copy list is `<sha>` and `<sha>-dev` for both images and `<sha>-stats` for the server alone.
* **m2** (b) on a push to `main` races the release's own image run if the release PR is merged before that run ends; the
  copy then finds no images. §4 makes the image checks optional; under (b) they are required, or the copy job waits.
* **m3** `docs/deploy/` is a new subject with `design.md` and no `design.html` (CLAUDE.md §Docs); fine for a design
  nothing builds yet, worth a line saying so.

## Fixtures and limits

GitHub's docs as served 2026-12-21 01:00 UTC; the ruleset, PRs and runs through this session's token that hour; the
merge behaviour on two throwaway repositories (one file, git 2.43, local merges, not GitHub's merge button); no ruleset
was changed, no workflow run, nothing pushed to `main`.

## In plain words, for the owner

The design's facts check out: every GitHub quote is there word for word, the files and the ruleset say what it says,
and the CI times reproduce. Its idea, giving the release's images a second name for `main`'s commit, is sound. One
thing breaks it as written: it says any merge button will do, but the squash button (and probably rebase) makes `main`
drift from the release branch, so the second release's PR already conflicts and the copy finds nothing to copy. Allowing
only "Create a merge commit" fixes that. Two reasons are also off: the images were never tested as images, only the
source was, so (b) keeps "the bytes you already ran", not "the tested bytes"; and `main` took four changes of its own
last week, not one, which is the very thing the design says should decide between copying alone and copying with a
rebuild fallback.
