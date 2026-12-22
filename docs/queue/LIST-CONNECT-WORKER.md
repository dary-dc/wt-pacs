state: done
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 16:35 UTC
by: MHWKkqBF
outputs: claude/list-connect-worker ca89b2c07, PR 634

## Resume

2026-12-22 16:33 UTC: PR 634 open (draft, into claude/release-v0) at 66f94e7d0; gate here stops at prerequisites (no WASM build). Next: read CI's gate on 66f94e7d0, then ledger.py done
2026-12-22 16:32 UTC: fix pushed 9b90e5d7e: stale-port 3/3 ok, mutant (terminate removed) fails both connect cases. Next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/LIST-CONNECT-WORKER/gate.log; line doc release.md; draft PR into claude/release-v0
2026-12-22 16:32 UTC: test pushed on claude/list-connect-worker cf6b51270: from-the-list case fails (downloaders left 1). Next: View.connect stops its dial's downloader on a failed connect; rerun NODE_PATH=$(npm root -g) node lab/page-open/stale-port.mjs; gate --quick --brief; draft PR into claude/release-v0
2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result

* Output: `claude/list-connect-worker` `ca89b2c07` (from `claude/release-v0` `55da266aa`), draft PR 634 into `claude/release-v0`; not merged.
* Fix: `View.connect` (`client/view/view.js`) stops the downloader of the dial it joined when the connect rejects, on both paths; `connectView`'s own `terminate()` in `viewer.js` is redundant and goes (the refusal before connect is unchanged).
* Test first: `lab/page-open/stale-port.mjs` (in the gate) gains a page opened from the list (`?series=` only). Measured: before the fix (`cf6b51270`) `FAILED ... downloaders left 1`; after, `ok ... downloaders left 0` in 3 of 3 runs, the two link cases still ok. Mutant (the new `terminate()` removed): both connect cases fail, `downloaders left 1`.
* Fixtures and limits: one headless Chromium on loopback, a synthetic AV1 view's metadata and transport file, nothing listening on the served port; no series server, no phone, no other browser.
* Checked here: comment budget ok, link check (its 3 unresolved are on the base too), seven client unit tests (view, view-worker, dial-link, list, viewer-names, telemetry, controller) pass.
* Not run: the whole gate. `--quick --brief` stops at its prerequisites (no WASM client build; installing wasm-pack is outside a worker's rules): `docs/queue/LIST-CONNECT-WORKER/gate.log`. No CI runs on this branch (gate.yml runs on pushes to `claude/release-*`), so the review or the merge's push runs it.
* Line doc: `docs/lines/release.md` §Open names the fix and PR 634, its review owed (LIST-CONNECT-WORKER-REVIEW).

For the owner, plainly: when a series opened from the list failed to connect, the page left a background download worker running for nothing. The view now stops it, the same way a failed shared link already did. A browser test showed the leftover worker before the change and none after. Nothing needs your decision.
