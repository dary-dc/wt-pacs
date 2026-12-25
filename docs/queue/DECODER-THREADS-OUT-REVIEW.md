state: done
started: 2026-12-25 18:57 UTC
heartbeat: 2026-12-25 19:04 UTC
by: uXfMTYrk
outputs: docs/queue/DECODER-THREADS-OUT-REVIEW/ on claude/work-ledger; PR 911 not merged; fix rows appended

## Plan

Decided: whether PR 911 (`claude/decoder-threads-out` 987df2b07 on `claude/release-v0` 9c7399ff8) does what its brief says; not merged here.
1. Every lab user of a thread count or `mainScriptUrlOrBlob` on the base (grep `threads`, `mainScriptUrlOrBlob`, `simd-mt`, `-mt`, OpenJPH threaded variants over `lab/`, `client/`) is found and each gets its threads through the loader on the branch: none left without.
2. The product's decoders (`client/decode/`) carry no lab option: no thread count but 1, no `mainScriptUrlOrBlob`, no import of `lab/`.
3. The loader read against wasm-glue.js; the claims rerun in Chromium where the container can (loader in a nested module worker, dav1d at 1 and 2 threads, OpenJPH through it); the flip check's two runs and its mutant redone.
4. Nothing outside the brief changed; the simpler form looked for; comment budget, node tests, type-checks, line-doc size on the merged tree.
Ends with findings and fix rows if blockers, else "ready to merge: branch, commit".

## Resume

2026-12-25 18:59 UTC: 2026-12-25 19:10 UTC: reading done at 987df2b07; found by reading two threaded lab users not moved to the loader (lab/downloader-cost/page.js lab:cb2 via builds.mjs/helper-start; lab/av1/decode/memory/page.js openjph cb2/cb4); next: a Node check showing each reaches htj2k.js without mainScriptUrlOrBlob, base vs branch; then the claims rerun
2026-12-25 18:57 UTC: claimed. Next: the brief.

## Result

Done: PR 911 (`claude/decoder-threads-out` `987df2b07`) is not ready to merge: one blocker, its fix row appended. Not merged.
B1: two threaded lab users were not moved to `lab/decode-threads/loader.js`: `lab/downloader-cost/page.js`'s `lab:<variant>` (`lab:cb2`, `lab:cb2late`, run by `lab/decode-bench/helper-start/run.sh`) and `lab/av1/decode/memory/page.js`'s `openjph` variants (`cb2`, `cb4`, by `lab/av1/decode/htj2k-threads/README.md`). Each hands a `-pthread` OpenJPH build to the product's decoder with its raw glue. Measured (behaviour, a recorder glue, `reaches.mjs`): `mainScriptUrlOrBlob` reaches the factory on the base and is missing on the branch, for both. Theory: without it the helper thread cannot start. No real `-pthread` build ran (no emsdk here).
m1: `instantiate`'s `options` parameter has no caller left (the product's decoders would carry no lab hook without it). m2 (theory): the loader adds one module fetch to a decoder worker's start, in lab arms only; a page that times worker start should say so.
Rerun, passing: the Chromium loader check (dav1d at 1 thread decodes; at 2 it fails to open on the unthreaded build; with the wrap mutated out it opens; OpenJPH decodes through it). The `dispatch` rig 299/299; flip removed 297/299; `-all` made `-first` 298/299. `client/decode` tests and the comment budget pass. Nothing outside the brief changed.
Fixtures: cloud container, Linux x86-64, headless Chromium; the product's built decoders, the vendor OpenJPH, `g8.av1`, `grey-16.j2c`. Behaviour only, no time. Not run: `scripts/gate.sh` (no WASM transport build here). CI did not run.
Appended: DECODER-THREADS-OUT-FIX (B1, m1, m2 on the same branch) and its review. Findings: `docs/queue/DECODER-THREADS-OUT-REVIEW/findings.md`.
In plain words: the change correctly takes the thread settings out of the reader's decoders, and the lab tool built to give them back works. But two lab experiments that run multi-threaded decoders were not switched to that tool, so they would stop working. The fix switches them over and removes a now-unused option. It changes nothing a reader runs.
