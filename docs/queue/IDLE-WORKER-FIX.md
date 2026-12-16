state: done
started: 2026-12-16 03:30 UTC
heartbeat: 2026-12-16 04:11 UTC
by: AaaA5xCb
outputs: claude/idle-worker-fix a12d50432, PR 546

## Resume

2026-12-16 03:50 UTC: 2026-12-16 03:50 UTC: prerequisites installed (wasm-pack, WASM client build, openjph, xxh3, python xxhash/numpy/pydicom); full gate --brief running on a12d50432. Next: gate result, draft PR into claude/release-v0, done.
2026-12-16 03:32 UTC: 2026-12-16 03:32 UTC: line doc pushed (a12d50432). Gate stopped at its prerequisites (no WASM client build); installing wasm-pack, then scripts/gate.sh --brief, PR, done.
2026-12-16 03:31 UTC: 2026-12-16 03:31 UTC: fix and test pushed (claude/idle-worker-fix 221e3deb7; stale-port fails before, passes after, 3 runs). Next: client unit tests, scripts/gate.sh --brief, draft PR into claude/release-v0, done.
2026-12-16 03:30 UTC: claimed. Next: the brief.

## Result

## Result

* Output: `claude/idle-worker-fix` `a12d50432` (from `claude/release-v0` `458c6c1c3`), draft PR 546 into `claude/release-v0`.
* Fix: in `client/viewer/viewer.js`, `connectView`'s catch now runs `dialled?.downloader?.terminate();`, the same call the refused-link path already makes.
* Test: `lab/page-open/stale-port.mjs` comes over from `claude/v0-test-gaps-client-2` with the served-port case's "stopped" set to true. Measured here: without the line, `FAILED ... downloaders left 1`; with it, `ok ... downloaders left 0` in 3 of 3 runs and again inside the gate.
* Gate: `--quick --brief` OK in 422 s (`docs/queue/IDLE-WORKER-FIX/gate.log`). The whole gate ran every step up to the decoders' rebuild and stopped there because the container has no docker daemon (`gate-whole-docker-stop.log`).
* Fixtures and limits: one headless Chromium on loopback, with a synthetic AV1 view's metadata and transport file. No series server and no phone.
* Not covered (*derived* from reading the code, not run): a page opened from the list dials inside `view.connect`. The view keeps that downloader and the page cannot reach it, so a failed connect still leaves it running. The brief rules this out; it is recorded in the release line doc.
* Environment, as V0-TEST-GAPS-CLIENT-2-REVIEW's n2 found: before the gate ran, this container needed wasm-pack (cargo install), the WASM client build, `fetch_openjph.sh`, `fetch_xxh3.sh`, and Python's xxhash, numpy and pydicom.

In plain words for the owner: when a shared link tried to connect and the connection failed, the page kept a background download worker running for nothing. One line now stops that worker. A browser test showed the worker still running before the fix and gone after it. The same leak can still happen on a page opened from the series list. That case is not fixed here and needs no decision from you now.
