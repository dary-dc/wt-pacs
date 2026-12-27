# OPEN-PRS-AFTER-GATHER-13-FIX: checks (measured, 2026-12-27 02:30 UTC, git and the REST API in a cloud container)

* `table.py . .` on the new inputs: 406 rows; close now 157, close once 999 is merged 45, keep 147, app 57 (disjoint, 406).
* The review's `anc.py` on the new lists: `('close_now', 0, 0)` 54 (heads ancestors of `2c2fc1849`), `('close_now', 1, 1)` 103
  (close on a reason), `('close_999', 0, 1)` 45 (ancestors of `f85ee6319`, not of the release). Was 54 / 106 / 45: 739, 744, 775 left.
* No *Close now* line names an open PR that is not itself listed to close (script over `rows.md` and `open.json`): none.
* No *Keep* line with step "none" and no owner: the only "none" left is 702's "none until on demand is a goal (the owner)"
  and 1033's "none; close when DEPLOY-READY has read it" (a row).
* Mutant: the condition loop in `table.py` cut (`if not late: break` to `break`, the old `startswith` alone): 739, 744, 775
  are back in *Close now* (172 there, with 1033 and the eleven "close once 1044 is merged").
* `MERGED`: 854 and 861 `closed, merged=true` by `gh api repos/.../pulls/<n>`; 632 open.
