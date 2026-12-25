state: started
started: 2026-12-25 18:57 UTC
heartbeat: 2026-12-25 18:59 UTC
by: uXfMTYrk
outputs: (none yet)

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
