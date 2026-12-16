state: done
started: 2026-12-16 14:59 UTC
heartbeat: 2026-12-16 15:02 UTC
by: Zx5CWn65
outputs: claude/demo-licences 52e5020a1; PR 542 updated, not merged

## Resume

2026-12-16 15:00 UTC: 9a12accbc pushed on claude/demo-licences: viewer page credit link in the bar, both pages link to docs/studies.md on claude/release-v0. Next: build a web image check (deploy/web-files.sh) and the phone bar check, gate --brief, line doc, done.
2026-12-16 14:59 UTC: claimed. Next: the brief.

## Result

Done: claude/demo-licences 52e5020a1 (9a12accbc, 52e5020a1), PR 542 updated, not merged. Review: DEMO-LICENCES-REVIEW.
(1) Smaller change chosen: a link, not a credits page in the web image. The list page's link and a new one on the viewer page point to docs/studies.md §The demo's series on claude/release-v0, the branch the demo deploys from; a page in the image would copy the twelve citations into a second place to keep true. The links move to main with the release (said in docs/studies.md).
(2) The viewer page's bar carries "images CC BY 4.0", linking there, its title the list page's sentence; on a touch screen it is a 44 px control like report.
Measured: deploy/web-files.sh's copy (the web image's root) served statically carries the link on both pages; the same path on claude/demo-licences answers 200 with the section; on claude/release-v0 it resolves once PR 542 merges (absent there now).
Measured: a Playwright check (docs/queue/DEMO-LICENCES-FIX/bar-check.cjs) at the phone check's seven sizes and 1280 x 800, panel shown: the credit on screen, not covered, 125 x 44 px on touch. Limit: no series loaded (no server), so the status line reads an error, not "frame N of M".
Client unit tests (11) green; comment budget and link check green.
Not run: the gate stops at prerequisites (no WASM transport build: no wasm32 target or wasm-pack here, not installed); the page checks with a server (client/viewer/check.mjs) and a web image build not run; CI's run on the merge is the review's to read.
Limit: the credit line is unconditional: right for the demo's twelve sets, wrong for a deploy serving other series.
In plain words: anyone opening the demo, from the list or straight at one series, now sees that the images are public collections under an attribution licence and can click through to who made them; the link works on the release branch the demo is deployed from.
