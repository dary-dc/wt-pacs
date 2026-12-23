# PAGE-MESSAGES-TRIM-ONTO-GATHER-REVIEW: findings (2026-12-23)

Reviewed: `claude/release-page-messages-trim` at `bd835cfaf` (draft PR 751 into `claude/release-gather-2`, whose tip is
still `9b067f95b`, the merge's first parent). Commits: the merge `ebca31387` (parents `9b067f95b`, PR 684's `3138fc48a`),
the test fix `cf1fb0b1c`, the line doc `bd835cfaf`. Blind: the conflicts re-made from the parents, not taken from the row.

## Method

* The merge redone in a scratch tree (`git merge --no-ff --no-commit 3138fc48a` on `9b067f95b`): the same 8 conflicted
  files the merge commit names. With conflict markers left in, the scratch tree differs from `ebca31387` in those 8
  files and in one more, `client/paint/painter-worker.js`, which the commit names (the gather's handler change carried).
  Every other file is the automatic merge, unchanged.
* Each resolution read against both parents and their base `524e57ed0`.
* `bd835cfaf` against `9b067f95b`: every file it changes is one PR 684 changes; PR 684's `deploy/web-files.sh` change
  (painter.js out) is the gather's already, so that file is the gather's.
* Measured, a cloud container, Node 22.24: on `bd835cfaf` the consumer, downloader, view, view-worker, controller and
  downloader-cost row tests pass. Mutants, each run then reverted: a handler put back in `paint-worker.js` fails
  view-worker's "installs no handler" with `cf1fb0b1c` and passes without it (the stub hook); the `.catch` that
  terminates removed from `View.#link` fails 2 of 18 view tests (connect and connectExact); the ack's `isReference`
  guard removed fails 2 downloader checks.
* CI: run 51366475098 on `bd835cfaf` (push to the `claude/release-*` branch): gate (product), parts, deploy all success.
  Its line-doc size step ran on this tree, which is what `claude/release-gather-2` becomes by a fast-forward merge.

## Each conflict

1. `client/transport/consumer.js`: the trim's removal of the consumer's `resumedAt`/`recycledAt` kept (now in the
   downloader's telemetry reply, which still stamps both); the gather's `#overWebSocket`, its `carrier` message and its
   `stats()` field kept. No caller in the merged tree reads `stats().resumedAt` from the consumer (the controller takes
   it from `telemetry()`; `lab/viewer/levers.js` reads the controller's ledger). Holds.
2. `client/transport/consumer.test.mjs`: the trim's `theProductKeysAreTheProductsOwn` and the gather's
   `aPageNotIsolatedStarts` (it replaces the refusal checks the trim carried from the base). Holds.
3. `client/transport/downloader.js`: the trim's telemetry reply with both stamps and the gather's reference-keeping ack,
   with the gather's comment. Holds.
4. `client/view/view.js`: the trim's `connect` (refuses an already-dialled downloader) and `join`; the gather's
   terminate-on-failure is in `#link`, which all of `connect`, `join`, `connectExact` go through, as the gather's
   `#join` was. `connectExact` loses the gather-side `worker` option because the trim removed it from the base, and no
   caller passes it (`lab/page-open/first-byte.html` pulls `worker` out before it calls, the same on all four commits).
   Holds.
5. `client/paint/paint-worker.js` and `client/paint/painter-worker.js`: the trim's no-handler module kept; the gather's
   handler change (the settle imported by URL from the message) moved to `painter-worker.js`, the only worker that runs
   the module on its own (`painter.js` starts it). Holds.
6. `deploy/web-files.sh`: the gather's line (settle moved to `lab/paint-settle/`, already let in by the dev image). Holds.
7. `scripts/gate.sh`: the gather's file plus the trim's two lines (the downloader-cost row test) in the lab part. Holds.
8. `client/README.md`: the trim's `telemetry()` wording with the gather's tries 6 and their spacing; the table's
   telemetry row (trim) and isolation row (gather). Holds.

`cf1fb0b1c`: a real semantic conflict the merge's text did not show (the gather's stub hook caught the trim's import),
fixed by a query that passes the hook; the mutant above confirms it.

## Findings

No blocker, no major.

* n1 (pre-existing in the gather, not this merge): `client/view/view-worker.js:20` says "A lab's settle
  (client/paint/paint-worker.js)"; the settle modules live in `lab/paint-settle/` (`client/paint/README.md` §When a paint
  has executed says so). For the gathering row of minors; no fix row.
* The row's own note stands as it wrote it: no consumer test reads `stats().overWebSocket`; it came with the gather.

Ready to merge: `claude/release-page-messages-trim`, `bd835cfaf` (PR 751, into `claude/release-gather-2`).
