state: done
started: 2026-12-25 19:41 UTC
heartbeat: 2026-12-25 19:48 UTC
by: Xn5QAa2K
outputs: claude/decoder-threads-out 15119753f, PR 911

## Resume

2026-12-25 19:44 UTC: reaches.mjs (base fails, fix passes, both mutants caught) and Chromium check pushed/landed in docs/queue/DECODER-THREADS-OUT-FIX/; running scripts/gate.sh --brief --log there; next: line doc, PR 911 body, done
2026-12-25 19:42 UTC: 775db5c5c: B1 (both pages via threadedGlue), m1 (instantiate without options), m2 (two README clauses) pushed on claude/decoder-threads-out; next: reaches.mjs through the loader + mutant, Chromium check, gate, line doc
2026-12-25 19:41 UTC: claimed. Next: the brief.

## Result

B1, m1, m2 closed on `claude/decoder-threads-out` `15119753f` (PR 911, draft into `claude/release-v0`, body updated). B1: `lab/downloader-cost/page.js`'s `lab:<variant>` and `lab/av1/decode/memory/page.js`'s `openjph` variants build their glue with `threadedGlue({ glue, name: "OpenJPHModule" })`; `lab/decode-threads/README.md` lists them. m1: `instantiate(d, name)` without `options`. m2: one clause each in `lab/decode-threads/README.md` and `lab/decode-bench/helper-start/README.md` (*theory*). Line doc updated.
*Measured* (behaviour; cloud container, Linux x86-64, headless Chromium; recorder glue for the `-pthread` build): `reaches.mjs` cuts each page's own descriptor code and runs it through `htj2k.js`: base 987df2b07 both missing `mainScriptUrlOrBlob`, fix both = the build's glue, the unthreaded `htj2k4` unchanged; each page put back to the raw glue fails (exit 1). The loader's Chromium check as the review ran it: same result (dav1d 1 thread decodes, 2 fails -48; OpenJPH via loader decodes). `dispatch` 299/299 and `downloader` 52/52 over TS, Node tests, type-check, comment budget: pass on fix and base. Rows: `docs/queue/DECODER-THREADS-OUT-FIX/`.
Not run: `scripts/gate.sh` stops at its prerequisites (`wasm-pack` absent, no WASM transport build): the `-wasm` rigs, the contract suite, the worker-safe check; no `-pthread` build (no emsdk), so neither page's threaded variant ran; CI not run. The link check's 3 unresolved are the base's. Merged on `claude/release-v0` in a scratch tree `docs/lines/client.md` is 12287 bytes, one under the limit.
For the owner: two lab pages that test multi-threaded decoder builds were still handing those builds to the product's decoder the old way, which the previous change removed, so their helper threads could not start. They now go through the same small lab loader as the other threaded lab pages; the product's decoder code carries nothing for the lab. A check that reads both pages' own code shows the fix and catches either page being reverted.
