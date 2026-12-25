state: done
started: 2026-12-25 20:23 UTC
heartbeat: 2026-12-25 20:37 UTC
by: BQp2HMeN
outputs: docs/queue/DECODER-THREADS-OUT-FIX-2-REVIEW/ on claude/work-ledger; ready to merge claude/decoder-threads-out 849cca0fb (PR 911), not merged

## Resume

2026-12-25 20:26 UTC: 2026-12-25 20:26 UTC: findings pushed (46a1e40fe, no blocker, ready to merge 849cca0fb); next: read PR 911 CI once more, then ledger.py done
2026-12-25 20:24 UTC: 2026-12-25 20:24 UTC: diff 15119753f..849cca0fb read (one call, one line-doc clause); copy.mjs rerun base/fix + 3 mutants, arg-count scan 16 calls; next: (b) reading check, checks on merge onto claude/release-v0, findings
2026-12-25 20:23 UTC: claimed. Next: the brief.

## Result

Done: PR 911's second fix (`claude/decoder-threads-out` `15119753f..849cca0fb`) closes the earlier review's B1 and changes nothing else; no blocker. Ready to merge: `claude/decoder-threads-out`, `849cca0fb`. Not merged.
Diff: two lines, `lab/decode-bench/copy/htj2k-copy.js:9` (the third argument out) and one clause of `docs/lines/client.md`.
*Measured* (`args.py`, every tracked JS/TS under `lab/`, `client/`): 16 `instantiate(` calls; the base has one with three arguments (`htj2k-copy.js:9`), the fix none. The earlier review's `copy.mjs` rerun: "dropped" on base and fix (the loader drops it either way); mutants redone: the argument back is caught by the scan, both argument and loader option back make the recorder see it ("reaches").
*Theory*, plan (b) re-read at emscripten 3.1.74: `library_pthread.js` reads `mainScriptUrlOrBlob` only in `allocateUnusedWorker`, reached by a pool (`copy` links `-sPTHREAD_POOL_SIZE=0`) or `pthread_create` (none in the sources). m1 (wording, no fix row): `library_wasm_worker.js:199` also reads it, only for a `-sWASM_WORKERS` link, which `copy` is not.
Checks on the fix merged onto `claude/release-v0` `9c7399ff8` (scratch, clean): comment budget, line-doc sizes (`client.md` 12 284 of 12 288), TS build and tests, six decode tests, downloader and consumer tests, both type-checks pass; links: the base's 3 unresolved. `scripts/gate.sh` stops at its prerequisites (no WASM transport build): worker-safe check, contract suite, browser steps not run here. CI at 20:37: parts, gate (native), gate (lab), deploy green; gate (product) still running.
Fixtures: cloud container, Linux x86-64, Node 22.24.0; no emsdk, no browser, no time measured. Rows: `docs/queue/DECODER-THREADS-OUT-FIX-2-REVIEW/`.
In plain words: the follow-up removed the one leftover setting a lab experiment handed the decoder loader, and nothing else. I checked that no other caller passes one, that the check would catch it coming back, and that the setting could never have mattered for that build. It is ready for the owner to merge; the reader's product is untouched.
