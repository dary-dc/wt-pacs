state: done
started: 2026-12-25 19:50 UTC
heartbeat: 2026-12-25 19:55 UTC
by: wwQemScs
outputs: docs/queue/DECODER-THREADS-OUT-FIX-REVIEW/ on claude/work-ledger; PR 911 not merged; fix rows appended

## Plan

Decided: whether PR 911's fix commits (`claude/decoder-threads-out` 987df2b07..15119753f) close B1, m1, m2 and change nothing else; not merged (the row's table line).
1. Diff 987df2b07..15119753f: every hunk belongs to B1, m1, m2 or the line doc; anything else is a finding.
2. B1: both pages build their lab glue through `threadedGlue`; rerun the fix's `reaches.mjs` (base fails, fix passes) and redo both mutants myself.
3. No other threaded lab user: grep `lab/`, `client/` at 15119753f for `-pthread`, `simd-mt`, `threads`, `mainScriptUrlOrBlob`, OpenJPH `cb`/`late` variants, `OpenJPHModule`; each found is on the loader or unthreaded.
4. m1: `instantiate` has no `options` and no caller passes one; m2: the two README clauses say what the fix row gives, labelled theory.
5. Gate pieces the container runs (node tests, type-checks, comment budget, line-doc size on the tree merged onto `claude/release-v0`); the rest named. CI not run unless the PR shows it.
Ends "ready to merge: branch, commit" (not merged) or the fix rows.

## Resume

2026-12-25 19:52 UTC: 2026-12-25 19:52 UTC: reaches.mjs rerun (base fails, fix passes, 3 mutants caught) and copy.mjs (htj2k-copy.js's mainScriptUrlOrBlob now dropped by m1) pushed in docs/queue/DECODER-THREADS-OUT-FIX-REVIEW/; next: steps.sh on the fix merged onto claude/release-v0, findings, fix row
2026-12-25 19:50 UTC: claimed. Next: the brief.

## Result

Done: PR 911's fix (`claude/decoder-threads-out` `15119753f`) is not ready to merge: one blocker, its fix row appended. Not merged.
B1 of the earlier review is closed on both pages. *Measured* (behaviour, a recorder glue): `reaches.mjs` fails on the base `987df2b07`, passes on `15119753f`; three mutants of this session's (the memory page's loader branch off, the downloader-cost page back to the raw glue, the loader without `mainScriptUrlOrBlob`) each caught. m2's two clauses are what the fix gives, labelled theory. Nothing outside the brief changed.
New B1: m1 took `options` out of `instantiate`, but `lab/decode-bench/copy/htj2k-copy.js:9` still passes `{ mainScriptUrlOrBlob: d.glue }`. *Measured* (`copy.mjs`): it reached the factory on the base and is dropped on the fix. *Theory*: harmless at run time (`pt`, `copy` link `-sPTHREAD_POOL_SIZE=0` and start no helper), but the call states an option nothing reads. No other threaded lab user found (grep over `lab/`, `client/`).
Checks on the fix merged onto `claude/release-v0` `9c7399ff8` (scratch, clean): comment budget, line-doc sizes, TS build and tests, decode, downloader and consumer tests, both type-checks pass; `dispatch` 299/299, `downloader` 52/52 over TS; links: the base's 3 unresolved.
Fixtures: cloud container, Linux x86-64, headless Chromium; no emsdk, so no `-pthread` build ran. Not run: `scripts/gate.sh` stops at its prerequisites (no WASM transport build), so the worker-safe check, the contract suite and the `-wasm` rigs did not run. CI did not run.
Appended: DECODER-THREADS-OUT-FIX-2 (one argument out of `htj2k-copy.js`) and its review. Rows: `docs/queue/DECODER-THREADS-OUT-FIX-REVIEW/`.
In plain words: the fix does what it promised for the two experiments that were broken. But while tidying, it removed an option one more lab experiment still passes. That experiment probably doesn't need it, since it never starts a second thread. Still, the code now passes a setting nobody reads. The follow-up deletes that one argument. The reader's product is untouched.
