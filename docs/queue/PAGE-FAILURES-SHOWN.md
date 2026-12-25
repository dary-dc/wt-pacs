state: done
started: 2026-12-25 13:52 UTC
heartbeat: 2026-12-25 14:22 UTC
by: Jdu2tJRu
outputs: claude/page-failures-shown 0a6d99cc0, PR 883

## Resume

2026-12-25 14:20 UTC: draft PR 883 at 0a6d99cc0; fix row and review appended; reading CI's gate on PR 883 next, then ledger.py done
2026-12-25 14:13 UTC: part 2 pushed a1b11bc48 (failure-check.mjs, 9 of 11 page blocks reached, each mutant-killed; evidence docs/client/evidence/what-the-page-shows-on-failure.md). Next: mutants.log to the ledger, fix row appended, gate, line doc, draft PR
2026-12-25 14:06 UTC: part 2 explored in a scratch script: a bad frame, a failed check, a dialling link to an unknown series, the painter lost (WEBGL_lose_context from lab/viewer/check-view.js); writing client/viewer/failure-check.mjs next. Found for a fix row: decoder refusal shown as a number ('frame 0: 163048'), 0-based frame in errors vs 1-based status, 'filling' forever after a failed frame, a dialling link to an unknown series 'loading…' forever
2026-12-25 14:01 UTC: part 1 pushed c93c8e42b (three node tests, each mutant-killed; unkeep and uncached already tested: 'a refused run', 'a failed decode in a group' fail on their mutants; cache.js:79's catch is equivalent to its absence). Next: part 2, the viewer's browser check (needs cargo release build, transport wasm pkg, decoder vendor)
2026-12-25 13:56 UTC: taken 13:53; branch claude/page-failures-shown from claude/release-v0 851d5130c (local, not pushed yet); found unkeep and uncached already tested and mutant-killed (876's node coverage lost them); next: node tests for downloader.js:925 openCache refused, :1020 IndexedDB refused, cache.js:79, then the browser check
2026-12-25 13:52 UTC: claimed. Next: the brief.

## Result

Done: 14 of the 16 reached, each test failing on its mutant; 2 need a new lever; 5 misreadings found, fix row appended. `claude/page-failures-shown` 0a6d99cc0, draft PR 883 into `claude/release-v0`.
Node (measured): 3 new tests (a cache that cannot open, a refused IndexedDB, a refused remove after a dropped write). `unkeep` and `uncached` were already tested: PR 876's list counts them unreached because node lost the module's coverage. `cache.js:79`'s catch is equivalent to its absence: nothing to change, nobody pays for it.
Browser (measured, headless Chrome for Testing 159, SwiftShader, one 4-core container): `client/viewer/failure-check.mjs` in `run_check.sh` reaches 9 of the 11 page blocks (PR 858's V8 tool). The failures come from served series (a garbage frame, a wrong digest, the depth-cut AV1 view with no exact series, a dialling link to an unknown series) and from `WEBGL_lose_context` called by the check's own module. Nothing new in the product.
Untested: `waiting` (needs an exact pair's ask lost) and the early dial's refusal (Chromium's WebTransport ignores the certificate flags, so the dial never completes). Each has its reason and what stays in `docs/client/evidence/what-the-page-shows-on-failure.md`.
Found (measured, Chromium only): a decoder refusal reads `frame 0: 163048`; errors count frames from 0, the page from 1; `filling` never ends after a failed frame; the painter's loss stays on the status line after the picture comes back; a dialling link to an unknown series shows `loading…` forever, its metadata's 404 unhandled. PAGE-FAILURES-SHOWN-FIX and its review are appended.
Gate: did not run here (no transport WASM build, and nothing may be installed). CI did not run either: the gate workflow has no pull_request trigger for `claude/release-v0` until GATE-ON-RELEASE-PRS. What did run: the changed node tests, `failure-check.mjs` 3 of 3, three `check.mjs` arms, the comment budget, and the line-doc size on the merged tree.
Mutants: `docs/queue/PAGE-FAILURES-SHOWN/mutants.log`.
For the owner: when something goes wrong on the page (a bad file, a frame that fails its check, the graphics dropped, a missing lossless copy), a test now checks what the reader sees. Five of those messages are wrong or confusing: a raw number instead of words, frame numbers off by one, "filling" that never ends, an error that stays after the picture is back, and a stuck "loading…". A fix row is queued for them.
