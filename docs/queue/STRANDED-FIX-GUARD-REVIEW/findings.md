# STRANDED-FIX-GUARD-REVIEW: findings (2026-12-17)

Blind review of `claude/stranded-fix-guard` at `bfbf26cba` (PR 565) against the brief in `docs/queue-usage-2026-12-16.md`
§STRANDED-FIX-GUARD, by a session that wrote none of it.

## Checks re-run (measured, this container)

* `docs/queue/ledger_test.py` on the branch and on the merged tree: ok.
* Own mutants (`mutants.py` here), 9 on the guard: 8 killed. Survivor M9 drops the `\b` after `done` in the needs
  pattern; only a needs cell like `ROW doneX` tells them apart, so it is taken as equivalent (n1).
* Replay, calling the branch's `waiting_on` on the ledger revisions directly (not a throwaway origin; the writer's
  end-to-end replay is in `docs/queue/STRANDED-FIX-GUARD/checks.txt`): at `ced4c4a15`, DEPLOY-AGENT-REVIEW is held by
  `DEPLOY-AGENT-FIX (docs/queue-release-2026-12-16.md)`, at 04:36 and at 17:21 UTC; at `b307f3507`, nothing.
* On today's ledger the listing parses to the two open files (release, usage); every table row of the six listed
  files lies inside its `## Rows` section, all with the column order row | not before | needs.

## Against the brief

* (1) refusal naming each row: met. (2) the fix loop's sentence: met; it names `<ROW>-REVIEW` where the brief wrote
  `<ROW>`, which matches the loop's own naming (`<ROW>-FIX` appended by `<ROW>-REVIEW`). Option (a), `--leave-waiting`: met.
* Rules out: only `done --state blocked` changed; `take`, `beat`, `due.py`, `done --state done` untouched (a test covers
  the last).
* The writer's two readings, accepted: rows of a closed queue file and dependants already `blocked` do not hold a
  block; workers read no closed file and take no blocked row, so neither can become due.

## Findings

No blocker. No major.
* m1: the brief asked for one sentence in The review fix loop; it is two (the rule, then the command that enforces it).
  Clear as written; not changed.
* n1: M9 survives (above).

## Merge

Merged `--no-ff` into `claude/work-ledger` at the merge commit named in the status file; no conflict. Gate: not run in
full (no server or client file in the diff; client prerequisites and the docker-built decoder absent here). Its repo
steps fail identically on the first parent and the merged tree: comment budget (two `.mjs` files of another row over),
personal paths (same output), links (1624 unresolved both). Fixtures: the tests' throwaway local origins and the
ledger's own history; not GitHub.
