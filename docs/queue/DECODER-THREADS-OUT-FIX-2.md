state: done
started: 2026-12-25 20:18 UTC
heartbeat: 2026-12-25 20:20 UTC
by: nAEMVwf4
outputs: claude/decoder-threads-out, 849cca0fb, PR 911

## Resume

2026-12-25 20:19 UTC: d52720817 on claude/decoder-threads-out: (a) done, (b) ruled out by reading emscripten 3.1.74 library_pthread.js; next: gate log, line-doc size check on merged tree, done
2026-12-25 20:18 UTC: claimed. Next: the brief.

## Result

Done on `claude/decoder-threads-out` at 849cca0fb (draft PR 911 updated; CI's gate not read here, `scripts/gate.sh` stops in this container at its prerequisites: no `transport_wasm_bg.wasm`, no wasm-pack, as for the review).
(a) `lab/decode-bench/copy/htj2k-copy.js:9` now calls `instantiate(d, name)` with no third argument (d52720817); nothing else in code changed.
(b) ruled out by reading (*theory*, `docs/queue/DECODER-THREADS-OUT-FIX-2/reading.md`): emscripten 3.1.74's `library_pthread.js` reads `mainScriptUrlOrBlob` only in `allocateUnusedWorker`, reached from a pool (`copy` links `-sPTHREAD_POOL_SIZE=0`) or from `pthread_create` (none in OpenJPH 0.33.0's core or the wrapper).
Checked: the review's `copy.mjs` prints "mainScriptUrlOrBlob null dropped" and the call's text has no option; every `instantiate(` caller over `lab/` and `client/` has two arguments; `client/decode/*.test.mjs` six pass; comment budget ok.
Fixtures and limits: Node with the review's recorder glue in place of the `copy` build (not built here); no browser run, no time measured.
Line doc: `docs/lines/client.md` one clause; on a scratch merge into `claude/release-v0` it is 12 284 bytes, under 12 288 (the first wording was 12 315 and was shortened, 849cca0fb).
For the owner, plainly: one lab page still handed the decoder loader a setting the loader no longer accepts. It did nothing either way, because that build never starts a helper thread; the page now stops passing it, so the code says what it does. The review row checks it next.
