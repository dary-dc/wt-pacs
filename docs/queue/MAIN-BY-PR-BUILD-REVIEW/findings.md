# MAIN-BY-PR-BUILD-REVIEW: findings (2026-12-24)

Blind review (§Reviews, code) of PR 784, `claude/main-by-pr` `42aa9472b`, against its brief and
`docs/deploy/evidence/main-by-pr.md` §5–§6 (option (b), PR 578). The build's status file names session `5sgngt9E`; this one `aYdwQS8Q`.

## What was checked, and how

* **Brief against build.** `deploy/name-main-images.sh` does (b) as written: the release commit with `main`'s tree, the
  five names `image.yml` makes (`wt-pacs-server` `<sha>`, `-dev`, `-stats`; `wt-pacs-web` `<sha>`, `-dev`), each copied with
  `docker buildx imagetools create`, nothing rebuilt, no match exits 1 naming what is missing and naming nothing. `deploy.sh`
  pulls `$registry/$image:$commit` (lines 68–70): the prod names are among the five. Nothing outside the brief changed: the
  nine files are the script, its test, the workflow, the gate's one line, `deploy/README.md`, the design merged from PR 578,
  `docs/deploy/design.md` (new), its evidence §8 and raw rows, and the release line doc.
* **Claims rerun** (this container, at the merged tree `367b67589`): `deploy/name-main-images_test.sh` 7/7 ok; the deploy
  step's other five tests pass; `scripts/comment_budget.sh` ok; every line doc within 12 288 bytes.
* **Mutants redone** (each a one-place edit of the script, the test run, the script restored):
  tree match dropped 2 FAIL; image check dropped 3; `-stats` dropped 2; source and target swapped 2; stop at the first
  tree match 2 — the build's five, the same counts it gives. Added: `wt-pacs-web:-dev` dropped 4; the `absent` test
  ignored 3; the refusal's `exit 1` made `exit 0` 2; `^{commit}` peel dropped 0 (equivalent: `git rev-parse` of a commit
  id prints it either way). 8 of 9 killed, the ninth equivalent.
* **The show run** 51473050680 (`main-images-show`, head `aabf74df3`, success) read; the raw rows say what §8 says
  (lines 104–135 of `show-2026-12-24.txt`: five equal digests, exit 0; two refusals, exit 1, nothing named).
* **Required checks.** The eight names of PR 784's body item 4 equal the check-run names CI reports on `claude/release-v0`
  `f893d7743` (`gh api …/commits/f893d77…/check-runs`, 2026-12-24): `manifest`, `gate (product)`, `gate (lab)`, `deploy`,
  `image (ubuntu-24.04, amd64)`, `parts`, `image (ubuntu-24.04-arm, arm64)`, `server-tests-arm64`.
* **The merged tree's gate** (owed by the build): `claude/release-v0` `f893d7743` + `claude/main-by-pr` `42aa9472b`, no
  conflict, pushed as `claude/release-main-by-pr-review` `367b67589`; CI's gate run 51474358051 on it: success, every job (`parts`, `gate (product)`, `gate (lab)`, `gate (native)`, `deploy`).
  `scripts/gate.sh --quick --brief` here stops at its prerequisites (no WASM client build in this container), as the build said.
* **Simpler form looked for.** The script is 30 lines and one loop; `git rev-list` in place of `git log | awk` is the same
  length. (c), the lookup in `deploy.sh`, is the design's rejected option, not a simpler (b). None found.

## Findings

No blocker: the code does what the brief and design say, each check reruns, each mutant dies.

* **M1 · item 4's required checks do not match the gate's dynamic matrix** (read, and **theory** for the matrix case).
  `scripts/gate-parts.sh` makes `gate (lab)` and `gate (native)` only when the change's diff touches their paths (its
  lines 7–16); CI run 51474358051 has `gate (native)`, `f893d7743`'s runs have none. GitHub's
  *Troubleshooting required status checks* (`docs.github.com/api/article/body`, fetched 2026-12-24), verbatim:
  "A workflow is skipped by path filtering, branch filtering, or a commit message | Associated checks stay in a "Pending"
  state and block merging | Avoid requiring workflows that can be skipped." **Theory**: a matrix leg that is never made is
  the same case, so (1) a release PR whose diff from `main` touches no lab path waits on `gate (lab)` until the admin
  bypass merges it, and (2) `gate (native)`, not listed, can fail and the PR still merge. Action, the owner's click with
  it: in item 4, either drop `gate (lab)` and accept (2) for both legs, or (simplest that keeps both) one job in `gate.yml`
  that `needs: gate`, runs `if: always()` and fails unless every leg succeeded, required in place of the three `gate (…)`
  names. A release PR touches `server/`, `client/` or `deploy/` in practice, so (1) is rare; (2) is the one that matters.
* m1 · a partly named commit. If one `imagetools create` fails after another succeeded (`set -e`), `main` holds some of
  its five names; `deploy.sh` still refuses (it pulls each image, exit 3) and a rerun of the job completes it. Not a defect
  to fix; one clause in `deploy/README.md` would say it.
* m2 · `deploy.sh`'s refusal (line 70) says "`.github/workflows/image.yml` has not built it" also for a `main` commit,
  whose images come from `main-images.yml`. Wording.
* m3 · in the show run all five stand-in sources are one busybox index (one digest), so the real registry cannot show
  that each name maps to its own kind; the stub test does (its second check, and the swap mutant). Already within §8's limits.

ready to merge: claude/main-by-pr, 42aa9472b (M1 is the ruleset's list, not the code; fix it in PR 784's body before the click).

## In plain words, for the owner

The job is right: when `main` moves it finds the release commit with exactly `main`'s files and gives its images `main`'s
name, rebuilding nothing, and refuses otherwise; every test was run again here and every deliberate break of the code was
caught. One thing to change before you click the ruleset: the gate splits itself into parts that only run when their
files changed, and GitHub waits forever for a required check that never runs, while an unlisted part can fail without
stopping the merge. Either list fewer gate checks, or add one small "all gate parts passed" job and require that instead.

## The line doc

`docs/lines/release.md` is 12 264 bytes on the merged tree (limit 12 288); this review's line went on
`claude/release-main-by-pr-review` `89a5432e4` by cutting the build's "Owed" clause, within the size. The gated commit stays `367b67589`.
