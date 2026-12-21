# RELEASE-MINOR-FIXES-FIX-REVIEW: findings on PR 580 after the fix

Blind review, 2026-12-21, of `claude/release-minor-fixes` at `bdf9ac275` (one commit on `22729b828`, the reviewed tip) against
RELEASE-MINOR-FIXES-FIX's brief and `docs/queue/RELEASE-MINOR-FIXES-REVIEW/findings.md`.

## Blocker

None.

## Checked

* **B1 closed.** `docs/lines/release.md` 12 159 bytes at `bdf9ac275` (cap 12 288). The commit changes that file only
  (2 insertions, 5 deletions): the five finished 12-18 fixes become one line naming PRs 567, 568, 569, 571 (its four
  minor findings still named open) and 572, pointing to `git show 22729b828:docs/lines/release.md`; no open PR or row
  dropped (PRs 573, 574, 580 stay named).
* **CI on `bdf9ac275`**, Actions run 50828060277, read here by `gh api`: `gate` job 156867806420 success, its log
  "line docs within 12 288 bytes" and "GATE OK in 790 s"; `deploy` job 156867806882 success, its telemetry step runs
  `check --kept 1` and `check --kept 1 --who` and logs "ok: ?telemetry=1 hidden before the host answered whether it keeps
  reports: sent at the hide (1 sends before it)" and "ok: the step left for cine keeps no wait, cine's paint of its frame
  not its picture: [3370,2,null]".
* **m1 answered**: `docs/queue/RELEASE-MINOR-FIXES/runs.md` says the output was not kept and what stands in its place.
* `claude/release-v0` was at `0318beb2d`, PR 580's base, so no conflict; the merged tree equals `bdf9ac275`'s.

## The merge, as it landed

Merged `--no-ff` locally (`7ce352100`), but a `git pull --rebase` before the push linearised it: `claude/release-v0`
fast-forwarded to `bdf9ac275`, then two commits on `docs/lines/release.md` line 91 (PR 580 merged; its merge point),
tip `f76188be3`. No merge commit records PR 580; the content is the reviewed tree plus that one line. Not forced back.

Fixtures: CI's, the contract's grey 16-bit series on GitHub's runner, headless Chromium, loopback, nothing timed. The local
gate was not run (this container stops at the WASM prerequisite); CI is the gate.
