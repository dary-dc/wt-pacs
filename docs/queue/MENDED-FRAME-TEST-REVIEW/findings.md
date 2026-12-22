# MENDED-FRAME-TEST-REVIEW: findings

Blind review (the reviewer wrote none of the work) of `claude/mended-frame-test` at `2f5319713` (PR 660, draft into
`claude/release-v0`), by the queue's §Reviews: the mutants redone, the claim against the doc comment, nothing outside the brief.

**Fixtures and limits.** This container, Node v22.24.0 (CI pins 22.22.0), `client/decode/decoder.test.mjs` alone; the stub
codec is the test's own (a 1×1 8-bit frame whose sample is 1 on route `first`, 2 on route `second`), loaded by the same
`module.register` hook the file's earlier block already uses. Nothing timed.

## Mutants (measured, 12-22; script `mutants.py`, each applied to `client/decode/decoder.js` `checked` and reverted)

| mutant | exit | checks failed |
|---|---|---|
| brief's: second match returns `{ ...r, exact: true }` | 1 | 2 (second picture; `mismatchOn`) |
| first route's picture, `mismatchOn` kept | 1 | 1 (second picture) |
| `exact` flipped on the second match | 1 | 1 |
| `mismatchOn` dropped | 1 | 1 |
| avoided route not passed (`undefined`) | 1 | 4 |
| a second miss returned as exact | 1 | 2 (one of them the file's older check) |
| the second route left out of the reason | 1 | 1 |
| a second miss returns the second route's picture (not in the brief) | 0 | none: survives |

Unchanged code: exit 0. All 28 `client/**/*.test.mjs` pass; `scripts/comment_budget.sh` ok.

## The claim

The doc comment says: a first-route miss is decoded again avoiding that route; a match reaches the consumer as that second
picture, exact, naming the route that missed; a second miss stays not exact and names both routes. Each clause has a check,
and each check is the one a mutant above trips. It holds what it says and no more.

## Scope

Changed: `client/decode/decoder.test.mjs` (+34) and `docs/lines/client.md` (+3, the procedure's line note). No product file.
Simpler form: the file's earlier block already stubs a codec module through the same loader hook; a glue-level stand-in
would have to fake WebCodecs as well. None simpler found.

## Gate and CI

`scripts/gate.sh --brief` stops at its prerequisites here (`client/transport/wasm/pkg/transport_wasm_bg.wasm` unbuilt;
building it downloads a tool, which the procedure forbids): `gate.log`. No CI ran on `2f5319713`: `gate.yml` runs on pushes
to `claude/release-*` and on PRs into other bases, not this one. The change touches no file the gate's other steps build.
It merges into `claude/release-v0` with no conflict, and the release has not moved since the branch was cut. The gate runs
on the push of the merge.

## Minor

* **n1.** Which picture a double miss carries is not tested (last mutant survives). No action: the doc comment claims
  nothing about it, and a frame delivered `exact: false` is withheld or painted under the *NOT EXACT* banner
  (`docs/adr/exactness-in-production.md` §8), so the reader is never shown it as right, whichever route it came from.

No blocker. Ready to merge: `claude/mended-frame-test`, `2f5319713`.
