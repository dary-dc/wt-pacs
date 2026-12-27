# STUDY-PAGES-GATHER-REVIEW: findings (2026-12-27, blind)

Reviewed `claude/study-pages-gather` `e1958e29d1` (draft PR 1047 into `claude/release-v0`) against its brief and plan.

## Checks (each rerun here)

* **Blobs.** `git rev-parse <head>:<path>` against the branch: 524 `docs/design/exact-behind-fill.md` (`050087d5b`),
  794 `docs/proposals/next-simplifications.md` (`90f00f177`), 876 `docs/what-the-tests-reach.md` and its ten files under
  `docs/what-the-tests-reach/` (`8fc21da34`): all equal.
* **Scope.** `git diff --stat f85ee6319 e1958e29d1 -- . ':!docs'`: empty. Base `f85ee6319` is an ancestor; so is
  `claude/release-v0` `2c2fc1849e`.
* **Citations changed** (five, in `exact-frame-behind-the-fill.md`, `one-downloader.md` ×2, `what-the-page-shows-on-failure.md`,
  `paths-inventory.md`): each relative link resolves to a carried page; no citation of the three pages by branch is left
  outside `docs/queue/`. The one citing `what-the-tests-reach.md` "as at `b32070028`": the page and its folder are
  unchanged from `b32070028` to the carried head `8fc21da34` (`git diff --stat` empty).
* **Links.** `scripts/check_links.py`: 3 unresolved at `f85ee6319`, the same 3 on the branch and on the branch merged
  `--no-ff` onto `claude/release-v0` `2c2fc1849e` in a scratch tree. Line docs on that merged tree: none over 12 288 bytes.
  Comment budget ok.
* **Left-out reasons.** With all fifteen PRs' pages present (`7f1a41f2e2`), `check_links.py` gives 61 unresolved; each of
  420, 497, 519, 646, 658 (both pages), 777, 785, 826, 945 and 762's `switches-how-often.md` has its own; 762's
  `switch-cases.md` links that page. 397: six of thirteen have their own (`av1-chips`, `av1-hardware-unchecked`,
  `content-crop`, `htj2k-lossy`, `htj2k-software`, `new-options`); `README`, `av1-software`, `gpu-compute-decode`,
  `htj2k-preview`, `hw-inverted`, `other-codecs` link those, and `route-policy` links `README` and `htj2k-preview`: holds.
  753: `first-version.md` rule 5 at `377388818` says "An owed ask stays owed and fails by name after the last try";
  `docs/ARCHITECTURE.md` §Re-dial and re-issue on the branch says "nothing owed is failed by the re-dials (*changed
  2026-12-26*: after `tries` dials every owed frame was failed" — a contradiction, holds; `network-callback-times.md:10`
  cites the page at `e7f5e5df7`, as stated.

## Blockers

None.

## Minors (no fix row; for the gathering row)

* **m1.** The PR body says "CI did not run"; CI's gate is running on PR 1047's head (`gate (lab|native|product)`, `deploy`
  in progress at 02:15 UTC, `parts` green). Whoever merges reads those runs first.
* **m2.** PR 1047's diff into `claude/release-v0` also carries gather 13 (210 files outside `docs/` on the scratch merge),
  since the branch starts from `claude/release-gather-13`: merge gather 13 first, then this one.
* **m3.** `docs/lines/release.md`'s trim dropped the "(12-25)" date of gathers 7, 9, 10.

ready to merge: claude/study-pages-gather, e1958e29d1
