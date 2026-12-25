# DECODER-THREADS-OUT-FIX-REVIEW: findings

Reviewed: the fix commits `987df2b07..15119753f` on `claude/decoder-threads-out` (PR 911), merged without conflict onto
`claude/release-v0` `9c7399ff8` (scratch merge `a08bd15fc`, not pushed), against DECODER-THREADS-OUT-FIX's brief and the
findings of DECODER-THREADS-OUT-REVIEW. Blind: this session wrote none of it. 2026-12-25.
Fixtures: a cloud container, Linux x86-64, headless Chromium (Playwright's); a recorder glue standing in for every
`-pthread` build (no emsdk here, so no threaded build was made or run). Behaviour only, no time.

## Read

Six files change: `client/decode/wasm-glue.js` (m1), `lab/downloader-cost/page.js` and `lab/av1/decode/memory/page.js`
(B1), `lab/decode-threads/README.md` (users, m2), `lab/decode-bench/helper-start/README.md` (m2), `docs/lines/client.md`.
Nothing outside the brief. The memory page puts only a variant's own `openjph` build through the loader, not the `htj2k`
vendor package or `htj2k4`; the downloader-cost page puts every `lab:<n>` through it (unthreaded ones too, which the m2
clause covers). Both m2 clauses are labelled theory.

## B1 closed (measured, behaviour)

`reaches.mjs` (the fix row's, unchanged) per tree, `reaches.txt`: base `987df2b07` both pages miss `mainScriptUrlOrBlob`
(exit 1); fix `15119753f` both = the build's glue, `htj2k4` unchanged (exit 0). Mutants redone by this session, each
caught (exit 1): the memory page's loader branch made `false`; the downloader-cost page back to the raw glue; the loader
itself without `mainScriptUrlOrBlob` (both pages fail).

## B1 (blocker): m1 drops an option one caller still passes

The fix's m1 took `options` out of `instantiate` on the premise that no caller passes it. One does:
`lab/decode-bench/copy/htj2k-copy.js:9`, `instantiate(d, ..., { mainScriptUrlOrBlob: d.glue })`, the `copy` arm of
`lab/decode-bench/copy` (a `-pthread` build). The previous review's grep for third arguments missed it.
*Measured* (behaviour, `copy.mjs`, `copy.txt`): on the base the option reaches the glue's factory; on the fix it is dropped.
*Theory*: harmless at run time, since `copy` and `pt` link `-sPTHREAD_POOL_SIZE=0` and start no helper
(`lab/decode-bench/copy/README.md:21`), so nothing reads it; but the call now states an option the function ignores.
Action: DECODER-THREADS-OUT-FIX-2 (the argument goes, as the brief's m1 asked "if no caller needs it") and its review.

## No other threaded lab user (by reading)

grep at `15119753f` over `lab/`, `client/` (`*.js *.mjs *.ts *.html *.sh *.py`) for `mainScriptUrlOrBlob`, `simd-mt`,
`threadedGlue`, `PTHREAD_POOL_SIZE=[1-9]`, `threads:`: the six loader users; `htj2k-profile/worker.js`,
`region/worker.js`, `exact/in-production/worker.js` call the factory themselves with `mainScriptUrlOrBlob`;
`client/decode/wasm/dav1d/exact.mjs` opens through `dav1d.mjs`'s `createDecoder`, not the product's decoder;
`lab/devices/ios-shell-probe` loads `simd-mt.js` itself. Only `htj2k-copy.js` above is left.

## Checks on the merged tree

`checks.log` (the fix row's `steps.sh`): comment budget, line-doc sizes, TS build and tests, `client/decode/*.test.mjs`,
downloader and consumer tests, both type-checks pass. `check_links.py` 3 unresolved, the base's. `rigs.log`: `dispatch`
299/299, `downloader` 52/52 over TS. Not run: `scripts/gate.sh` stops at its prerequisites (`gate.log`: no WASM transport
build), so the worker-safe check, the contract suite and the `-wasm` rigs did not run. CI did not run.
