state: done
started: 2026-12-25 21:23 UTC
heartbeat: 2026-12-25 22:01 UTC
by: LP9BetPX
outputs: claude/page-refusal-seen bc1984871, PR 930

## Resume

2026-12-25 21:53 UTC: PR 930 open, waiting on CI's gate at bc1984871 (gate product/lab, deploy in progress); then ledger.py done
2026-12-25 21:41 UTC: Draft PR 930 into claude/release-v0, line doc within size on a scratch merge; gate stops at prerequisites (no transport WASM, nothing installed); next: CI on PR 930, done
2026-12-25 21:28 UTC: Docs pushed; next: screenshots to the ledger, gate --brief, draft PR into claude/release-v0, line-doc size step on a scratch merge
2026-12-25 21:27 UTC: Fix pushed (refusalMark in screen.js, refuse() writes #mark; labelOf unpaired, label refreshed when the pair refuses after a picture); failure-check passes, mutants killed; next: screenshots, evidence what-the-page-shows-on-failure.md, client line doc, gate
2026-12-25 21:26 UTC: Test arms pushed (fail at 24f4441d7 on the four new assertions only); next: refuse() writes #mark via screen.js refusalMark, labelOf 'unpaired'; rerun NODE_PATH=$(npm root -g) node client/viewer/failure-check.mjs
2026-12-25 21:24 UTC: Started on claude/page-refusal-seen from claude/page-failures-shown-fix 24f4441d7; next: failure-check arms (mark on refusal, label on refused pair) failing at the tip, then refuse() writes #mark and labelOf gets a no-lossless entry
2026-12-25 21:23 UTC: claimed. Next: the brief.

## Result

done: draft PR 930 (`claude/page-refusal-seen` bc1984871) into `claude/release-v0`; CI green on it (gate product and lab, deploy).
(1) `refuse()` writes `screen.js` `refusalMark` into the mark over the picture (class `refused`). A series the host does not serve reads `NOT SHOWN — series absent is not on this server`; the status line keeps the URL. Removes the black screen with nothing on it.
(2) `labelOf` entry `unpaired`: `AV1 view · no lossless copy to come`, grey, no button. Chosen while the pair is refused, and redrawn if the refusal comes after a picture. Removes a label identical to a working view's.
Measured (Chromium, SwiftShader, `failure-check.mjs`, 412 px touch and 800 px): on 24f4441d7 the 6 new readings fail and the rest pass; on the branch all pass.
A new late arm holds the exact series' metadata until a picture is painted.
Mutants killed: raw reason (screen.test), label entry removed (screen.test), late redraw removed (late arm, both widths).
Evidence: `docs/client/evidence/what-the-page-shows-on-failure.md` §Fixed: a refusal before the picture, a missing pair. Screenshots: `docs/queue/PAGE-REFUSAL-SEEN/`.
Not run here: `scripts/gate.sh` stops at its prerequisites (no transport WASM, nothing installed); CI ran it instead.
Merged onto `claude/release-v0` in a scratch tree, the client line doc is 12 286 bytes, within its limit.
Scope: Chromium only. Other refusals (the link's own fields, the transport file) show their reason as written, checked by unit test only.
For the owner, in plain words: before, a phone that opened a link to a series the server does not have showed only a black screen. Now it says in red, over the picture, that the series is not on this server, and names it.
When the lossless copy of an AV1 view cannot be found, the label used to say just "AV1 view", as if lossless might still come. Now it says no lossless copy is to come. Nothing to decide; PAGE-REFUSAL-SEEN-REVIEW is next.
