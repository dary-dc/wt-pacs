# TRUNCATED-FRAME-OWED-REVIEW: findings (2026-12-24)

Reviewed blind (this session wrote none of the work; the row's `by:` is s3ZiR2hP): PR 810 `claude/truncated-frame-owed`
`915c790df` (on `claude/release-v0`'s tip `8d8f81d40`, so the merged tree is the branch), the trial's carrier fix
`claude/truncated-frame-owed-port` `6204ea562`, the rerun's evidence `claude/truncated-frame-owed-run` `b97bb5ba3`.

## Blocker

**B1. The gate's link step fails on the PR's tree.** `python3 scripts/check_links.py` on `915c790df`:
`PATH docs/CLIENTS.md:359: \`docs/app/evidence/change-with-frame-on-wire.md\``. The page is on `claude/app-change-frame-owed`,
not on `claude/release-v0`; `docs/CLIENTS.md` is not one of the checker's `PATHS_AS_WRITTEN`, and no commit, `archive/` or
"removed" is within two lines of it (`HISTORICAL`, `scripts/check_links.py:20,123`), so it is unresolved in CI too.
On `8d8f81d40` the same command adds nothing (its other 3 unresolved here are this container's shallow clone:
`in_history` finds nothing; CI's gate on `8d8f81d40` is green). Fix: the commit beside the path (the page's, on
`claude/app-change-frame-owed`), nothing else.

## Minor (no fix row: a doc's wording, for the row that gathers minors)

**m1.** `claude/truncated-frame-owed-run` `b97bb5ba3`, `docs/app/evidence/change-with-frame-on-wire.md` §The port rerun:
"The frame went whole into the dead link, as in the first run (1.000)" follows the text `88b308072` (05:58, on
`claude/app-change-frame-owed`, after the run branch forked at `d42cd7d06`) retracts: the 1.000 was the relay's writes into
the emulator's NAT, not a dead link's. The two merge without conflict, so the contradiction would stand silently;
the rerun's 2.0 should be worded on the retraction's mechanism (its own *theory* sentence already names the adb forward).

## What was rerun (all on this container: Node 22, no wasm-pack, no Chromium run)

* `node client/transport/downloader.test.mjs`: passes. Mutants, each fails `aCutAtTheSessionsEndIsAskedAgain`:
  the catch failing every cut (`if (ep === epoch)`); every rejection a loss (`lost(true)`); `lost`'s closed check removed.
* `node client/contract/run.mjs transport-ts|transport-ws` (the WASM check bypassed in a scratch copy, not committed):
  87 and 72 clauses, 0 failed. Mutants: `ws-session.ts`'s `markClosed` removed fails `transport-ws: the session reads
  closed ... (live)`; a `markClosed` on a cut in `frame-session.ts` fails `transport-ts: ... reads live ... (closed)`.
  Not run: `transport-wasm` (not built), the browser rigs.
* Type-check (`tsconfig.check.json`, the contract's), `client/transport/ts/test/run.mjs`, comment budget, line-doc
  sizes: pass. `scripts/gate.sh --quick` stops at its prerequisites (no WASM build): `gate.log` here.
* Run `51518750435` (success, at `e627d6271`, `PORT_TREE` `6204ea562`, the seeded order as the first run's):
  `verdict.py port` on its `rows.jsonl` reproduces `verdict.jsonl` byte for byte; slice 20 painted, `received` +2
  `exact` 2, once, on the wire, in 6 of 6 change visits; bytes 1.969–2.001 of the twin's (measured at the bucket).
* The port's fix is one line (`app-session.ts`: `markClosed` before `media.close()`) plus `1d6f2eec4`'s `markClosed`, as stated.
* Native: `client/native/src/main.rs:127` dials once; a cut ends the fill with an error, no re-dial: the claim holds.

## The simpler form

No product code changes in PR 810: the release's carriers already mark closed before reading what is left, and the
downloader already owes a refusal on a closed session (`downloader.js:546`, `lost`). The PR pins that order with one
clause and one test and widens `stats()`'s type by `closed?`. Option (a), a timer, would add a bound; nothing simpler
than (b) as found. Nothing outside the brief changed (`docs/lines/native.md` gets one entry).
