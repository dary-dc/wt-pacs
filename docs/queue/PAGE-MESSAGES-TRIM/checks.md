# PAGE-MESSAGES-TRIM: what ran (a cloud container, Node 22, headless Chromium with SwiftShader)

At `claude/page-messages-trim` 05a3b0edc:

* `scripts/gate.sh` (and `--quick --no-browser`): stops at its prerequisites, `client/transport/wasm/pkg/transport_wasm_bg.wasm`
  missing (no wasm-pack here): gate.log, gate-no-browser.log. CI's run on the push is the gate's.
* The 39 `node …test.mjs` steps the gate names: all pass.
* `npx tsc -p tsconfig.check.json` and `-p ../../contract/tsconfig.json` (after `client/transport/ts/build.sh`): clean.
* `node client/paint/check.mjs` (the paint check through `painter.js` → `painter-worker.js`): every 1:1 cell equals the reference.
* `sh deploy/web-files_test.sh`: passes with `painter.js` out of the product's web image.
* `scripts/comment_budget.sh`: ok.
* Not run: `client/contract/run_browser.sh dispatch` (the decoder vendor and the WASM build are missing), so the two
  dispatch-contract checks moved to `telemetry()` are type-checked, not run.

Tests that fail first (each run against the change undone):
* consumer `closedIsTheConsumersReason`: the downloader's reason removed alone → "unavailable: undefined" (3 failures).
* consumer `theProductKeysAreTheProductsOwn`: before the move → names `perDecoder`, `askDepth`.
* consumer `aJoinPostsNothing`: `join` made to start and dial → "(start,dial)".
* view test "a downloader dialled before the view is the one joined": `view.join is not a function` before.
* downloader: the resume and recycle stamps in the telemetry reply → `undefined` before (3 failures).
* controller "the ledger carries…": `stats.resumedAt` without the merge → not deep-equal.
* view worker "the paint module installs no handler": the old `paint-worker.js` → fails.
