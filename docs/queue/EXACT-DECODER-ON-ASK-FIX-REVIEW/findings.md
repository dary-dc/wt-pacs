# EXACT-DECODER-ON-ASK-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/idle-decoders` `b89f93e58..68cd06bcf` (draft PR 646):
`832e5840c` (the fix) and `68cd06bcf` (its line in `docs/lines/client.md`), against the brief and
`docs/queue/EXACT-DECODER-ON-ASK-REVIEW/findings.md` m1, m2. 2026-12-22.

## Verdict

No blocker. m1 and m2 closed; each new test fails on its reverted fix; nothing outside the brief changed.
ready to merge: claude/idle-decoders, 68cd06bcf

## m1 closed

`Object.hasOwn(LAB_KEYS, k)` in `lab/viewer/levers.js`'s `?exactOpts` check, and `Object.hasOwn(PRODUCT_KEYS, k) &&
Object.hasOwn(LAB_KEYS, k)`'s negations in `configOf` (`client/transport/consumer.js`). These are the only two
membership checks on those lists in `client/` and `lab/` (grep). Tests: `levers.test.mjs` refuses `toString` and
`__proto__` (`JSON.parse` makes `__proto__` an own key, so it reaches the check); `consumer.test.mjs` refuses `toString`.

## m2 closed

`client/viewer/viewer-names.test.mjs` reads `viewer.js` (comments and strings blanked) and asserts `...levers.exactOpts`
is the last entry of `connectExact`'s `opts`. Scope: it shows the spread is written, not that a browser boot carries it;
the rows at `172ffda4b` remain that evidence, as the fix's result says.

## Mutants (measured, this session, node v22.24.0, one container: `mutants.txt`)

| mutant | test | exit |
|---|---|---|
| levers.js `hasOwn` back to `in` (the fix reverted) | levers.test.mjs | 1 |
| configOf both back to `in` (the fix reverted) | consumer.test.mjs | 1 |
| configOf `PRODUCT_KEYS` only back to `in` | consumer.test.mjs | 1 |
| configOf `LAB_KEYS` only back to `in` | consumer.test.mjs | 1 |
| viewer.js spread removed | viewer-names.test.mjs | 1 |
| viewer.js spread moved before `decoders` | viewer-names.test.mjs | 1 |
| viewer.js `...levers` in place of `...levers.exactOpts` | viewer-names.test.mjs | 1 |

All seven killed; at `68cd06bcf` unmutated, the three suites exit 0.

## Suites and gate

The gate's node suites at `68cd06bcf` (`suites.log`): 39 pass; 4 fail at both `68cd06bcf` and `b89f93e58` with
"Cannot find module" (`client/contract/run.mjs`, `client/telemetry/test/run.mjs`, `client/telemetry/test/session.mjs`,
`client/transport/ts/test/run.mjs`: compiled by the gate's type-check step, not run here), so not from this change.
`scripts/comment_budget.sh`: ok. `scripts/gate.sh --quick` stops at its prerequisite
`client/transport/wasm/pkg/transport_wasm_bg.wasm` (not built in this container; not installed, by rule): `gate.log`.

## Simpler form

Looked for: a null-prototype `LAB_KEYS`/`PRODUCT_KEYS` would also close m1 but changes two declarations and every reader's
assumption; `Object.hasOwn` at the two checks is the smaller change. The m2 check is the cheap one the brief allowed.

## Minor, none blocks

* n1: `consumer.test.mjs:33` ("no key in both lists") still uses `k in LAB_KEYS`; correct there (it tests the lists'
  own names, none a prototype name). No action: changing it would be outside the brief.
* n2: the m2 regex needs `const opts = {` to open `connectExact`; a refactor fails it loudly with the options printed,
  which is the right failure direction. No action.

## In plain words, for the owner

The two small tidy-ups asked for are done properly: the lab address can no longer slip a built-in JavaScript name past
the list of allowed settings, and a check now fails if the viewer stops passing the lab's lossless-decoder settings
through. I broke each fix on purpose seven ways and every time a test caught it. Nothing else changed. The branch is
ready to merge into its line once the owner wants it; the phone check of the lossless decoder change is still owed.
