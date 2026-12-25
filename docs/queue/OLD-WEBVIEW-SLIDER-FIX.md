state: done
started: 2026-12-25 04:10 UTC
heartbeat: 2026-12-25 04:38 UTC
by: pXsUo8Ev
outputs: claude/app-features-by-route a141bcea8, PR 838

## Resume

2026-12-25 04:38 UTC: Run 51723279595 counted, Results/Verdict 6 at a141bcea8. Next: line-doc size check on a scratch merge into claude/app-options, gate log to the ledger, done.
2026-12-25 04:17 UTC: Run code pushed at 238c4b50a (lab/devices/slider-probe/, workflow old-webview-slider). Next: read its run (gh api repos/dary-dc/wt-pacs/actions/workflows/old-webview-slider.yml/runs), fix setup failures (setup, not counted), then commit the artifact under probe/old-webview/<run>/ and write Results 6.
2026-12-25 04:15 UTC: Protocol 6 pre-registered at 4ac2b29c1. Next: lab/devices/slider-probe/ (slider-probe.js, run.py), the app shell probe's edge extra, .github/workflows/old-webview-slider.yml; push, read the run.
2026-12-25 04:13 UTC: Part (1) done at ac8646ef2 on claude/app-features-by-route (probe.md §Item 13, features-by-route.md C8, line doc, review listings in probe/old-webview/). Next: part (2), probe.md §Protocol 6 pre-registered and pushed, then the workflow old-webview-slider.yml (VanillaIceCream_r01 vs API 36 snapshot WebView).
2026-12-25 04:10 UTC: claimed. Next: the brief.

## Result

Done on `claude/app-features-by-route` (PR 838, draft, into `claude/app-options`): ac8646ef2, 4ac2b29c1, 238c4b50a, a141bcea8.
(1) `probe.md` §Item 13 corrected in place (the Android 15 previews ship WebView 120 and 122; tags and limits named, m1, m2); C8's line and the line doc in step; the review's listings in `probe/old-webview/`.
(2) §Protocol 6 pre-registered at 4ac2b29c1 (04:15), run 51723279595 at 238c4b50a (04:17-04:30, counted, every load gave its rows): the viewer in the app shell probe, `google_apis` `x86_64-VanillaIceCream_r01` (WebView 120.0.6099.193, unpacked by hand, booted) against API 36's stock 133 and the snapshot's 162, 3 rounds interleaved. *Measured*, behaviour only, a preview OS rather than a released Android:
- the slider on 120 is drawn upright and drags along the series, but from bottom to top (the reverse of 133 and 162): C8's "horizontal, not draggable" is refuted, and the cost is now the slider's direction;
- one finger on the picture steps the slices on all three arms;
- in an edge-to-edge shell the inset is 0 on 120 and 133 and the bar sits under the gesture bar; 162 reads 24 CSS px: C9 holds, now measured.
Limits: x86_64 emulators, one runner, `input swipe`, Pixel 6 profile; 121 to 123 not run (`_r03`'s 122.0.6225.0 would be next).
The control differs from the brief: stock API 36 is 133, below 135, so the snapshot's 162 is the control for C9 and 133 is a third arm.
Nothing to do in the product: reversing the slider would need a version test in the page, the kind of flag the 12-23 rule rules out.
Gate: `--quick` stops at its prerequisites in this container (the WASM transport is not built; `docs/queue/OLD-WEBVIEW-SLIDER-FIX/gate.log`); CI's gate did not run. The change is lab code and docs only.
Owner: accept an upside-down slice slider on WebView 120 to 123 (an engine from early 2024), or raise the floor to 124.
