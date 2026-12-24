# BY-HAND-REPORTS-IN-SERVER-FIX-REVIEW: findings (2026-12-24)

Blind review of PR 818's fix (`claude/by-hand-reports` `af18cf444..074686030`: `182f4c1ab` the fix, `074686030` the line doc),
against BY-HAND-REPORTS-IN-SERVER-FIX's brief and plan. Fixtures: this container's shallow clone; GitHub's runners for CI's gate.

## Holding (measured)

* **Scope.** `git diff --stat af18cf444 074686030`: `docs/design/deploy-from-zero/server-alone.md` (1 line, 230) and
  `docs/lines/release.md`; `scripts/check_links.py` untouched. The line adds "(removed by PR 795)", the brief's plan word for word in form.
* **The named PR.** `gh api repos/dary-dc/wt-pacs/commits/2b6c75c54`: `deploy/nginx/visit-report.conf` `removed`; its pulls list PR 795.
* **Claim rerun.** `claude/reports-in-server-build` has not moved (`6280cb2bf`). Merge of `074686030` onto it, `e3654ac54`
  (pushed to `claude/release-by-hand-reports-fix-review`): `python3 scripts/check_links.py` reports no line of `server-alone.md`; 3
  unresolved, the same 3 as on the base `6280cb2bf` in this shallow clone (`docs/av1/queue.md:180`, `docs/cloud-queue.md:9`, `:230`).
* **Mutant redone.** On `e3654ac54` with " (removed by PR 795)" deleted: `PATH docs/design/deploy-from-zero/server-alone.md:230:
  \`deploy/nginx/visit-report.conf\`` comes back. Killed.
* **CI on the fix's merge.** Run 51607013910 on `8a184d6ea` (`182f4c1ab` onto `6280cb2bf`): gate (product), gate (lab), gate (native),
  parts, deploy all `success`. `8a184d6ea` and `e3654ac54` differ only in `docs/lines/release.md`.
* **Simpler form.** None: one parenthetical, no checker change.

## Minor

* **m1, a line doc over its size.** The tip's line-doc commit `074686030` makes `docs/lines/release.md` 12 349 bytes on the merged tree
  (over 12 288). CI's gate on `e3654ac54`, run 51612260705: gate (product) `failure` at "every line doc in docs/lines/ is at most 12 288
  bytes" ("docs/lines/release.md is 12349 bytes, over 12 288"); gate (lab), gate (native), parts, deploy `success`. By §Rules of this file
  (a line doc over its size) a minor, no fix row: merge `182f4c1ab` (gate green on its merge), or trim `release.md` by ≥ 61 bytes with the
  row that gathers minors before merging the tip.

## Verdict

B1 closed, nothing else changed, no blocker. Ready to merge: `claude/by-hand-reports`, `182f4c1ab`.
