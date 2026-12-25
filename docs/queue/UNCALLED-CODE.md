state: done
started: 2026-12-25 16:02 UTC
heartbeat: 2026-12-25 16:16 UTC
by: EuNFYfr1
outputs: claude/uncalled-code, 1fd30a51b, PR 894

## Resume

2026-12-25 16:11 UTC: steps 1-4 at be75042db on claude/uncalled-code; next: gate --brief, line doc, draft PR into claude/release-v0, done
2026-12-25 16:09 UTC: steps 1-3 at c5717b095 (valueAt gone; Default impls cfg(test); painter to lab/painter/); next: reference.js out of deploy/web-files.sh (its one product loader was valueAt), step 4 format.rs:104, gate, draft PR into claude/release-v0
2026-12-25 16:07 UTC: steps 1-2 at 12dbeed1a on claude/uncalled-code (valueAt gone; the two Default impls cfg(test)); next step 3: client/paint/painter.js + painter-worker.js to lab/ with paint/check.html and lab/paint-reuse; then format.rs:104, gate, draft PR into claude/release-v0
2026-12-25 16:05 UTC: step 1 (valueAt gone) at 3343e0203 on claude/uncalled-code; next step 2: TransportTuning/AdmissionLimits Default under cfg(test); then painter to lab/, format.rs:104, gate, draft PR into claude/release-v0
2026-12-25 16:02 UTC: claimed. Next: the brief.

## Result

Done on `claude/uncalled-code` at `1fd30a51b`, draft PR 894 into `claude/release-v0`, one commit per step. (1) `valueAt` is gone from the controller, the view and the view worker, with its tests; the fatal-error test now refuses a later `repaint`. (2) `TransportTuning`'s and `AdmissionLimits`' `Default` are `cfg(test)`, and the check that no flag parses to the default moved to `tuning.rs`. (3) `painter.js` and `painter-worker.js` moved to `lab/painter/` with their README section. `check.html` stays in `client/paint/` because it is the gate's paint check, and it imports the painter from lab/ as it already imports its settle. (4) `format.rs`'s `prefix_len` takes `[u8; HEADER_SIZE]`, so the dead "bundle too small" check is gone. Two tests were added: a short file is refused at the header read, and a read bundle has its bytes' layout. (5) As a result of (1), the viewer's module graph no longer reaches `paint/reference.js`. The list test lost its exception for it, and `web-files.sh` now says the image keeps the file for the dev image's viewer check, since dev's `client/` must equal prod's.
Checked: each changed test was mutated and failed (the view's later call, the tuning default, the short header read, the swapped header fields, `reference.js` back in the graph). The paint check `--zoom1` and `bench`, and `lab/paint-reuse --before HEAD`, ran through the moved painter.
Gate: `scripts/gate.sh` stops at its prerequisites here because the transport WASM is not built (no wasm-pack or wasm32 target, and nothing was installed). The steps it could run passed one by one: `docs/queue/UNCALLED-CODE/steps.log`. The viewer's page check, the contract and `check_worker_safe.sh` need the WASM client or the decoder vendor and did not run. CI did not run before this ended: read PR 894's.
Limits: Linux container, headless Chromium with SwiftShader; no phone, no lab host. Nothing was timed.
Found, no action: `lab/paint-reuse/time.mjs`'s default `--before 55da266aa` fails at base too, with "paint worker did not start", because that old module does not run under today's painter worker. It is a closed measurement's tool and no reader pays for it. `reference.js` stays in the product image unloaded, which costs no reader a byte.
Overlap: `claude/simplify-now` (SIMPLIFY-NOW, running) also touches `controller.js` and `view.js`. It ends second, so it merges this branch in.
For the owner: the viewer no longer carries code that nothing calls. The second way of painting a frame now lives with the lab tools that use it, and the server's test-only defaults and a check that could never fail are gone. Nothing a reader loads or waits for changed.
