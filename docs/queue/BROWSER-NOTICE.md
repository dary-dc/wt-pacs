state: done
started: 2026-12-25 14:49 UTC
heartbeat: 2026-12-25 15:01 UTC
by: 2XukEW88
outputs: claude/browser-notice 334b563c9, PR 887

## Resume

2026-12-25 14:57 UTC: 334b563c9, draft PR 887 into claude/release-v0; screenshots c47f5e178 on the ledger. Next: read CI on PR 887, then ledger.py done.
2026-12-25 14:52 UTC: de6bc0572 on claude/browser-notice: notice in screen.js, both pages, tests mutated (8 killed). Next: screenshots at phone/desktop width into docs/queue/BROWSER-NOTICE/, gate, line doc, draft PR into claude/release-v0.
2026-12-25 14:49 UTC: claimed. Next: the brief.

## Result

Done: draft PR 887, `claude/browser-notice` 334b563c9 into `claude/release-v0`, not merged.
Built: browsers not on Chromium get a one-line notice at the top of the series list and the viewer. On a computer it says "Made for Chrome, Edge and other Chromium browsers. In this browser it may be slow or not work properly." On an iPhone or iPad it names no browser to install and says only that the device's browsers are not fully supported yet. The × button hides it, and that browser does not show it again.
In the viewer the notice's height comes off the picture's top before the view is sized, so it covers nothing. It adds no fetch.
The engine check has one definition: `browserOf` in telemetry.js. It now also counts an iPad that asks for a computer's pages (a "Mac" with a touch screen) as iOS. Telemetry's `system` field changes to match.
Checked: tests on the user agents of Chrome, Edge, Samsung Internet, Firefox, Safari, Chrome on iOS and an iPad in desktop mode; 8 mutants, all caught (`docs/queue/BROWSER-NOTICE/mut.sh`).
Screenshots in `docs/queue/BROWSER-NOTICE/`: both pages at 390 and 1280 px. They were taken in headless Chromium with a borrowed user agent, so the layout is Chromium's, not real Firefox's or Safari's. The page was served by the real series server on a 3-frame grey bundle.
Gate: `scripts/gate.sh` stopped at its prerequisites because this container has no `wasm-pack` (nothing installed). I ran the comment budget, every `client/viewer` test and the line-doc size check: all pass. CI did not run on PR 887.
For the owner: the notice appears in Firefox, Safari and every iPhone or iPad browser, and never in Chrome, Edge or Samsung Internet. It shows once per browser until closed, and it pushes the picture down rather than covering it.
