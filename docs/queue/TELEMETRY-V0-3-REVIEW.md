state: done
started: 2026-12-16 05:24 UTC
heartbeat: 2026-12-16 06:08 UTC
by: EsKpQRtQ
outputs: claude/release-v0 4fd57d4a0 (PR 544 merged --no-ff), line doc a20cafc55; logs docs/queue/TELEMETRY-V0-3-REVIEW/

## Resume

2026-12-16 05:50 UTC: 2026-12-16 05:50 UTC: line doc pushed: claude/release-v0 a20cafc55. Waiting on CI (gate, image, deploy) for a20cafc55; result drafted at the session's scratch. Next: ledger done with CI's conclusion; a red gate is a blocker for the fix loop.
2026-12-16 05:49 UTC: 2026-12-16 05:49 UTC: merged and pushed claude/release-v0 63d9ad51c..4fd57d4a0 (PR 544). Gate --brief green to the decoders' rebuild (no docker daemon), absence checks by hand OK; check 48/48, mut 11/11, mut-page 6/6 (docs/queue/TELEMETRY-V0-3-REVIEW/). Next: read CI on 4fd57d4a0, then done.
2026-12-16 05:39 UTC: 2026-12-16 05:39 UTC: gate --brief running on the local merge 4fd57d4a0 (release-v0 63d9ad51c + telemetry-v0-3 c75a8e268); minor findings so far: check.mjs's MEDIA_SRC/ELEMENT now dead after the shelve, lab/page-open/order-trace.mjs still uses ?metrics=1. Next: check.mjs, mut.sh, mut-page.sh after the gate; on green push claude/release-v0.
2026-12-16 05:25 UTC: 2026-12-16 05:25 UTC: reviewing PR 544 (claude/telemetry-v0-3 c75a8e268). Its merge 63b451b1f's 15 conflicts read: release kept, telemetry carried. Merged at tip 63d9ad51c locally, clean (not pushed). Next: unit tests, lab/visit-report check.mjs, mut.sh, mut-page.sh, gate --brief on the merged tree; on green push claude/release-v0 and read CI.
2026-12-16 05:24 UTC: claimed. Next: the brief.

## Result

Review of PR 544 (`claude/telemetry-v0-3` at `c75a8e268`): **no blocker**; merged `--no-ff` into `claude/release-v0` at `4fd57d4a0` (tip `63d9ad51c`, clean), line doc `a20cafc55`.
Checked, each **measured** by reading or running on the cloud container:
* Merge `63b451b1f` redone from `71550b59b` + `51bfb03ff`: the same 15 files conflict; every hunk read against its resolution. The release's side is kept in each (the usage selector, `presets.js`, `viewer-names.test.mjs`, the consumer without generation or cancels, the split `viewEvents`/`panelsOn`/`watchRoom`, `dev-server.py` taking the page's schema alone); telemetry's changes carried whole (`viewer.js` diff: the same 88 changed lines onto the new shape). `fillFrames` null under `on-demand` (`decode: 1`), where the old code had `fillMode` false. M2 left as built, named.
* Old names: no product file or current page names the message `metrics`; the hits left are dated evidence and reviews.
* On the merged tree: telemetry check 48 of 48, `mut.sh` 11 of 11 and `mut-page.sh` 6 of 6 killed; gate `--brief` green to the decoders' rebuild (no docker daemon), the three absence checks after it OK by hand (`docs/queue/TELEMETRY-V0-3-REVIEW/`). CI on `a20cafc55`: gate (push, the decoders' rebuild included), image and deploy green; PR 509's merge-preview gate red only on `docs/worker-start.md`'s six paths (SHELVE-REVIEW m2), as before.
Minor, not blockers:
* m1: `lab/visit-report/check.mjs` still renders `MEDIA_SRC` and `ELEMENT` (`9f32b4564`); since SHELVE-REVIEW the template has neither, so they are unused and name the shelved element (*derived*, `git grep`).
* m2: `lab/page-open/order-trace.mjs` still opens `?metrics=1`, now a no-op switch: its "after the connect" cell lost its panel.
Limits (the fixtures): one cloud container, headless Chromium (SwiftShader), nginx 1.24 on loopback, 24 grey 16-bit HTJ2K frames; no phone, no real link, no Firefox or WebKit; nothing timed.
For the owner, in plain words: the telemetry switch (one link setting turns on both the live panel and the report) is now in the V0 release. Its merge onto today's V0 was checked line by line: nothing V0 changed was lost, and the telemetry check and every deliberate break of the code still behave. Two loose ends are small lab leftovers, not product. Your open question stands: should a browser where someone once pressed Don't send ignore a ?telemetry=1 link?
