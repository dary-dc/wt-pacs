# RECEIVER-OVERRUN-SENDS-FIX-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`), 2026-12-26, of `claude/receiver-overrun-sends` at `775e1cb93`
(draft PR 958 into `claude/release-v0`), the fix `bcf6b4235` and its line doc, written by session `UnMqRsMN`; this reviewer
wrote neither the study, its first review, nor the fix.

## Checked, and held

* **Nothing else changed.** `git diff --stat 2cb4e2ca1 775e1cb93`: two files, `docs/transport/evidence/sends-to-a-receiver-behind.md`
  (5 lines) and `docs/lines/transport.md` (one row's status cell). Nothing under `lab/`, the workflow or the rows; §1–§3 untouched
  (the only hunk above §4 is the opening's input line).
* **B1 closed as asked.** The opening's relative link is now `` `docs/native/evidence/computer-receive-cost.md` §5.1 (on
  `claude/computer-receive-cost` at `6faa7cbba`, PR 922) ``. `scripts/check_links.py` at `775e1cb93` here lists no link on the page
  (its three lines are the shallow clone's removed files, as the first review found).
* **m1 closed.** §4 reads `rmem_default` 1 048 576; all 21 rows of `lab/overrun-sends/rows/linux-864f53d43-counted-yes.jsonl` say
  `"rmem_default": "1048576"`.
* **m2 closed.** §6's sentence is marked *theory*, "should not be affected; none was measured".
* **CI's gate green on the fix's commit** (read by `gh api`, run 51938856782 on `775e1cb93`): `gate (product)`, `gate (lab)`,
  `deploy`, `parts`, `gate-passed` all `success`. PR 958 open, draft, base `claude/release-v0`, mergeable state `clean`.
* **Merged tree.** `claude/release-v0`'s tip is an ancestor of `775e1cb93`; `docs/lines/transport.md` is 12 267 B of 12 288.

## Blockers

None.

## Minors

* **m1.** The opening's backticked path now breaks its line early ("§5.1 (on" alone at the end of line 4); wording only, for the
  row that gathers minors. The first review's m3 (`9072a2d51` for "copied unchanged") stays as it said: not to be fixed by a push
  under the workflow's `paths`.

ready to merge: claude/receiver-overrun-sends, 775e1cb93
