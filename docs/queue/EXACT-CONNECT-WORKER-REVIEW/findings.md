# EXACT-CONNECT-WORKER-REVIEW: findings

Reviewed `claude/exact-connect-worker` at `0fec116e6` (draft PR 662 into `claude/list-connect-worker`, PR 634), 2026-12-22, blind (this
session wrote none of it), against its brief in `docs/queue-measure-2026-12-22.md` and §Reviews.

**Verdict: no blocker.** Ready to merge: `claude/exact-connect-worker`, `0fec116e6`.

## Claims rerun (measured, Node 22.24.0, `node client/view/view.test.mjs`)

| tree | result |
|---|---|
| fix (`0fec116e6`) | 17/17 |
| parent's `view.js` (`ca89b2c07`, the same file as at `a9deb5014`) with the new test | 16/17: "a failed connectExact stops its downloader and not the other" |
| mutant 1, the move undone (`catch` back in `connect`, none in `#join`) | 16/17: the exact case |
| mutant 2, `.finally(() => downloader.terminate())` for the `.catch` | 14/17: both failure cases and "joins that succeed keep their downloaders" |

* Every `client/*/*.test.mjs` passes (28 files). `lab/page-open/stale-port.mjs` at `0fec116e6`: three cases ok, 0 downloaders left
  (one headless Chromium on loopback, a synthetic AV1 view's files, no series server).
* Comment budget ok; link check 3 unresolved, the count the parent's review read on its base.

## Scope (read)

Three files: `client/view/view.js` (the move), `client/view/view.test.mjs` (two tests and a helper), `docs/lines/release.md` (one
line). Nothing outside the brief. `connect`'s behaviour is unchanged (its `catch` did exactly what `#join`'s now does). In `#join` the
rejection covers the view worker's refusal, a dead view, and a downloader that never started; a second `terminate()` after `#end`'s
is harmless. The simpler form looked for: one `catch` in the one function both joins pass through is already it.
Merges cleanly into `claude/list-connect-worker` `ca89b2c07` and into `claude/release-v0` `524e57ed0`.

## Not run

The whole gate: `--quick --brief` stops at its prerequisites (no WASM client build in this container), `gate.log` here. CI runs no
gate on this branch (none on PR 662's head); the merge's push into a `claude/release-*` branch runs it.

## Minor

* n1 (read): `connectExact`'s doc line does not say a failed join stops its downloader, as `connect`'s does. Either line could move
  to `#join`; no action needed, the test states it.
