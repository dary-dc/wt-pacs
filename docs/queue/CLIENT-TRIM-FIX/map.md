# docs/lines/client.md: the map of CLIENT-TRIM-FIX's removals

From `claude/release-v0` `2c19d4a57` (13 128 bytes, the merge of PR 550 beside PRESET-NAMES's entry) to
`claude/client-trim-fix` `38d530194` (12 216 bytes, *measured*, `wc -c`; limit 12 288, LINE-SIZE-CHECK). One line per
removed entry, as in [`../CLIENT-TRIM/map.md`](../CLIENT-TRIM/map.md). Line numbers are the old file's:
`git show 2c19d4a57:docs/lines/client.md`.

## Removed

* l.31–38 The presets' names (PRESET-NAMES): done at `388d2fde0` (PR 547, reviewed with no blocker by
  PRESET-NAMES-REVIEW, merged). No open item: the review's owed full CI gate on its tree has run since: the push gate on
  `2c19d4a57`, which carries the merge, is green (`gh api` actions runs, 2026-12-16 18:15 UTC). The names and what each preset does live in
  `docs/glossary.md` (data usage preset) and `client/README.md`; the review's readings in
  `docs/queue/PRESET-NAMES-REVIEW.md` here.

## Changed in place

* Header: "Last verified" at `2c19d4a57` (CLIENT-TRIM-FIX), this map named beside the two before it.
* §In flight: "Nothing is being built at `2c19d4a57`".
* §In flight: "12-22: the reviewed fixes: `claude/release-gather-fixes` (#679, `release.md`)." (PAGE-FAILURES-SHOWN, 12-25: #679 merged into `claude/release-v0`; room for its own line).

* 2026-12-25, PAGE-FAILURES-SHOWN-FIX, for room: dropped "#684 (page messages trimmed, #751) in `claude/release-gather-5`." from §In flight (merged since the release-gather-5 batch).
