# CLIENT-DEFECTS-FIX-2-REVIEW: findings

Blind review of `claude/client-defects-fix` `a2efac65e` (PR 621, draft, into `claude/release-v0`; the branch contains its tip),
against the brief (`docs/queue-measure-2026-12-22.md` §CLIENT-DEFECTS-FIX-2) and `docs/queue/CLIENT-DEFECTS-FIX-REVIEW/findings.md`
B1, m1. Reviewer: a session that wrote none of it (2026-12-22, 03:40 to 04:05 UTC).

## Reran (measured, this container: node 22.24.0, no WASM toolchain)

| claim | result |
| --- | --- |
| the diff `29f66f1fc..a2efac65e` | 3 files: the one guard line in `take` (the review's form, verbatim), the new test, the C3 test's `repaint()` -> `await new Promise(setImmediate)`, two lines in `docs/lines/client.md`; nothing else |
| controller suite on `a2efac65e` | 79/79 |
| new test fails with `controller.js` at `29f66f1fc` | yes: `the slice stays cleared (painted: htj2k-level)` |
| new test fails with the guard line removed | yes, same message |
| other client suites | clock 6/6, depth-cut ok, presets 5/5, view-worker 3/3, view 14/14, window exit 0, downloader exit 0 |
| comment budget | ok |
| `scripts/gate.sh --quick --brief` | stops at prerequisites: `missing client/transport/wasm/pkg/transport_wasm_bg.wasm` (not built here, not installed: procedure step 6); log `gate.log` |
| `docs/client/design.md` | unchanged; §Rules already says "the slice clears, marked NOT EXACT" |

## Mutants (redone here, one at a time)

| mutant | test |
| --- | --- |
| guard line removed | fails (B1's test) |
| m1: `k === current` for `i === current` in `#failedCheck` | **fails** (C3's test: `painted: htj2k-level`) — m1 closed |
| m1: `#failedCheck`'s repaint removed | fails (C3's test and "a frame checked false is withheld") |
| guard moved after the `exact === false` line | passes: equivalent (a frame reaching it is checked false either way) |
| guard on `has(i)` for `has(k)` | passes: equivalent while a level picture is never checked false (fixtures make it `unchecked`; `decoder.js:32` gives `unchecked` without a digest; *theory* for the product) |
| guard without `f.ack?.()` | **passes** (n1) |
| guard without `this.#count(f.info)` | **passes** (n1) |

## Blockers

None. B1 closed: a level picture arriving after its slice's whole checked false is acked, counted and not put; the slice stays
cleared under its mark. m1 closed: C3's test now holds the controller's own repaint.

## Minor (none blocks; no fix row)

* **n1.** No test holds the new line's ack or count: both mutants survive. The `exactSlices` skip line above it has the same gap
  (its ack mutant also survives), so this follows the file's pattern; a test that the late level picture's buffer is handed back
  (as "a frame checked false is withheld" does for the whole) would hold it.
* **n2.** No full gate has run on this change (no CI on the branch, no WASM here); the merging session's merged-tree gate is the first.

## Simpler form

The guard could join the line below it: `if (this.#failedChecks.has(k) || this.store.exactSlices.has(k)) return void (...)`.
One line fewer, same behaviour; not worth a round.

ready to merge: claude/client-defects-fix, a2efac65e
