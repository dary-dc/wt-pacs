# CODE-THE-PRODUCT-RUNS-REVIEW: working notes (the findings file supersedes these)

B1 (measured 12-25 03:55, this container): `lab/coverage/browser-coverage.cjs` counts as run the lines of a function that never ran
when the function sits after an `await` in an async function and a take falls during the await. Repro: `repro/` (mod.js: `remember`
never called, its `return i * 2` reported run). In the product rows: `cache.js` 91/91 lines run with `read`, `remember`, `drop`,
`room` never run (page-visit.json); `viewer.js` 429/429 with 24 functions never run.
