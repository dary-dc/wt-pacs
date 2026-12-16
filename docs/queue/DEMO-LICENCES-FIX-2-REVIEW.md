state: done
started: 2026-12-16 15:41 UTC
heartbeat: 2026-12-16 16:32 UTC
by: pt3hBDhs
outputs: claude/release-v0 80c6114db (merge of PR 542), a7d227990 (line doc)

## Plan

Decided: review PR 542 (`claude/demo-licences` 87ed4a423) against 52e5020a1; merge into `claude/release-v0` `--no-ff` only with no blocker.
1. `git diff 52e5020a1 87ed4a423` minus what the merge brought from `origin/claude/release-v0`: only the credit link in the bar and m1's sentence may differ (anything else is a finding).
2. B1: merge `claude/demo-licences` into the release tip in a work tree; a conflict in code is a blocker. The bar check and the 35 client unit tests again on the merged tree.
3. m1: `docs/studies.md` names `license_short_name` of the series index, the old name corrected in place.
4. Gate `--brief` on the merged tree; a step the container cannot run named, not worked around.
5. No blocker: push the merge to `claude/release-v0` (rejected: merge again at the new tip), read the push's CI run (`gate`, `image`). Red: blocker, fix loop.

## Resume

2026-12-16 16:12 UTC: line doc a7d227990 pushed to claude/release-v0; PR 509's gate red only on docs/worker-start.md (known, from main); push gate on a86e450c7 died at apt 403; waiting on the push gate of a7d227990; then ledger.py done
2026-12-16 15:55 UTC: gate run 49838567103 on a86e450c7 (holds 80c6114db) failed at setup: apt 403 from packages.microsoft.com before any gate step, not this change; waiting on run 49838586497 on the same commit
2026-12-16 15:53 UTC: gate on 80c6114db cancelled by later merges; image and server-tests green on 80c6114db and 9f9ef9612; waiting for the first completed gate on a release-v0 commit holding 80c6114db (tip 1e0d613e0)
2026-12-16 15:49 UTC: 80c6114db: image (amd64, arm64) and server-tests-arm64 green; gate and deploy cancelled by the next push (PRESET-NAMES-REVIEW 9f9ef9612); next: read gate on 9f9ef9612, which holds this merge
2026-12-16 15:44 UTC: 80c6114db pushed to claude/release-v0 (PR 542 merged --no-ff); next: read its CI runs (gate 49836444077/49836424706, image 49836424709), then ledger.py done
2026-12-16 15:43 UTC: B1, m1 closed, nothing else changed; bar check passes on the merge 80c6114db, client unit tests pass, gate --brief stops at the missing WASM build; next: push 80c6114db to claude/release-v0, read its CI run
2026-12-16 15:41 UTC: claimed. Next: the brief.

## Result

Done, no blocker. PR 542 (`claude/demo-licences` 87ed4a423) merged into `claude/release-v0` `--no-ff` at `80c6114db`; line doc `a7d227990`.
B1 closed (*measured*): against 52e5020a1 re-merged with the release tip, the only change in `client/viewer/index.html` is the release's bar and `#ask` text kept whole plus the credit link `<a id="credit">` after the status (and `#credit` in the touch rule, as 52e5020a1 had it); `list.html` the same as 52e5020a1's; `docs/lines/release.md` both sides kept.
m1 closed: `docs/studies.md` names the series index's `license_short_name`, the old `collections_index` corrected in place; licences not re-read (the brief).
Nothing else changed: 80c6114db's tree equals the PR's head (release tip e96de243f was already merged in).
Checks on the merge (*measured*), fixtures: the page served by `python3 -m http.server`, no server, so the bar only, Chromium via Playwright: the FIX's bar check passes at the seven phone sizes and 1280 x 800 (credit 125 x 44 on touch, 111 x 18 desktop), and a mutant (credit pushed 400 px right) fails it at every size (`bar-check.txt`); 19 viewer test files (`node --test`) and the eight decode/transport tests pass (xxh3 skipped: no WASM build); `check_links` 0 unresolved, comment budget ok. Gate `--brief` here stops at its prerequisites (no `client/transport/wasm/pkg/` build, no `wasm-pack`), not worked around (`gate.log`).
CI (*measured*): on 80c6114db, image amd64 and arm64 and server-tests-arm64 green; its gate and deploy were cancelled by the next merges. The push gate on a86e450c7 died at setup (apt 403 from an outside package mirror, before any gate step). The push gate on a7d227990, which holds this merge, is green (run 49842768892, GATE OK in 922 s, no unlisted skip); deploy green. PR 509's merge-preview gate stays red only on `docs/worker-start.md`'s six paths (from main, known since SHELVE-REVIEW), not this change.
For the owner: the demo's credit line ("images CC BY 4.0", linking to the licence notes) is now on the release branch, in the viewer's current bar next to the telemetry box, and fits on a phone; one wrong source name in the licence notes is corrected. The release branch's own CI is green with it.
