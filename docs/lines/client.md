# Client

Last verified 2026-12-05 (the release of 12-07 gathered, `claude/release-2026-12-07`, draft PR 494 into `main`: lossless-back, full-screen-check-fix, phone-screen-defects, frame-copy, list-preload and open-dial-first merged on the 12-04 release, the whole gate OK on `e6121d69a`, RELEASE-1207, its review next; the native pack's default reviewed blind, no blocker: the diff, the rows re-derived, seven mutants of its guards and range of the review's own (two equivalent on reachable payloads, one unpinned guard), one cell re-run at `aab3de931` with the same verdict and digests, two wording fixes in §3.5, FRAME-PACK-DEFAULT-REVIEW; the native pack made the default on both routes, `{"pack":"loop"}` the way back, adopted with no regression after its A/A: a DBT frame 251 → 138 ms on WebCodecs, 272 → 141 on dav1d, the same memory and digests, its test showing the branch ran, `claude/frame-copy`, FRAME-PACK-DEFAULT, its review next; 2026-12-04: the copy out of WebCodecs measured on the product's page: the pack as a native copy a row halves a DBT frame's time with the same samples and memory, recommended as the default, provisional; one copy buffer kept a decoder not, its garbage moved where the collector reaches it late; both behind lab switches, off, `claude/frame-copy`, FRAME-COPY, its review next; an AV1 view's link from the list carries what the dial needs and the page dials before its metadata lands, `claude/open-dial-first`, OPEN-DIAL-FIRST, its cell in [`../client/evidence/open-dial-first.md`](../client/evidence/open-dial-first.md), not merged: its review; the viewer's code fetched while the list is read, the page's two static JSON preloads removed: about three round trips off a first visit's click at 100 and 4 Mbit/s, a tie on a second, 0.4 MB a list visit on an empty cache, `claude/list-preload`, reviewed blind, no blocker, LIST-PRELOAD-REVIEW; the phone's list and screen as corrected with a hand on the phone, `claude/list-phone` at `6ddd1cc3c`, reviewed and merged into `claude/release-2026-12-04`, LIST-PHONE-REVIEW; the phone's screen reviewed blind and merged into `claude/release-2026-12-04`: one blocker fixed by the reviewer, a tap that brought the panel also pressed the control appearing under the finger (cine, full screen, the finger's mode, the report), now cancelled at the canvas's `touchend` and claimed by `check.mjs --phones`; the report's question no longer covers the panel's controls under `?strip=1`; the desktop's boxes at 1280, 800 and 600 px unchanged; the tap's mutants killed but one equivalent, PHONE-SCREEN-BUILD-REVIEW; the phone's panel restyled, CSS only: one button style 44 px high, the usual four controls one even row from 360 px, the report and *send* quiet, a thin slider with a round thumb, a quiet status line, the slice's number on a soft backing, a fade in and none under reduced motion; `check.mjs --phones` and `--strip` pass, the desktop's boxes at 1280 px unchanged, PHONE-SCREEN-LOOK; the phone's screen built, option A, touch screens only (`pointer: coarse`, chosen once): the picture the whole screen, the bar a panel a tap shows and 5 s take away, the slice's number top left with its missing mark, no page zoom, the strip and the report's question fixed; the tap's four conditions tested and mutated; `check.mjs --phones` and `--strip` turned to the new rules; the desktop's boxes unchanged; `claude/phone-screen-build` from `claude/release-2026-12-04`, PHONE-SCREEN-BUILD, its review next; the pair's check moved re-reviewed blind: B1, B2 and M1 closed, each by its test and its mutant, gate green, no blocker, merged into `claude/release-2026-12-04`, PAIR-CHECK-PLACE-FIX-REVIEW; the pair's two faults fixed on `claude/pair-check-place`, the release's tip merged in: a pair refused while the session dials leaves nothing uncaught, the phone's bar keeps the lossless button's place from the start; two naming mutants killed, PAIR-CHECK-PLACE-FIX, not merged: its review; the pair refused where the demo's series are stored, each bundle against its metadata, and in the page holding the lossless button, not the first picture, `claude/pair-check-place`, not merged: PAIR-CHECK-PLACE-REVIEW; the phone screen design's fix re-reviewed blind: B1 and M1 to M4 closed, the tap rule checked against `touch.js` by simulation, no blocker; two minors: at an end a touch within 5 px of its landing steps a slice, so the tap's third condition is not implied by its second, and option C's landscape buttons overlap the mark; nothing built, PHONE-SCREEN-FIX-REVIEW; the phone screen design fixed after its review: a tap is a touch that never strayed 8 CSS px from where it landed, stepped no slice, lifted within 400 ms, one finger; the number and the mark top left together, the strip, `#counts` and `#ask` placed; option A for touch screens only; its landscape cost stated; the trial recounted at about 70 lines; nothing built, PHONE-SCREEN-FIX; the phone screen design reviewed blind: the bar heights re-measured and matching, option A kept, one blocker (the tap not defined against the scroll's net travel), PHONE-SCREEN-REVIEW, its fix appended; the phone's screen designed around the picture, nothing built: the bar measured (54 to 82 px portrait, 29 px landscape), three options drawn, the picture whole with its controls over it after a tap recommended, the window-and-level button kept by the makers' three-finger pages, `docs/design/phone-screen.md` on `claude/phone-screen`, PHONE-SCREEN; full screen by the browser's API, a control and `f`, the cut-out and home bar kept clear, `claude/full-screen` from `claude/release-2026-12-03`, FULL-SCREEN, for the next release; one exact ask of the viewer's own in flight, the hand's slice first, a press beside it, LOSSLESS-LOST-FIX; a slice shown lossless whose exact frame is lost with the connection keeps the last picture and is asked again, never its view; the slice under the hand asked first, `claude/lossless-lost` from `claude/release-2026-12-03`, LOSSLESS-LOST, its review next; the visit report's first picture is the first painted, whatever it is, and the first exact frame its own field, `firstExactMs`, schema 2, the host keeping 1 and 2, REPORT-FIRST-PICTURE, `claude/report-first-picture`, for the next release; a lifted finger's trail stops when another input moves the slice, `claude/finger-scroll-fix`, reviewed blind, no blocker, merged into `claude/release-2026-12-03`, FINGER-SCROLL-FIX-REVIEW; a finger on the picture scrolls the slices, two pinch and pan, a button for window and level, `claude/finger-scroll` from `claude/release-next`, not merged: its review; a slice asked lossless stays lossless: its exact frame in its place in the store, its view never painted again, no button back, LOSSLESS-STAYS, `claude/lossless-stays`, not merged: the owner's word; the window strip on a phone: the tap's full words wrap within the screen, the line above the unfolded bar, WINDOW-STRIP-FIX; the strip reviewed in a browser, one blocker, WINDOW-STRIP-REVIEW; the window strip a thin line, 8 px between the picture and the bar, its counts in the bar, WINDOW-STRIP-THIN; the window live, `?strip=1`, built and timed, a tie, not merged, WINDOW-STRIP; the visit report's receiver bounded: 4 KiB, own Origin, 6 a minute, a report without control bytes kept, about 71 MB a day at worst, VISIT-REPORT-FIX, not merged; the visit report, by the user's choice, kept by nginx, downloadable, VISIT-REPORT, not merged; memory churn fixed after its review: the first picture timed, the order balanced, the docs corrected, MEMORY-CHURN-CLOUD-FIX; memory churn within a load: shared frames shown to pile up past the window, the fix transferred frames, on `claude/memory-churn`, MEMORY-CHURN-CLOUD; the list reviewed, one blocker (a refused pair folded, its exact series no longer opened from the list), LIST-ONE-ROW-REVIEW; fixed, a view folded only where `checkPair` accepts the pair, LIST-ONE-ROW-FIX; the list at `/` one row a study, its views and deliveries its links, a level series never a row, LIST-ONE-ROW, a draft PR into `main`; the scroll's backlog re-reviewed blind, B1 closed, no blocker, PR 478 merged into `claude/eval-release`, SCROLL-BACKLOG-FIX-REVIEW; the scroll's backlog reviewed, one blocker (a partly kept store's fill 7–22 % slower), SCROLL-BACKLOG-REVIEW; fixed, only kept or in-hand frames counted against the read bound, every cell a tie, SCROLL-BACKLOG-FIX; the scroll's backlog: the cache read as the decoders free at G = 1, a frame the reader left dropped from the queue, timed on a node stand-in, SCROLL-BACKLOG; the demo's sets reviewed, made again byte for byte, every id opened by `?series=`, no blocker, PR 479 merged into `claude/eval-release`, SEVERAL-SERIES-SETS-REVIEW; the demo's sets made, SEVERAL-SERIES-SETS; several series re-reviewed, B1 closed, no blocker, PR 476 merged into `claude/eval-release`, SEVERAL-SERIES-FIX-REVIEW; a host of several series opens on their list, its default transport file readable by the web container, SEVERAL-SERIES-FIX; several series of one host, `?series=<id>`, SEVERAL-SERIES; the closed settings' merge re-read, no blocker, PR 461 merged into `claude/eval-release`, SIMPLIFY-BUILD-SETTINGS-FIX-REVIEW; the closed settings removed, PR 461 brought up to the release again, SIMPLIFY-BUILD-SETTINGS-FIX; the three deliveries re-reviewed, B1 closed, no blocker, PR 474 merged into `claude/eval-release`, `view` still the default, FIT-SWITCH-FIX-2-REVIEW), 2026-12-02 (a late level picture no longer evicts a whole, FIT-SWITCH-FIX-2; the three deliveries brought up to the release, FIT-SWITCH-FIX; the live metrics panel re-reviewed, no blocker, PR 470 merged into `claude/eval-release`, DEMO-METRICS-FIX-2-REVIEW; the live metrics panel moved onto the one view after PR 466, re-timed, DEMO-METRICS-FIX-2; re-reviewed, B3, DEMO-METRICS-FIX-REVIEW; the live metrics panel brought up to the release, one count each from the release's own, DEMO-METRICS-FIX; the live metrics panel, `?metrics=1`, DEMO-METRICS; window v0's refusal reviewed, no blocker, PR 472 merged, WINDOW-V0-SWAP-REVIEW; window v0 not swapped in, refused by its rule, stays behind `?window=v0`, WINDOW-V0-SWAP; window v0 timed, refused by its rule, WINDOW-V0-TIMED; one view re-reviewed, no blocker, PR 466 merged into `claude/eval-release` over PR 462, SIMPLIFY-BUILD-VIEW-FIX-REVIEW; one view, the view worker, rebuilt over the release, SIMPLIFY-BUILD-VIEW-FIX; one view, SIMPLIFY-BUILD-VIEW, reviewed, one blocker, SIMPLIFY-BUILD-VIEW-REVIEW; one clock helper re-reviewed, no blocker, PR 462 merged into `claude/eval-release`, SIMPLIFY-BUILD-ONE-FIX-REVIEW; brought up to the release, SIMPLIFY-BUILD-ONE-FIX; a group still decoding no longer asked again from its keyframe, PR 471, reviewed, no blocker, merged; window v0's fix re-reviewed, no blocker, merged into `claude/eval-release` behind `?window=v0`, WINDOW-V0-BUILD-FIX-REVIEW; window v0's review fixed, B1, N1 and N3 with tests, N2, N4 and N5 stated, WINDOW-V0-BUILD-FIX; window v0 built behind `?window=v0`, reviewed: one blocker, not merged; window v0 designed, theory only, WINDOW-V0-DESIGN; reviewed, two blockers, WINDOW-V0-DESIGN-REVIEW; fixed, a refusal predicted, WINDOW-V0-DESIGN-FIX; re-reviewed, both blockers closed, WINDOW-V0-DESIGN-FIX-REVIEW; the system's drawing re-reviewed, no blocker, PR 451 merged, SYSTEM-FLOW-FIX-REVIEW; fixed, SYSTEM-FLOW-FIX; reviewed, three blockers, SYSTEM-FLOW-REVIEW; the WebSocket client chosen from the page's URL, `?client=ws`, RELEASE-WS-SWITCH: [`../CLIENTS.md`](../CLIENTS.md) §Choosing the client; the cache reviewed and merged, CACHE-BUILD-MINIMAL-REVIEW; a group in flight no longer asked again from its keyframe, reviewed and merged, WINDOW-REFETCH-DIAGNOSIS-REVIEW), 2026-12-01 (the whole system drawn from the code, one diagram a flow, SYSTEM-FLOW; a group in flight no longer asked again from its keyframe, WINDOW-REFETCH-DIAGNOSIS; the cache built, CACHE-BUILD-MINIMAL; PR 438 carried into the evaluation release, RELEASE-FIX-438; a frame over the texture limit refused, RELEASE-TEXTURE; a group probed once, at its keyframe, RELEASE-FIX-LAYOUT), 2026-11-25 (the whole groups' window timed again, a non-regressor, WINDOW-WHOLE-GROUPS-MEASURE-3; re-reviewed, WINDOW-WHOLE-GROUPS-FIX-2-REVIEW; by the direction of travel, WINDOW-WHOLE-GROUPS-FIX-2; timed, WINDOW-WHOLE-GROUPS-MEASURE-2; kept on a rock, WINDOW-WHOLE-GROUPS-FIX), 2026-11-24 (whole groups in the view's memory window; the dial before the pair; the exact frame without a request, sized; the next AV1 unit sent while the last is read back, DECODE-OVERLAP), 2026-11-23 (the engines' path fix; the memory a navigation leaves; the view's default memory bound, its second fix and its re-review; stale client code), 2026-11-22 (the README's *Frames*; the asking model, its fix and re-review; series that are not stacks, theory only, its review, fix and re-review), 2026-11-21 (the OpenJPH bump, #425; the engine review, its fix and the re-review), 2026-11-20 (the engine smoke), 2026-11-19 (the engine matrix), 2026-11-18 (the reports' verdict review), 2026-11-15 (the reports' protocol) and 2026-11-14 against `claude/unified-client` `e5b20cba` and
Last verified 2026-12-06 (the client's documents' diagrams parse again and four wordings corrected, CLIENT-DOCS-TRUE-FIX; the client's documents made to say what the code at `claude/release-2026-12-04` `abc59e2c7` does: `View`'s calls, the cine's timer, the exact frame in the store, the credits rule not built, transferred pixels, every message both ways, the browser's flows without the page view, the life of one frame; `claude/client-docs-true`, CLIENT-DOCS-TRUE, its review next), 2026-12-04 (the phone's list and screen as corrected with a hand on the phone, `claude/list-phone` at `6ddd1cc3c`, reviewed and merged into `claude/release-2026-12-04`, LIST-PHONE-REVIEW; the phone's screen reviewed blind and merged into `claude/release-2026-12-04`: one blocker fixed by the reviewer, a tap that brought the panel also pressed the control appearing under the finger (cine, full screen, the finger's mode, the report), now cancelled at the canvas's `touchend` and claimed by `check.mjs --phones`; the report's question no longer covers the panel's controls under `?strip=1`; the desktop's boxes at 1280, 800 and 600 px unchanged; the tap's mutants killed but one equivalent, PHONE-SCREEN-BUILD-REVIEW; the phone's panel restyled, CSS only: one button style 44 px high, the usual four controls one even row from 360 px, the report and *send* quiet, a thin slider with a round thumb, a quiet status line, the slice's number on a soft backing, a fade in and none under reduced motion; `check.mjs --phones` and `--strip` pass, the desktop's boxes at 1280 px unchanged, PHONE-SCREEN-LOOK; the phone's screen built, option A, touch screens only (`pointer: coarse`, chosen once): the picture the whole screen, the bar a panel a tap shows and 5 s take away, the slice's number top left with its missing mark, no page zoom, the strip and the report's question fixed; the tap's four conditions tested and mutated; `check.mjs --phones` and `--strip` turned to the new rules; the desktop's boxes unchanged; `claude/phone-screen-build` from `claude/release-2026-12-04`, PHONE-SCREEN-BUILD, its review next; the pair's check moved re-reviewed blind: B1, B2 and M1 closed, each by its test and its mutant, gate green, no blocker, merged into `claude/release-2026-12-04`, PAIR-CHECK-PLACE-FIX-REVIEW; the pair's two faults fixed on `claude/pair-check-place`, the release's tip merged in: a pair refused while the session dials leaves nothing uncaught, the phone's bar keeps the lossless button's place from the start; two naming mutants killed, PAIR-CHECK-PLACE-FIX, not merged: its review; the pair refused where the demo's series are stored, each bundle against its metadata, and in the page holding the lossless button, not the first picture, `claude/pair-check-place`, not merged: PAIR-CHECK-PLACE-REVIEW; the phone screen design's fix re-reviewed blind: B1 and M1 to M4 closed, the tap rule checked against `touch.js` by simulation, no blocker; two minors: at an end a touch within 5 px of its landing steps a slice, so the tap's third condition is not implied by its second, and option C's landscape buttons overlap the mark; nothing built, PHONE-SCREEN-FIX-REVIEW; the phone screen design fixed after its review: a tap is a touch that never strayed 8 CSS px from where it landed, stepped no slice, lifted within 400 ms, one finger; the number and the mark top left together, the strip, `#counts` and `#ask` placed; option A for touch screens only; its landscape cost stated; the trial recounted at about 70 lines; nothing built, PHONE-SCREEN-FIX; the phone screen design reviewed blind: the bar heights re-measured and matching, option A kept, one blocker (the tap not defined against the scroll's net travel), PHONE-SCREEN-REVIEW, its fix appended; the phone's screen designed around the picture, nothing built: the bar measured (54 to 82 px portrait, 29 px landscape), three options drawn, the picture whole with its controls over it after a tap recommended, the window-and-level button kept by the makers' three-finger pages, `docs/design/phone-screen.md` on `claude/phone-screen`, PHONE-SCREEN; full screen by the browser's API, a control and `f`, the cut-out and home bar kept clear, `claude/full-screen` from `claude/release-2026-12-03`, FULL-SCREEN, for the next release; one exact ask of the viewer's own in flight, the hand's slice first, a press beside it, LOSSLESS-LOST-FIX; a slice shown lossless whose exact frame is lost with the connection keeps the last picture and is asked again, never its view; the slice under the hand asked first, `claude/lossless-lost` from `claude/release-2026-12-03`, LOSSLESS-LOST, its review next; the visit report's first picture is the first painted, whatever it is, and the first exact frame its own field, `firstExactMs`, schema 2, the host keeping 1 and 2, REPORT-FIRST-PICTURE, `claude/report-first-picture`, for the next release; a lifted finger's trail stops when another input moves the slice, `claude/finger-scroll-fix`, reviewed blind, no blocker, merged into `claude/release-2026-12-03`, FINGER-SCROLL-FIX-REVIEW; a finger on the picture scrolls the slices, two pinch and pan, a button for window and level, `claude/finger-scroll` from `claude/release-next`, not merged: its review; a slice asked lossless stays lossless: its exact frame in its place in the store, its view never painted again, no button back, LOSSLESS-STAYS, `claude/lossless-stays`, not merged: the owner's word; the window strip on a phone: the tap's full words wrap within the screen, the line above the unfolded bar, WINDOW-STRIP-FIX; the strip reviewed in a browser, one blocker, WINDOW-STRIP-REVIEW; the window strip a thin line, 8 px between the picture and the bar, its counts in the bar, WINDOW-STRIP-THIN; the window live, `?strip=1`, built and timed, a tie, not merged, WINDOW-STRIP; the visit report's receiver bounded: 4 KiB, own Origin, 6 a minute, a report without control bytes kept, about 71 MB a day at worst, VISIT-REPORT-FIX, not merged; the visit report, by the user's choice, kept by nginx, downloadable, VISIT-REPORT, not merged; memory churn fixed after its review: the first picture timed, the order balanced, the docs corrected, MEMORY-CHURN-CLOUD-FIX; memory churn within a load: shared frames shown to pile up past the window, the fix transferred frames, on `claude/memory-churn`, MEMORY-CHURN-CLOUD; the list reviewed, one blocker (a refused pair folded, its exact series no longer opened from the list), LIST-ONE-ROW-REVIEW; fixed, a view folded only where `checkPair` accepts the pair, LIST-ONE-ROW-FIX; the list at `/` one row a study, its views and deliveries its links, a level series never a row, LIST-ONE-ROW, a draft PR into `main`; the scroll's backlog re-reviewed blind, B1 closed, no blocker, PR 478 merged into `claude/eval-release`, SCROLL-BACKLOG-FIX-REVIEW; the scroll's backlog reviewed, one blocker (a partly kept store's fill 7–22 % slower), SCROLL-BACKLOG-REVIEW; fixed, only kept or in-hand frames counted against the read bound, every cell a tie, SCROLL-BACKLOG-FIX; the scroll's backlog: the cache read as the decoders free at G = 1, a frame the reader left dropped from the queue, timed on a node stand-in, SCROLL-BACKLOG; the demo's sets reviewed, made again byte for byte, every id opened by `?series=`, no blocker, PR 479 merged into `claude/eval-release`, SEVERAL-SERIES-SETS-REVIEW; the demo's sets made, SEVERAL-SERIES-SETS; several series re-reviewed, B1 closed, no blocker, PR 476 merged into `claude/eval-release`, SEVERAL-SERIES-FIX-REVIEW; a host of several series opens on their list, its default transport file readable by the web container, SEVERAL-SERIES-FIX; several series of one host, `?series=<id>`, SEVERAL-SERIES; the closed settings' merge re-read, no blocker, PR 461 merged into `claude/eval-release`, SIMPLIFY-BUILD-SETTINGS-FIX-REVIEW; the closed settings removed, PR 461 brought up to the release again, SIMPLIFY-BUILD-SETTINGS-FIX; the three deliveries re-reviewed, B1 closed, no blocker, PR 474 merged into `claude/eval-release`, `view` still the default, FIT-SWITCH-FIX-2-REVIEW), 2026-12-02 (a late level picture no longer evicts a whole, FIT-SWITCH-FIX-2; the three deliveries brought up to the release, FIT-SWITCH-FIX; the live metrics panel re-reviewed, no blocker, PR 470 merged into `claude/eval-release`, DEMO-METRICS-FIX-2-REVIEW; the live metrics panel moved onto the one view after PR 466, re-timed, DEMO-METRICS-FIX-2; re-reviewed, B3, DEMO-METRICS-FIX-REVIEW; the live metrics panel brought up to the release, one count each from the release's own, DEMO-METRICS-FIX; the live metrics panel, `?metrics=1`, DEMO-METRICS; window v0's refusal reviewed, no blocker, PR 472 merged, WINDOW-V0-SWAP-REVIEW; window v0 not swapped in, refused by its rule, stays behind `?window=v0`, WINDOW-V0-SWAP; window v0 timed, refused by its rule, WINDOW-V0-TIMED; one view re-reviewed, no blocker, PR 466 merged into `claude/eval-release` over PR 462, SIMPLIFY-BUILD-VIEW-FIX-REVIEW; one view, the view worker, rebuilt over the release, SIMPLIFY-BUILD-VIEW-FIX; one view, SIMPLIFY-BUILD-VIEW, reviewed, one blocker, SIMPLIFY-BUILD-VIEW-REVIEW; one clock helper re-reviewed, no blocker, PR 462 merged into `claude/eval-release`, SIMPLIFY-BUILD-ONE-FIX-REVIEW; brought up to the release, SIMPLIFY-BUILD-ONE-FIX; a group still decoding no longer asked again from its keyframe, PR 471, reviewed, no blocker, merged; window v0's fix re-reviewed, no blocker, merged into `claude/eval-release` behind `?window=v0`, WINDOW-V0-BUILD-FIX-REVIEW; window v0's review fixed, B1, N1 and N3 with tests, N2, N4 and N5 stated, WINDOW-V0-BUILD-FIX; window v0 built behind `?window=v0`, reviewed: one blocker, not merged; window v0 designed, theory only, WINDOW-V0-DESIGN; reviewed, two blockers, WINDOW-V0-DESIGN-REVIEW; fixed, a refusal predicted, WINDOW-V0-DESIGN-FIX; re-reviewed, both blockers closed, WINDOW-V0-DESIGN-FIX-REVIEW; the system's drawing re-reviewed, no blocker, PR 451 merged, SYSTEM-FLOW-FIX-REVIEW; fixed, SYSTEM-FLOW-FIX; reviewed, three blockers, SYSTEM-FLOW-REVIEW; the WebSocket client chosen from the page's URL, `?client=ws`, RELEASE-WS-SWITCH: [`../CLIENTS.md`](../CLIENTS.md) §Choosing the client; the cache reviewed and merged, CACHE-BUILD-MINIMAL-REVIEW; a group in flight no longer asked again from its keyframe, reviewed and merged, WINDOW-REFETCH-DIAGNOSIS-REVIEW), 2026-12-01 (the whole system drawn from the code, one diagram a flow, SYSTEM-FLOW; a group in flight no longer asked again from its keyframe, WINDOW-REFETCH-DIAGNOSIS; the cache built, CACHE-BUILD-MINIMAL; PR 438 carried into the evaluation release, RELEASE-FIX-438; a frame over the texture limit refused, RELEASE-TEXTURE; a group probed once, at its keyframe, RELEASE-FIX-LAYOUT), 2026-11-25 (the whole groups' window timed again, a non-regressor, WINDOW-WHOLE-GROUPS-MEASURE-3; re-reviewed, WINDOW-WHOLE-GROUPS-FIX-2-REVIEW; by the direction of travel, WINDOW-WHOLE-GROUPS-FIX-2; timed, WINDOW-WHOLE-GROUPS-MEASURE-2; kept on a rock, WINDOW-WHOLE-GROUPS-FIX), 2026-11-24 (whole groups in the view's memory window; the dial before the pair; the exact frame without a request, sized; the next AV1 unit sent while the last is read back, DECODE-OVERLAP), 2026-11-23 (the engines' path fix; the memory a navigation leaves; the view's default memory bound, its second fix and its re-review; stale client code), 2026-11-22 (the README's *Frames*; the asking model, its fix and re-review; series that are not stacks, theory only, its review, fix and re-review), 2026-11-21 (the OpenJPH bump, #425; the engine review, its fix and the re-review), 2026-11-20 (the engine smoke), 2026-11-19 (the engine matrix), 2026-11-18 (the reports' verdict review), 2026-11-15 (the reports' protocol) and 2026-11-14 against `claude/unified-client` `e5b20cba` and
`claude/direction`'s line doc of 2026-11-12; the owner's decisions of 2026-11-14 to 16 folded 2026-11-17 from
`claude/work-ledger:docs/queue-client-2026-11-14.md`.
The product: [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product. The design, its rules, decisions and open
questions: [`../client/design.md`](../client/design.md); the findings: [`../client/evidence/`](../client/evidence/).

## Goal

The browser client a 2D viewer will sit on: fast fills and low on-demand latency on a phone over lossy wireless, every
exact frame bit for bit, and only checked claims on screen.

## One view

Since 2026-12-02 (SIMPLIFY-BUILD-VIEW, `claude/simplify-build-view`, PR 466, merged into `claude/eval-release`) the view
worker is the one view, on phones and desktops, as round 2 picked it (row VIEW-DECISION). Removed: `?view=page` (refused
by name), the page view's path in `viewer.js`, the controller's ask-by-ask path, the four start settings (now the code:
the page dials, the worker boots before the metadata, WebGL after the dial, a short want rides the dial) and the
page's cine timer (`play` runs on the view worker's own). Reviewed (SIMPLIFY-BUILD-VIEW-REVIEW, PR 466 §Review): 16 files
conflicted with the release; SIMPLIFY-BUILD-VIEW-FIX merged `claude/eval-release` `86f19817d` in and redid the removal
over the cache, the re-ask, `?client=ws` and window v0 (PR 466 §Fix). **The page view's last commit is
`23367a270`** (`claude/eval-release` just before PR 466's merge, with the cache and PR 462's clock helper), tagged
`view/page-last` (*corrected 2026-12-06*: it read "not pushed", the cloud's git proxy having refused it; the tag is on
`origin` since, at `23367a270`).
Fixed (PR 466 §Fix): the view worker's join of the page's dial and a withheld frame in the cine tested, 15 mutants killed;
the rebuild ties the parent's view worker on 12 interleaved rounds (fill 1.011 [0.876–1.110], measured, SwiftShader, 200
160×160 frames); `gate.sh --quick` OK; `demo-check.mjs` passed on `dbts_b1-q8-g8`. Re-reviewed with no blocker and merged (SIMPLIFY-BUILD-VIEW-FIX-REVIEW, PR 466 §Re-review), over PR 462, gate green on the merged tree.

## In flight

* **A view frame lost in an outage** (2026-12-06, `claude/outage-withheld` from `claude/release-2026-12-07` `972b5fe3b`, no PR yet,
  nothing merged; its review owed): a lost view frame is no longer withheld after one more ask; it stays owed and is wanted again
  1 s after each loss while the want names it (`controller.js` `refused`, `#lostOnce` removed). Theory, Chromium's dial throttle,
  results: [`../client/evidence/a-frame-lost-in-an-outage.md`](../client/evidence/a-frame-lost-in-an-outage.md).
* **A decoder holds its group while the want owes its next frame** (GROUP-HOLD-LOSS, 2026-12-06, `claude/group-hold-loss` from
  `claude/release-2026-12-07`, not merged): on a lossy link an ended run's frame lost its record when an ask landed, the decoder waiting
  for it took a keyframe, and the frame, asked again, failed as an orphan, so the view withheld that slice for the session.
  `holdsAGroup` now also counts the want; a test in `client/view/window.test.mjs` reproduces the failure, mutated. Timed interleaved
  against the parent (rows in `claude/work-ledger:docs/queue/GROUP-HOLD-LOSS/`): ties on `g8` RT LTE and LOSS and `g1` RT CLEAN; the
  parent's page failed 3 of 30 `g8` LOSS visits, the fix's 0 of 15. Owed: its review.
* **The release of 2026-12-07** (RELEASE-1207, `claude/release-2026-12-07` from `claude/release-2026-12-04` `abc59e2c7`, draft
  PR 494 into `main`, not merged: the owner's word): the six branches named in its body, each at the commit its last review read,
  OPEN-DIAL-FIRST-FIX-2-REVIEW's M1 and DESIGN-MAP-STALE-REVIEW's m1. The merged gate found a page that threw at load when an AV1
  view names no valid exact series (the 12-04 release's line, so PR 493 too); fixed in `e6121d69a`. Reviewed: one blocker, a dialling link
  loaded the TypeScript client whatever client the host's transport file names; fixed 2026-12-05: the list writes dialling links only for
  the TypeScript client, and a kept one is refused by name once the file names another (`open-dial-first.md` §1); the device's cache key
  tested. Owed: the fix's review, then the owner's word.
* **A frame checked `false` is blocked, never painted** (2026-12-05, `claude/exact-failed-blocked` from `claude/release-2026-12-04`,
  row EXACT-FAILED-BLOCKED, PR 450's F4): `controller.js` `take` withholds it on every delivery, the slice cleared and marked
  *NOT EXACT — <reason>, not shown*, never asked again in the session; a frame checked `true` takes the parent's path. Tests in
  `view/controller.test.mjs` (the new one fails on the parent), eight mutants killed. For the release after; review
  EXACT-FAILED-BLOCKED-REVIEW.

* **The decoder manifest preloaded with the page** (2026-12-06, `claude/manifest-preload` from `claude/release-2026-12-07`
  `972b5fe3b`): `index.html` preloads `decode/wasm/build/manifest.sha256`, which the dial waited for once `viewer.js` ran;
  a cold direct open of a dialling link dials and paints frame 0 about one round trip sooner (0.96 to 1.11 rt, an A/A
  tie, the second visit a tie), *measured*, its cell and scope in
  [`../client/evidence/manifest-preload.md`](../client/evidence/manifest-preload.md); pinned by `list.test.mjs`. Owed: its
  review; then for the next release.
* **The client's documents say what the code does** (2026-12-06, `claude/client-docs-true` from `claude/release-2026-12-04`
  `abc59e2c7`, docs only, no PR: it joins the next release after its review). Corrected in place, each against its code:
  [`../design/client.md`](../design/client.md) §1 (`View` has no `optimal()`; its calls and events as built) and §2 (the
  life of one frame, ten steps, a file and a function each); [`../client/design.md`](../client/design.md) and its page
  (one view, the cine on the view worker's timer, the exact frame in its slice's place, the credits rule decided and not
  built, transferred pixels the default, the cache the downloader's); [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The
  system (the browser's flows redrawn, the page view gone) and §Messages (12 to the downloader, 12 back, the decoder's
  frame, and the view worker's intents, calls and events, each with its sender). Its review's blocker closed (CLIENT-DOCS-TRUE-FIX):
  the two sequence diagrams whose `;` broke the parse (§The fill, §Cine) now render, with every Mermaid block of the
  three files, in Mermaid 10.9.1 and 11.4.1; the stale `cache` scope, the visit report's `metrics`, `hold`'s order and
  the unbuilt credits moved under Decided. Left: `client/view/view.js` line 31's comment still lists `cache` (code, not
  docs). Its re-review next.

* **The phone's screen, corrected with a hand on the phone** (2026-12-04, `claude/list-phone` on
  `claude/phone-screen-build-review`; one Galaxy S23, Chrome, home Wi-Fi, `dbts_b1` and ultrasound clips). Each commit names its repair; the
  rules are in [`../../client/README.md`](../../client/README.md) §The viewer:
  * **The series list**: on a narrow screen a block a study, its ways to open it as buttons; above it three checkboxes turn on `?strip=1`,
    `?metrics=1` and `?overlay=1`, carried by the links and the way back (`withExtras`).
  * **The live numbers** in a reader's words: slices ahead and behind, *idle* or the Mbit/s and the MB received; the cache's counts in the
    panel's `title`, where `series-check.mjs` and `level-check.mjs` read them; round trip and loss only where the browser counts them.
  * **The strip's counts**: *memory*, *cache*, *coming*, *not asked*, no total; on a touch screen always seen, 20 px the picture gives.
  * **The panel**: icons, the way back first, *lossless* a word and no longer blue; `?overlay=1` bottom left, unseen under the panel.

  **The owner's answers**, by hand: the version accepted; the panel's 5 s right; the scroll under a mirrored screen slower "possibly a bit,
  but unnoticeable". *Seen on the phone* by a script, before the numbers and the counts were reworked: the strip's line turns from memory to
  cache behind the reader, and a page opened again shows the kept slices at once. **Green**: the full gate on `e981d67e4`, 60 steps
  (`claude/work-ledger:docs/queue/LIST-PHONE-GATE.md`). **Not tried**: an iPhone, a tablet, Firefox on a phone. **Known until 2026-12-05**,
  and worse than written: at 320 px the counts wrapped to two lines even folded, three-digit counts or not, and spelled out at 360
  and 412 px too; their second line covered the panel's buttons (*report* among them) and the picture's last 20 px. **Corrected** by
  PHONE-SCREEN-DEFECTS (`claude/phone-screen-defects`, 2026-12-05; headless Chromium, touch emulated, a 515-frame copy of the
  contract's grey frame): the counts take the lines they wrap to and the picture and the panel end above them (`--counts`), one
  resize at 320 px when their first text comes, none during a fill; `?metrics=1`'s wrap (`445a01d5e`) gives the desktop's box
  unchanged at 800, 1024 and 1600 px and keeps a long line clear of the slider; `check.mjs --phones` claims both. Rows:
  `claude/work-ledger:docs/queue/PHONE-SCREEN-DEFECTS/`. **Reviewed**
  blind and merged into `claude/release-2026-12-04` (LIST-PHONE-REVIEW): a long id widened a phone's list past its screen and the
  list's buttons and checkboxes were 36 px to touch, both fixed in `client/viewer/list.html`; a phone turned on its side still gets the
  desktop's table, as before the branch.
* **A slice asked lossless comes back once the exact server does** (LOSSLESS-BACK, 2026-12-04, `claude/lossless-back` from
  `claude/release-2026-12-04` `c299b0c32`; for the release after, not merged): the browser holds dials back after failed
  ones, longer than the 5 s dial deadline, so the page stopped reaching a restarted server; the deadline now doubles with
  each dial it ends. Why, the source and the rows: [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Re-dial and re-issue and
  `claude/work-ledger:docs/queue/LOSSLESS-BACK.md`. Reviewed blind, no blocker (LOSSLESS-BACK-REVIEW). Then, 2026-12-05,
  LOSSLESS-BACK-M2 on the same branch: a lost exact ask always waits, so a slice pressed while the exact server is down is
  named not ready and asked again while near, never failed back to its view (Amendments 13, 21); a test that only a
  timed-out dial lengthens the next, up to 120 s; the docs corrected in place. Rows:
  `claude/work-ledger:docs/queue/LOSSLESS-BACK-M2.md`. Owed: LOSSLESS-BACK-M2-REVIEW; the together probe on `dbts_b1`
  (not in this container).
* **The phone check's flakes** (FULL-SCREEN-CHECK-FIX, 2026-12-05, `claude/full-screen-check-fix` from
  `claude/release-2026-12-04` `c299b0c32`, not merged): `client/viewer/check.mjs --phones` failed some loaded runs on two
  races of its own, not of the page's layout: it tapped the picture twice blind past the panel's 5 s, and it tapped before
  the page had wired the touch screen (the status line reads a frame during the connect). The check now reads the panel
  and waits for the slider; 60 of 60 runs pass, idle and beside three busy cores. Rows and the forced runs:
  `claude/work-ledger:docs/queue/FULL-SCREEN-CHECK-FIX/`. Owed: its blind review.
* **Full screen** (FULL-SCREEN, 2026-12-04, `claude/full-screen` from `claude/release-2026-12-03` `1d02a7188`; Amendment 16
  of `claude/work-ledger:docs/queue-2026-11-30.md`): the rules in [`../../client/README.md`](../../client/README.md)
  §The viewer, *Full screen*; sources, what an iPhone would take and what a hand must check in
  [`../client/evidence/full-screen.md`](../client/evidence/full-screen.md). Reviewed blind by FULL-SCREEN-REVIEW, no blocker,
  its M1 (Escape in full screen) checked in `client/viewer/check.mjs`; in `claude/release-2026-12-04`. Owed: a hand on
  a phone and an iPad.
* **The dial before the metadata** (2026-12-04, `claude/open-dial-first` from `claude/release-2026-12-03` `1d02a7188`):
  a dialling link (`client/viewer/dial-link.js`) where the host's certificate is trusted; built, its harness
  `lab/page-open/list-click.mjs`, its cell and verdict in [`../client/evidence/open-dial-first.md`](../client/evidence/open-dial-first.md).
  Reviewed (one blocker: a stale port failed with a connect error, not by name); fixed 2026-12-04, the link's URL checked
  against the series' transport file, read beside the metadata, browser check `lab/page-open/stale-port.mjs`
  (OPEN-DIAL-FIRST-FIX). Re-reviewed (one blocker: the URL compared as text, the list parsing it); fixed 2026-12-04, both parsed,
  the stale-port check in the gate's browser steps (OPEN-DIAL-FIRST-FIX-2). Owed: OPEN-DIAL-FIRST-FIX-2-REVIEW; then for the next release. LIST-PRELOAD (the viewer's code loaded from the list, the
  page's two static preloads) waits on it.
* **The client's two APIs for V0, options** (API-V0-OPTIONS, 2026-12-06, `claude/api-v0` from `main`): [`../design/api-v0.md`](../design/api-v0.md), read at `claude/release-2026-12-07` `972b5fe3b` and the three deletion probes. Recommended, nothing built or decided: the downloader's `fill`, `cancel` and generation out, the consumer's own Worker out, `recycleAtBytes` kept until an Apple device is checked; `View.tick` out and one lab door probed; one typed config; the exact path A for V0; the native protocol off by default (PR 496). Six owner decisions at the page's end.
  Reviewed blind (API-V0-OPTIONS-REVIEW, 2026-12-06, `docs/queue/API-V0-OPTIONS-REVIEW.md` on `claude/work-ledger`): one blocker, D2's product/lab split (`View.close` lab-only, `View.valueAt` called by its own test alone), corrected on the page (`cb69efacd`); two minors and three nits left for the owner's reading.
* **A finger scrolls the slices** (2026-12-03, `claude/finger-scroll` from `claude/release-next` `c2176f34b`; Amendment 14
  of `claude/work-ledger:docs/queue-2026-11-30.md`): the rules in [`../../client/README.md`](../../client/README.md)
  §The viewer, *Touch on the picture*; sources, the distance's reason, the browser check and what a hand must check on a
  phone in [`../client/evidence/finger-scroll.md`](../client/evidence/finger-scroll.md). Reviewed, no blocker, merged
  into `claude/release-2026-12-03`; a lifted finger's slices still stepped after another input moved the slice: fixed on
  `claude/finger-scroll-fix` (2026-12-03; any other input during the trail wins, the trail stops there; reviewed, no
  blocker, merged into `claude/release-2026-12-03` 2026-12-04); not tried on a phone.
* **A slice asked lossless stays lossless** (LOSSLESS-STAYS, 2026-12-03, `claude/lossless-stays` from `claude/eval-release`
  `c5b811b9b`; Amendment 13 of `claude/work-ledger:docs/queue-2026-11-30.md`): the rule in
  [`../../client/README.md`](../../client/README.md) §Optimal quality, exact on request; the cost of one exact decoder in
  [`../client/evidence/a-slice-asked-exact.md`](../client/evidence/a-slice-asked-exact.md). LOSSLESS-STAYS-REVIEW next; merged only on the owner's word.
  It conflicts with `claude/visit-report` (PR 483) on one line, the button's click; `claude/device-round-3:lab/devices/release-page.js`'s
  `losslessTwice` waits for the button on its second press, which no longer shows.
* **A lost exact frame of a slice shown lossless** (LOSSLESS-LOST, 2026-12-04, `claude/lossless-lost` from
  `claude/release-2026-12-03` `1d02a7188`): such a slice keeps the last picture, named not ready, and is asked again while
  near until the frame comes. Reviewed (one blocker: asked at once whatever was in flight, a fast scroll back put one ask
  in flight per slice passed); fixed by LOSSLESS-LOST-FIX: one exact ask of the viewer's own in flight, the slice under the
  hand first, a press beside it. Rules in [`../../client/README.md`](../../client/README.md) §Optimal quality, exact on
  request. LOSSLESS-LOST-FIX-REVIEW next; for the next release. Not tried in a browser with the exact server stopped.

* **The window strip** (WINDOW-STRIP, 2026-12-03, `claude/window-strip` from `claude/eval-release` `c5b811b9b`, draft PR 481; not merged:
  the owner's word): `?strip=1`, off by default, a cell a frame along the picture's foot, each **ready to show**, **on
  this device**, **on the way** or **not asked for**, and the four counts ([`../../client/README.md`](../../client/README.md)
  §The viewer, *`?strip=1`*). Read from the client's own state in the view worker (`controller.strip()`: the store, its
  owed misses, the consumer's `kept`); the downloader now tells the consumer what its cache holds at the open, on each
  write and on each drop. Tests: controller, consumer, downloader and `strip.test.mjs`, 16 mutants killed; the viewer
  check `--strip` under a fill, `?window=v0` and on demand, and an on-demand reopen in `--tabs` that shows the frames of
  earlier visits as kept (three browser mutants killed). Timed interleaved against the parent with an A/A arm
  (`lab/window-strip/time.mjs`, rows and `summary.py` output `lab/window-strip/rows/time-1203*`; 24 rounds, a Williams
  order of A, A2 (both the parent), B (off), S (on); a fresh profile a run; 200 copies of the contract's 16-bit grey
  codestream over loopback; headless Chromium on SwiftShader, a 4-core cloud host; the lab's 25 slices/s sawtooth from
  frame 0 on screen, under a fill and on demand): every cell a tie, inside the A/A floor. On, against the parent: first
  picture +0.1 ms [−14.4, +12.1] (fill) and −6.2 ms [−10.8, +11.8] (on demand), fill +0.1 ms [−19.2, +13.5], each step's
  frame first painted +0.0 ms [−0.1, +0.1] after the step (4.2 and 5.0 ms medians), the time a step's frame was missing
  unchanged (0.0 and 0.4 ms); the A/A floor first picture +2.5 [−9.2, +20.0] and +2.2 [−2.3, +10.4], fill −0.5 [−9.3,
  +16.8]. Seen at a phone's width (Pixel 7 emulated) with 515 frames and in a JPEG at quality 20: the counts and the
  four states read. The first run stopped at a 30-minute limit in round 13; its partial round was dropped and rounds 13–23
  run again (`FIRST=13`).
  Limits: a frame whose disk write fails once the memory store is full too leaves the cache unseen by the strip; the
  exact series of a pair is not on it; not seen on a real phone; the timing's series is small and fills in ~0.3 s, so a
  scroll during a long fill and the keep part of `?window=v0` are not timed (only checked in the browser).

  **A thin line** (WINDOW-STRIP-THIN, 2026-12-03, the same branch and PR): the strip is a canvas 8 px tall between the picture
  and the bar, covering no picture (`body.strip` takes its room from the picture before the view is sized), no box behind it;
  heights 2, 4, 6 and 8 px by state, the reader's place a white mark edged in black. The counts sit in the bar in short words
  (*ready*, *kept*, *coming*, *not asked*); a pointer over the line or the counts shows them in full (`title`), a tap unfolds
  the bar and spells them out. The checks read the full words from the title and check the line's height and that it lies
  between the picture and the bar. Not re-timed: the drawing is the same per change on a smaller canvas, and the counts' write
  is the same size. Pictures at a phone's width and halved at JPEG quality 20: `claude/work-ledger:docs/queue/WINDOW-STRIP-THIN/`.
  **Reviewed** (WINDOW-STRIP-REVIEW, 2026-12-03, `c0c6eab18`): eleven moments of an open, a scroll, a turn and a reopen, the line's
  pixels read back against its counts and the device's store, every cell true (*measured*); re-timed, 8 interleaved rounds with an
  A/A arm, no slowdown shown. One blocker: on a phone (Pixel 7 emulated, 412 CSS px) the tap's full words ran 493 px and were cut.
  **Fixed** (WINDOW-STRIP-FIX, 2026-12-03): unfolded, the counts take the bar's whole row and wrap between counts, each count whole;
  the line moves above the unfolded bar (a `ResizeObserver` on the bar, which also spells the counts out however the bar unfolds).
  `check.mjs --strip` taps the line on an emulated Pixel 7 and holds the counts within the screen and the line above the bar,
  unfolded and folded again; both mutants (the wrap removed, the line not moved) fail it. The level case of the controller's
  test asks a whole, so dropping `% n` on the owed frames fails it; `cache.kept()` is the listed frames alone (at the open, all
  there is). Not re-timed: nothing on the drawing's path changed. Pictures: `claude/work-ledger:docs/queue/WINDOW-STRIP-FIX/`.
* **Memory within a load** (MEMORY-CHURN-CLOUD, 2026-12-03, `claude/memory-churn`, not merged, no PR asked): on
  `claude/eval-release`, a cine past the 256 MiB window piles up every frame it decodes again as a `SharedArrayBuffer`
  until a collection, 16.8 MiB a decode, 5.0–9.7 GB of renderer in 90 s on `dbts_b1`; transferred `ArrayBuffer` frames stay
  at 0.85–1.0 GB; fill and first picture timed balanced, 8 rounds a series, no slowdown and no gain resolved, up to 7 % slower
  not excluded on `dbts_a1`'s fill and `dbts_b1`'s first picture (measured, headless Chromium, one cloud host:
  [`../client/evidence/navigation-memory.md`](../client/evidence/navigation-memory.md) §7). The branch flips the default to
  transferred frames, `pixels: "shared"` the lab's old arm (`"transfer"` refused); adoption is Experiment 3's rule, its Firefox cell and the
  phone's cell M2 not run. Reviewed by MEMORY-CHURN-CLOUD-REVIEW (two blockers); fixed by MEMORY-CHURN-CLOUD-FIX (the first picture
  timed, the docs say transferred frames, a decode's result names its buffer `pixels`); no row merges it.
* **The scroll's backlog** (SCROLL-BACKLOG, 2026-12-03, `claude/scroll-backlog`, a draft PR into `claude/eval-release`):
  `downloader.js`'s `serveKept`: at G = 1 the cache read no further ahead than the decoders take; a frame read for a want and
  not yet with a decoder leaves the queue once outside the want's next frames, its bytes kept; the queue in the want's order.
  Tests S1–S5, S7–S9, every mutant failing one. Timed on a node stand-in (the real controller and downloader, fixed decode
  times): no slowdown in any cell; at 10 decodes a second and a 25/s scroll the last picture 2.0 s → 0.76 s (G 1), 1.2–1.7 s →
  0.9–1.4 s (G 8); at 21 decodes a second a tie, and no backlog forms there, so the phone's stall is not yet explained
  (measured on the stand-in; [`../client/evidence/cache-plan.md`](../client/evidence/cache-plan.md) §11.16). The phone's
  G-scroll cell decides.
  Reviewed blind, one blocker (SCROLL-BACKLOG-REVIEW, PR 478 §Review, B1: frames the wire still owed counted against the read
  bound, so with frames 8–49 of 50 kept the fill was 7–22 % slower); fixed (SCROLL-BACKLOG-FIX, PR 478 §Fix): only kept or
  in-hand frames count, test S10 mutated; the partly kept cells and the earlier ones a tie against the parent (measured on the
  stand-in, cache-plan.md §11.16); the unfixed change's sooner first picture in the partly kept cell is given back.
  Re-reviewed blind (SCROLL-BACKLOG-FIX-REVIEW, PR 478 §Fix review): B1 closed, every cell re-timed a tie, no blocker; merged.
* **The list, one row a study** (LIST-ONE-ROW, 2026-12-03, `claude/list-one-row`, a draft PR into `main`, not merged by a row):
  `viewer/list.js` groups the host's ids by the metadata, not the names: an exact series that AV1 views name (`exactSeries`)
  is one row with a link for each view (by its groups where there are several), its exact series and its resolution preview
  (`?delivery=`, the level series found by the viewer's own `deliveryOf` and its `resolutionPreview`); a level series is never a
  row; any other id keeps its row. `list.test.mjs` (16 mutants, each failing it); `series-check.mjs` lists a study as one row
  and fills its exact and resolution-preview links exact in headless Chromium (the views are metadata only, not dialled).
  Not timed: the list is not on a frame's path. Reviewed blind (LIST-ONE-ROW-REVIEW, its status file on `claude/work-ledger`):
  one blocker, B1: a view was folded into its exact series' row without the viewer's `checkPair`, so an exact series the viewer
  refuses to pair (no `xxh3-64` digests) could no longer be opened from the list; two nits. Fixed (LIST-ONE-ROW-FIX): a view folds
  in only where `checkPair` accepts the pair, else both keep their rows as before; `list.test.mjs` covers it (the `checkPair`
  line's mutant fails it) and `series-check.mjs` serves such a pair, two rows, its exact series filled from its own link
  (fails on the unfixed `list.js`); N2 fixed in `client/README.md`, N1 left (two views alike but for their depth read alike;
  the demo's sets have none). Waiting: LIST-ONE-ROW-FIX-REVIEW, then the owner's word.
* **Several series of one host** (SEVERAL-SERIES, 2026-12-03, `claude/several-series`, a draft into
  `claude/eval-release`): `?series=<id>` opens one of the series a host serves by series id; one `series-server --root`
  serves them all, laid out by `scripts/series-root.sh`, each id's transport file naming its own session URL, which
  keys its cache; such a host's `/` lists them and the viewer links back to it, a host of one series opening it at `/`
  as before (Amendment 7, SEVERAL-SERIES-FIX); `dev-server.py --series-dir` and the web image's `EVERY_SERIES` serve them alike
  ([`../../client/README.md`](../../client/README.md) §The viewer, *Several series*). Tests mutated; the page checked in
  headless Chromium (`viewer/series-check.mjs`, two series of one host, a restart followed, bad ids refused, the list
  at `/` and the way back, a host of one series without one).
  The page without `?series=` timed interleaved against its parent, 60 pairs, a tie (*measured*: first picture median
  paired difference 0 ms, 95 % CI −9 to 9; fill +7.5 ms, −7 to 24; the contract's grey frame ×24, loopback, one 4-core
  container, headless Chromium on SwiftShader; rows `claude/work-ledger:docs/queue/SEVERAL-SERIES/time-rows.jsonl`).
  Reviewed blind, one blocker (SEVERAL-SERIES-REVIEW, B1: under `EVERY_SERIES` the default transport file was `0600`,
  so the web container's nginx refused it); fixed with a mutated test, with N1 (the transport volume emptied on every
  start), N2 (the id check tested) and N3 (ASCII ids in `dev-server.py`) (SEVERAL-SERIES-FIX). The one-series `/` timed
  again after the list's change, 60 pairs, a tie (*measured*: first picture +0.5 ms, 95 % CI −4.0 to 3.0; fill +2.0 ms,
  −4.5 to 4.0; the same fixtures; `claude/work-ledger:docs/queue/SEVERAL-SERIES-FIX/timing.md`).
  Re-reviewed (SEVERAL-SERIES-FIX-REVIEW, 2026-12-03): B1 closed (`b1.sh`: 403 before the fix, 200 after, nginx 1.24),
  its test mutated, `check_equivalence.sh --local` equivalent on 19 paths, the full gate green on the merged tree, merged
  `--no-ff`; one non-blocker left: nginx's `if ($arg_series)` is false for `?series=0`, so a series of id `0` lists (PR 476 §Fix review).
  The sets (the brief's item 5, SEVERAL-SERIES-SETS, 2026-12-03, `claude/several-series-sets`): `scripts/demo-series.sh`
  takes the sets to make, twelve by default, each exact, its level series and its Q 8 views (DBT G 1 and 8, the rest G 8),
  a refusal by name (`--plan`, tested, mutated); a view past AV1 level 5 kept only if WebCodecs decodes it. Run once here,
  884 s on 4 cores: 40 series, 1.4 GB, every id laid out by `series-root.sh`; `usb_cine_rgb`'s view refused (grey only);
  `dbts_b_max`'s level-6 views decode through WebCodecs in headless Chromium (*measured*, x86-64 only). Reviewed blind (SEVERAL-SERIES-SETS-REVIEW, 2026-12-03): made again
  from scratch, 832 s, every byte count equal; all 40 ids laid out by `series-root.sh`, listed at `/` and opened by
  `?series=` from one `--root` server (first frame, SwiftShader); no blocker, four non-blockers (PR 479 §Review); merged. The image itself not run (no container
  daemon in the session; its start and nginx checked by `server_start_test.sh` and `check_equivalence.sh --local`).
* **The closed settings removed** (SIMPLIFY-BUILD-SETTINGS, 2026-12-01, `claude/simplify-build-settings`, PR 461,
  reviewed with no blocker 2026-12-02, SIMPLIFY-BUILD-SETTINGS-REVIEW, its merge refused; brought up to the release again 2026-12-03, SIMPLIFY-BUILD-SETTINGS-FIX): `simplify-fable.md` §6.2 C3–C5 under the owner's yes (Amendment 2): `waitAhead`, `span`,
  `holdEveryOther`, `refill`'s other modes, `openingAsk: false`, `wireBuffers`, the WebCodecs try over 10 bits, `mixed`
  and the scalable preview; the product's code −95 +54 lines (`client/` without its tests). Kept against the audit:
  `refuseWebCodecs`, the demo check's lever (`README.md` §Demo). Found on the way and fixed: a re-dial whose URL
  carries the owed fill was never judged silent, hidden from the rig by its `openingAsk: false` default. Timed,
  10 ABBA rounds on a 200-frame 16-bit HTJ2K series in headless Chromium (SwiftShader, loopback, one 4-vCPU
  container): every cell a tie or faster (measured); [`../client/design.md`](../client/design.md), *Settings removed 2026-12-01*.
  SIMPLIFY-BUILD-SETTINGS-FIX (2026-12-03): `claude/eval-release` `ca3383225` merged in (`c31ff3dd6`, 14 files, each
  keeping the tip's one view, start order, window v0, level series and metrics panel beside PR 461's removals); the
  eight mutants re-run, all killed; the full gate green (741 s, decoders rebuilt in Docker); timed against the tip with
  an A/A arm, 20 ABBA rounds, a tie on fill, first picture and on demand (measured; PR 461 §Fix).
  SIMPLIFY-BUILD-SETTINGS-FIX-REVIEW (2026-12-03): the resolution re-read, no blocker; the full gate green on the merged
  tree (835 s, decoders rebuilt in Docker); merged `--no-ff` (`0255f610c`), then its two leftover lines fixed (`a091d5244`; PR 461 §Fix re-review).

* **Three deliveries from the URL** (FIT-SWITCH, 2026-12-02, `claude/fit-switch`, a draft into `claude/eval-release`;
  Amendment 3): `?delivery=view` (default), `exact`, `level`, the last a resolution preview from a level series
  beside the exact one, where the frame shrinks onto the canvas by 2 or more, else the exact series by name
  ([`../../client/README.md`](../../client/README.md) §Deliveries, its timing and quality). Tests mutated, the page
  checked in headless Chromium on both views of the time. Owed: the deploy image serves no level series; a phone; a real link.
  Its PR was never opened and the release moved under it; FIT-SWITCH-FIX merged `claude/eval-release` `8233112a7` in
  (11 conflicts, resolved in the one view's shape): a prefix read from the cache joins its rest as one from the wire,
  a level picture decoded after its whole is let go, `?window=v0` under a level series is refused by name; the level
  check runs on 24 frames, a revisit read wholly from the cache; 24 mutants, 23 killed, one equivalent; timed against
  the tip with an A/A on `dbts_b1`'s view, a tie, and `level` there again (client/README.md §Deliveries, *Timed again*).
  Reviewed (FIT-SWITCH-FIX-REVIEW): B1, a level picture late after its whole evicted another whole from a full store.
  FIT-SWITCH-FIX-2: `Controller.take` decides before the put (a late level picture counted and acked, not stored; a
  whole lets its level picture go first); a step under a level series settles on either part; five tests' claims, five
  mutants caught; the default delivery's path unchanged by the diff (no timing). Re-reviewed (FIT-SWITCH-FIX-2-REVIEW,
  2026-12-03): the three cases pass, six mutants caught, full gate green; merged `--no-ff`, `view` still the default.

* **The live metrics panel** (DEMO-METRICS, 2026-12-02, `claude/demo-metrics`, PR 470, a draft into
  `claude/eval-release`; queue 2026-11-30 Amendment 1, 20:35): `?metrics=1`, off by default, polls `view.metrics()`
  once a second in the view worker (the one view since PR 466): the window held and frames decoded ahead in the reading direction, frames the cache
  took (of them kept ahead) and read from it, mean download (`wireMs`, from the ask or any frame's last byte, the
  later), decode and paint times, Mbit/s of the frames' coded bytes in. **Chromium 158 has no WebTransport
  `getStats`**, so round trip and loss show only where it exists (Firefox; not run here), and the loss is of the
  client's sent packets, not the frames' direction; `navigator.connection.rtt` read 100 ms on loopback and is not
  shown. No wire message. First timed interleaved against `d15ef333c` (rows `lab/demo-metrics/rows/fill-1202.tsv`): a
  tie. Reviewed (PR 470 §Review): two blockers, the merge onto the release and its counters beside the release's.
  Fixed (DEMO-METRICS-FIX): merged with the release, the panel reads the downloader's `arrivals` and the consumer's
  `cached` (no counter of its own), the poll survives a failed call; timed interleaved against the new parent `86f19817d`
  (`lab/demo-metrics/fill.sh`, rows and `summary.py` output `lab/demo-metrics/rows/fill-fix-*1202*`; a synthetic
  200-frame HTJ2K series over loopback, headless Chromium 158 on SwiftShader, a 4-core cloud host): the panel off, a
  tie in both views (fill and first picture within the A/A floor); on, the worker view's fill −14 ms [−36, +1] and
  first picture −10 ms [−16, −2], under `?window=v0` fill −22 ms [−30, −8]; the page view's first picture +12 ms
  [−3, +28] over 32 rounds, not resolved and under the 30 ms floor. No slowdown. Limits: the series fits the
  window, so `?window=v0`'s keep part never runs; a ~0.3 s fill sees at most one poll; the round trip and loss
  lines are not run (no `getStats` in Chromium 158).
  Re-reviewed (DEMO-METRICS-FIX-REVIEW): B1, B2, M1 and m1 closed; mutants 9 of 9, plus 4 of 5 more (the fifth
  equivalent); gate green on the tree as of `23367a270`; timed against it, no slowdown; not merged, because PR 466
  removed the page view meanwhile and five files conflicted (B3). Fixed (DEMO-METRICS-FIX-2): the release merged in
  (`2d4aaa492`, `cf3661519`), `metrics()` kept only on `View` → the view worker's `CALLS.metrics` →
  `controller.metrics()`, `fill.sh`'s page arm and `--view` dropped; the mutants again plus two in the browser on that
  path (`check.mjs --metrics`), all killed; the full gate green on `feecb3cd4`, which holds the tip `d5def12b7`;
  timed against it interleaved, 48 rounds each (`rows/fill-fix2-*1202*`): panel off and on, plain and `?window=v0`,
  every fill and first picture within the A/A floor, a tie. Same fixture and limits as above.
  Re-reviewed (DEMO-METRICS-FIX-2-REVIEW): B3 closed, the diff otherwise the one re-reviewed before; mutants 9 of 9
  and 4 of 5 (the fifth equivalent); a browser mutant leaving the panel hidden survives (m1: the check reads its text
  shown or not; a later hardening); the full gate green on the merged tree (the decoders' base from `mirror.gcr.io`,
  Docker Hub 429); **merged** `--no-ff` into `claude/eval-release`, off by default.
* **One clock helper** (SIMPLIFY-BUILD-ONE, 2026-12-02, `claude/simplify-build-one`, PR 462, merged into
  `claude/eval-release`; `simplify-fable.md` §6.2 C8, the owner's yes): the consumer, the paint worker and the rig's
  stand-in take `clock.js`'s `now`; the downloader and the decoder keep their own copy under the same name, since an
  import is one more module fetched before the worker starts (*derived*, not measured on a link). Reviewed (PR 462's
  §Review): two blockers, the branch predating the cache (two `abs()` left in its read) and a 2 % lean on fill.
  Fixed (SIMPLIFY-BUILD-ONE-FIX, PR 462's §Fix): `claude/eval-release` `86f19817d` merged in, `abs` gone from `client/`,
  the full gate green to the decoders' docker rebuild (the registry refused, 429). Timed against that tip, 120 ABBA
  rounds a cell, an A/A beside (*measured*): with `clock.js` imported in the decoder, fill pooled 1.010 [0.993, 1.028]
  but first picture pooled 1.026 [1.003, 1.049]; with the decoder's own copy, fill 1.013 [0.996, 1.031], first picture
  1.017 [0.994, 1.042]: no slowdown shown. The page view's fill reads 1.017 [0.991, 1.043], about 2 %, this rig's floor;
  its code at run time is the tip's but for the page painter's one more module (`paint-worker.js` imports `clock.js`,
  *derived*), which PR 466's removal of the page's `Painter` makes moot. A/A page fill 0.998 [0.972, 1.024]. One 200-frame 160 × 160
  HTJ2K series, loopback, headless Chromium on SwiftShader, one 4-vCPU container: no link, phone or AV1 timed.
  Re-reviewed (SIMPLIFY-BUILD-ONE-FIX-REVIEW, `claude/work-ledger:docs/queue/SIMPLIFY-BUILD-ONE-FIX-REVIEW/pr-body.md`):
  both blockers closed, the rows read again, the full gate green on the merged tree; merged.
* **Window v0, not swapped in** (WINDOW-V0-SWAP, 2026-12-02): §12.6's rule read on §12.14's rows, refused; PR 468
  stays merged behind `?window=v0`, off; nothing removed; RELEASE-ASKS-FIRST due
  ([`../client/evidence/ask-model.md`](../client/evidence/ask-model.md) §12.15). Reviewed (PR 472's §Review): the
  rule read as written, the summary re-made from the rows byte for byte, PR 468's later fix inert where the store keeps
  the frame; the full gate green on the PR merged with the release; no blocker: merged.
* **Window v0, timed** (WINDOW-V0-TIMED, 2026-12-02, `claude/window-v0-timed`): §12.6's cells through the relay,
  632 visits kept. A jump while the keep part runs is later by ×3.5 (LTE) and ×4.6 (LOSS), as predicted; a jump
  inside it earlier by ×0.73 and ×0.57; a frame read back from the cache no faster than one asked of the link. **Refused
  by the rule**: v0 stays behind `?window=v0`, RELEASE-ASKS-FIRST due
  ([`../client/evidence/ask-model.md`](../client/evidence/ask-model.md) §12.14).
* **Window v0, built behind `?window=v0`** (2026-12-02, `claude/window-v0-build`, a draft into
  `claude/eval-release`; named *keep-ahead*): the whole series ranked around the reader, its decode part held as today,
  the keep part fetched a group a run up to G × 10 s and kept coded in the cache; node tests K1-K6 and the controller's,
  21 mutants killed; the default path timed against its parent, a tie (measured, SwiftShader, 200 small frames).
  Not run in a browser on a series larger than its window: owed to the timed cells
  ([`../client/evidence/ask-model.md`](../client/evidence/ask-model.md) §12.13). PR 468. Reviewed (PR 468's body,
  §Review): the default path unchanged, 21 mutants killed again, the gate green on the PR merged with the tip; **one
  blocker**: where the cache keeps in memory (OPFS refused or full) a frame it did not keep is asked again on every run
  (measured in node); not reached by this release's fixtures. Fixed (PR 468's §Fix): a frame the cache did not keep stops
  the keep part, which asks a frame once; a kept frame past its keyframe whose decode fails fails at once with its
  decode's reason; a drop racing a write in flight wins; tests K7-K9 and the cache's, 27 mutants killed. Re-reviewed (PR 468's §Re-review): B1 closed, the review's
  probe asks frame 21 once in 30 runs (20 times with the fix's two lines removed, measured in node); 27 of 27 mutants
  killed; the gate green on the PR merged with the tip; **no blocker: merged behind the setting**. WINDOW-V0-SWAP next.
* **Window v0, designed** (WINDOW-V0-DESIGN, 2026-12-02, `claude/window-v0`, docs only): one order of the series'
  groups around the reader, direction first when moving; its first W frames decoded (the 256 MiB window), the next
  ones, up to the link's goodput × 10 s, fetched and kept as coded bytes in PR 458's cache; the fill is the case where
  that reaches the series' end. Removes fill mode and `?fill=0`. Predictions and the swap rule written before any run
  ([`../client/evidence/ask-model.md`](../client/evidence/ask-model.md) §12). Reviewed (§12.10): two blockers, the keep
  part's way into PR 458's cache and the jump cell that decides the swap. Fixed (§12.11, WINDOW-V0-DESIGN-FIX): a
  keep-part frame cached on arrival and checked at its first decode (**provisional**, for the owner: a departure from
  answer (a)); jump cells J1 to J3 pre-registered, **predicted verdict a refusal** (a jump while the keep part runs
  waits behind one group), so the build is a setting, for later. Re-reviewed (§12.12,
  WINDOW-V0-DESIGN-FIX-REVIEW): both blockers closed, none new; the build exposes the write queue's peak (it can reach
  the series' coded bytes while decoders stay busy) and stops the keep part when the cache cannot keep. Next: the
  build behind `?window=v0` once PR 458 has merged.
* **The system, one screen per flow** (SYSTEM-FLOW, 2026-12-01, `claude/system-flow`, a draft PR into
  `claude/eval-release`): a component diagram with each part's thread and eight Mermaid flows, drawn from the code at
  `1fdb51eb`, at the top of [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The system, one screen per flow; eight places
  where the docs and the code disagree, listed there for their owners. Docs only.
  2026-12-02, SYSTEM-FLOW-REVIEW (against `014822c5e`, merged in): three blockers (a jump's two paths drawn as one; the
  refused frame stale since PR 452; PR 438 credited with withholding a frame whose check failed), PR 451 §Review;
  SYSTEM-FLOW-FIX next.
  2026-12-02, SYSTEM-FLOW-FIX (against `9be698166`, merged in at `b75adac9f`): the jump drawn as its two paths, the
  group the client's; the refused frame as PR 452 made it (withheld, a lost one asked once more, the canvas cleared,
  the texture refusal); PR 438's credit dropped (a frame checked `false` is still painted); the view worker decided,
  PR 457's labels, PR 463's re-ask; the cache drawn as merged (PR 458) in every flow it touches, row 3 of the
  disagreements closed; n1–n9, `planner.rs`'s WIRE pointer included. 11 of 11 diagrams render; `check_links` clean.
  2026-12-02, SYSTEM-FLOW-FIX-REVIEW (against `13ddf0ffe`): B1-B3 and m1-m3 closed, no blocker; three minors
  (a step in the fill's direction ends no run; the want-again branch is the linked store's, not the worker view's only;
  `?client=ws` not drawn), PR 451 §Re-review. Merged `--no-ff` at `aeca4273f`, gate `--quick` OK.
* **A lost exact ask is asked once more** (RELEASE-PORT-378, 2026-12-02, `claude/release-port-378`, PR 463, merged into
  `claude/eval-release` at `ff9e732dc` by RELEASE-PORT-378-REVIEW, no blocker; `frame-integrity` 7, yes): PR 378's re-ask, once, 1 s later, while the reader stays on the
  frame, in `Controller.showExact`, keyed on the downloader's `lost` mark that PR 452 already carried; a refusal or a
  failed check is not asked again. Five tests (two failed on `014822c5e`), seven mutants caught. Not run in a browser.
* **A group probed once, at its keyframe** (RELEASE-FIX-LAYOUT, 2026-12-01, `claude/release-fix-layout`, a draft into
  `claude/eval-release`): an inter frame takes its keyframe's layouts in `av1.js`, so an 8-bit colour group stays on one
  decoder on Firefox; tested in node with stub decoders, mutated; routing cost a tie, measured
  ([`../av1/payload-format.md`](../av1/payload-format.md) §Decoder choice, per payload). Not run in a browser.
* **A frame over the GPU's largest texture refused by name** (RELEASE-TEXTURE, 2026-12-01, `claude/release-texture`, PR 456,
  a draft into `claude/eval-release`; `non-cine-series` item 4, yes): the painter reads `MAX_TEXTURE_SIZE` and
  `MAX_VIEWPORT_DIMS` at start and rejects a wider or taller frame, the canvas cleared, the reason on the status line.
  Test first (failed on `709c30963`: an 8193 × 1 frame painted black, no error, SwiftShader's limit 8192); four
  mutants caught, the viewport's bound not tellable on SwiftShader. Paint time against the parent a tie (measured,
  32 interleaved rounds, SwiftShader on 4 cores). Not run on a GPU or a phone.
* **The view's label is neutral** (2026-12-01, `claude/release-label`, PR 457, a draft into
  `claude/eval-release`; `visually-lossless` 2 answered by the owner, queue 2026-11-30 Amendment 1): *AV1 view*,
  *AV1 view · fetching lossless…*, *Lossless check failed · AV1 view shown*, and the lossless button's way back
  reads *AV1 view*; *✓ Lossless* stays the one quality claim. Test first (failed on `709c30963`), six mutants caught.
  The ratio item 2 proposed (*about N : 1*) is not shown: the owner's answer named the label only.
* **A refused frame is withheld** (2026-11-23, `claude/failed-frame-withheld`, a draft into `claude/unified`; queue row
  FAILED-FRAME-WITHHELD, from RESULTS-BRIEF §8.1): it stays out of every later want, a step onto it asks nothing, and
  the canvas is cleared in its place, never the previous slice's picture; tests in `view/controller.test.mjs`, seven
  mutants killed. Not changed: an exact-only series' frame that fails its check twice is still painted under
  *NOT EXACT* (the decision of 2026-11-14 to block it is not built), and the words on screen for a withheld frame
  are the `frame-integrity` page's. PR 438; gate green but the decoders' rebuild (Docker Hub 429).
  2026-11-24, FAILED-FRAME-WITHHELD-FIX: a lost ask (re-dials run out, `failed` marked `lost`) is asked once more,
  then withheld (the review's B1; `downloader`, `consumer` and `controller` tests, eight mutants killed); the
  browser side of a withheld frame is still untested (m1). FAILED-FRAME-WITHHELD-FIX-REVIEW next.
  2026-11-24, FAILED-FRAME-WITHHELD-FIX-REVIEW: B1 open in part: a command's own re-dial (`live()`) that fails still
  fails its frames as not lost, so they are withheld at once (PR 438 §Re-review); FAILED-FRAME-WITHHELD-FIX-2 next.
  2026-11-24, FAILED-FRAME-WITHHELD-FIX-2: a command's own failed re-dial (`live()`, for `ask`, `fill`, `want`) now
  fails its frames as lost, so they are asked once more (downloader and controller tests, mutated; R1 and R6 killed);
  `again()`'s failed re-dial after a decoder loss named, not changed. FAILED-FRAME-WITHHELD-FIX-2-REVIEW next.
  2026-11-24, FAILED-FRAME-WITHHELD-FIX-2-REVIEW: no blocker open (PR 438 §Re-review 2); R-B1, m1, m2 closed,
  gate `--quick` green at `eed7ebe0f`. Before a sync row can merge it, the branch conflicts with `claude/unified`
  (`b059388b6`) in `client/view/controller.js`, `client/viewer/viewer.js` and this file.
  2026-12-01, RELEASE-FIX-438: carried into the evaluation release on `claude/failed-frame-withheld-release`
  (`claude/eval-release` merged in, the same three files resolved: the release's side, with PR 438's lost-once set and
  null paint); unit tests pass, five mutants killed on the merged tree; a draft PR into `claude/eval-release`.
* **The in-tab refetches** (WINDOW-REFETCH-DIAGNOSIS, 2026-12-01, `claude/window-refetch-1130`, PR 453, a draft into
  `claude/eval-release`): of the three findings of `claude/reviews-2026-11-28:docs/reviews-2026-11-27.md` §5 item 5, the group in flight that
  restarted at its keyframe is fixed in the downloader ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The downloader, *A
  want*), test first and mutated; the two-frame rock is the memory window's one-frame margin, handed to the cache
  (`cache-plan.md` §11.1 path 1); the four backward waits are the link's, not the client's asking (theory and
  MEASURE-3's rows; `claude/work-ledger:docs/queue/WINDOW-REFETCH-DIAGNOSIS.md`).
  2026-12-02, WINDOW-REFETCH-DIAGNOSIS-REVIEW: merged into `claude/eval-release`, no blocker (PR 453's body). A group
  still decoding when the want moves is still asked from its keyframe (measured on a stand-in, the parent alike):
  row WINDOW-REFETCH-DECODING.
  2026-12-02, a group still decoding (`claude/window-refetch-decoding`, PR 471, a draft into `claude/eval-release`): a wanted
  frame itself in hand counts as taken on, so a group still decoding is no longer asked from its keyframe; test first
  (`window.test.mjs`, fails on `8c72c59d5`: 16, 17 twice), mutated (the predecessor clause still has no observer).
  The 1.5 s unserved want (24..31) was the probe's: its stand-in pauses every fill at 16, and the refetch put one there.
  Timed against `8c72c59d5`: a tie at 60 ms decodes; at 150 ms, 10 frames and 0.28 s less a visit (backward +0.11 s,
  traced to the tip's refetch interrupting a shared overfetch). Gate `--quick` OK.
  Reviewed: no blocker, merged into `claude/eval-release` (`0d50cafd5`), gate `--quick` green on the merged tree; nits
  in `claude/work-ledger:docs/queue/WINDOW-REFETCH-DECODING-REVIEW/findings.md` (`ask()`'s local `held` shadows the
  module's; the predecessor clause unobserved; the timed rows lack the decode time).
* **The next AV1 unit while the last is read back** (DECODE-OVERLAP, 2026-11-24, `claude/decode-overlap`, PR 447, a draft
  into `claude/unified`): the read-back is 39–46 % of a WebCodecs frame on `dbts_b1-q8-g8` in the cloud, measured; the
  overlap built, tests mutated; on the 4-core host the bench's span is +3.5 % at 1× and −21.5 % at a 4× throttle
  that idles the thread, not a result ([`../decode/README.md`](../decode/README.md) §The read-back's share).
  DECODE-OVERLAP-MEASURE owes the view's fill, interleaved against the tip.
* **The exact frame without a request** (EXACT-UNASKED, 2026-11-24, `claude/exact-unasked`, a draft into
  `claude/unified`, docs only): a dwell trigger sized from the delivery run's C1 rows
  ([`../client/evidence/exact-unasked.md`](../client/evidence/exact-unasked.md)): one frame a dwell, 0.2–1.3 s after
  the trigger on short round trips for every phone class, 6.2–7.2 s on a loaded one; recommended yes for the owner
  (it extends the decided "on an explicit Lossless request" by one case). Reviewed 2026-11-24
  (EXACT-UNASKED-REVIEW, PR 440's body): blocker B1, *T*d misreads Beard 1994 (0.2 s is a display time, 0.54 s the
  per-step pace), and m1–m6. Fixed 2026-11-24 (EXACT-UNASKED-FIX): *T*d argued above the step pace (1.0 and 2.0 s
  sized, **theory**, no source), §3.2 recomputed (CR 2.4–3.1× over ACR's 3 s; LOSS at 2.0 s partly over), §3.4's
  shares said to hold only above the step pace, m1–m6 and n1–n2 fixed. Re-reviewed 2026-11-24
  (EXACT-UNASKED-FIX-REVIEW, PR 440's §Re-review): no blocker open, the loop closed; minor r-m1 (the owner's line to
  carry *T*d > 0.54 s) and r-m2 (§6's neighbour decoded at the class's speed: CLEAN up to 0.78 s, not 0.68).
* **Whole groups in the memory window** (WINDOW-WHOLE-GROUPS, 2026-11-24, `claude/window-whole-groups`, a draft into
  `claude/unified`; IMPROVE-1's first candidate): a series in groups is held, wanted and let go a whole group at a time,
  at least two; one pass over 50 frames of G = 8 under W = 15 put 268 frames on the wire forward and 280 back before
  it, 34 and 40 after (`client/view/window.test.mjs`, a stand-in transport; frames, not time)
  ([`../client/evidence/what-a-view-asks-for.md`](../client/evidence/what-a-view-asks-for.md) *M, the budget*). Measured 2026-11-25 (WINDOW-WHOLE-GROUPS-MEASURE): one
  blocker, the want's neighbour group flipped on a one-frame step (rocking 19|20 at W = 15: 48 frames); fixed 2026-11-25
  (WINDOW-WHOLE-GROUPS-FIX): a group the last want named ranks one frame nearer, so no adjacent pair rocked refetches
  (W = 15, 24, 54, G = 8; a stand-in transport). Timed 2026-11-25 (WINDOW-WHOLE-GROUPS-MEASURE-2, `dbts_b1-q8-g8`, a
  relay's CLEAN and LTE forms, 1× and 4×, *measured*): a pass's bytes ÷ 1.3 to ÷ 3.3 against the tip (predicted ÷ 4 to
  ÷ 8, a miss), forward waits gone on CLEAN and LTE 4×; one blocker: a backward step into each group's last frame waits
  for the group, 3 to 7 times the tip's on CLEAN, so not yet a non-regressor. Fixed 2026-11-25
  (WINDOW-WHOLE-GROUPS-FIX-2): once two steps agree, the neighbour the reader moves toward ranks a group nearer, so a
  backward pass wants the group behind 7 steps before its last frame, not 3 (`window.test.mjs`, W = 15, G = 8); a reader
  turning back in a group's first three frames pays for it (*derived*, not timed). Re-reviewed 2026-11-25, no blocker open.
  Timed again 2026-11-25 (WINDOW-WHOLE-GROUPS-MEASURE-3, the same cells against `8459a0a7b`, *measured*): no step waits
  either way on CLEAN at 1× and 4× or on LTE 4×; on LTE 1× the waited sums ÷ 10 forward and ÷ 2.4 backward of the tip's,
  four backward waits left (not diagnosed); bytes ÷ 1.4 to ÷ 3.2: a non-regressor. The record:
  `claude/work-ledger:docs/queue/WINDOW-WHOLE-GROUPS-MEASURE/findings.md` §Timed cells, §FIX-2, §Re-review 2 and §Timed cells again.
* **The view's memory bound** (VIEW-MEMORY-BOUND, 2026-11-23, `claude/view-memory-bound`, a draft into
  `claude/unified`): the view holds 256 MiB of decoded frames a tab by default, in the series' frames, farthest first
  ([`../client/evidence/what-a-view-asks-for.md`](../client/evidence/what-a-view-asks-for.md) *M, the budget*); the
  size per device class is phase 2's; on V8 the bound is on what the store keeps, not on resident memory (not measured).
  Reviewed 2026-11-23 (PR 435 §VIEW-MEMORY-BOUND-REVIEW): one blocker, the want not cut to the window, so a series
  over the budget is fetched whole and, under the worker view, re-asked outside the window on each step. Fixed 2026-11-23 (VIEW-MEMORY-BOUND-FIX): with no cache the want and the
  page view's fill stop at the window, a test per view; `W_min` not built, said; re-reviewed 2026-11-23 (PR 435
  §Re-review): round one closed, one new blocker: the page view's window never follows the reader, so past the first
  window each step waits for its frame (unit probe). Fixed 2026-11-23 (VIEW-MEMORY-BOUND-FIX-2): past the window with
  no cache the page view's store asks each step's misses as the worker view's does, and the fill's progress counts the
  window's frames held; a test each, mutated. Re-reviewed 2026-11-23 (PR 435 §Re-review 2): every
  finding closed or argued, no blocker open; three minors (a progress test with a cache, `viewer.js` untested, a step
  during the page view's fill now ends the fill's run as the worker view's does).
* **The dial before the pair** (DIAL-BEFORE-PAIR, 2026-11-24, `claude/dial-before-pair`, PR 448, a draft into
  `claude/unified`; IMPROVE-1's candidate 3, `claude/work-ledger:docs/queue/IMPROVE-1/candidates.md` §4): the session
  dials while an optimal-quality series' pair is fetched and checked, and the decoder manifest is fetched beside the
  metadata; no frame is painted or labelled before the check passes, in either view, and a refused pair closes the
  session and paints nothing ([`../../client/README.md`](../../client/README.md) §Optimal quality, exact on request).
  Tested by `client/view/controller.test.mjs` and `client/viewer/demo-check.mjs`'s held-pair passes, mutated; its
  effect on the first picture (predicted −1 to −2 round trips, nothing at 10 ms) is DIAL-BEFORE-PAIR-MEASURE's, not
  measured here. *Measured 2026-11-25* (DIAL-BEFORE-PAIR-MEASURE, `dbts_b1-q8-g8` cold through a relay, both views,
  7 interleaved rounds with the A/A pair): −2.0 to −2.3 round trips at 100 and 400 ms, nothing at 10 ms; the manifest
  still precedes the dial, fetched with the pair rather than beside the metadata (PR 448's §DIAL-BEFORE-PAIR-MEASURE m1).
* **The unified branch** `claude/unified-client` (the client, optimal-quality and native lines): the demo tip with the
  cleaning and the renames merged; one `info.path` left in `lab/faultbench/index.html` (now `info.route`), a finding in
  #382. Reaches `main` through #367 then #250, on the owner's word ([`release.md`](release.md)).
* **The documentation round** of 2026-11-14 on `claude/docs-client` (#384, a draft into `claude/unified-client`): one home
  for the client's design, evidence and work state, done for round 1 on 2026-11-15: structure, fold, page
  ([`../client/design.html`](../client/design.html)), review and its fixes (#384 §Review, §Fix). Merging it is the
  owner's word; waiting for the owner, the six contradictions in [`../client/design.md`](../client/design.md) §Open.
  **The next round folds**, in the same structure, one `docs/<subject>/` each: codecs (`docs/av1/`, `docs/lines/codecs.md`
  and its σ, decode-ratio and Q items the fold left), transport (`docs/transport/`, `docs/WIRE.md`, the link-conditions
  line), the server and disk (`docs/adr/disk-access.md`, the read path), metadata; and the other client ADRs
  (`docs/adr/exactness-in-production.md`, `claude/telemetry-client:docs/adr/telemetry-in-production.md`) into
  `docs/client/evidence/`. Also left by this round: `docs/decode/README.md`'s per-engine statements (its lines
  1828–1861, 2016, 2886) found by two writers; the glossary's *display level*, *reconstruction digest*, *transport
  file*; `client/README.md`'s results not yet moved to evidence; the in-file arm labels (M1–M5, S1–S3) kept by the review.
* **The cache survey**, theory only, 2026-11-14
  ([`../client/evidence/cache-options.md`](../client/evidence/cache-options.md)): leaning OPFS as built; owed, a
  phone's cold read and check and sustained write of a 17 MB frame (its §5). The plan to choose the store empirically,
  by the method now in `CLAUDE.md` §Measurement: #385.
* **Hardware decode, re-read from sources** 2026-11-14 (HW-DECODE-DEEP, `claude/hw-decode`, a draft into
  `claude/docs-client`): no browser hardware path serves the optimal-quality view with its checks; the Galaxy S23's
  SoC brief lists no AV1 decoder (a republished Qualcomm release says it has one); a device probe for the next phone
  round ([`../decode/hardware.md`](../decode/hardware.md) §11–§17). Reviewed 2026-11-14 (HW-DECODE-DEEP-REVIEW, §18):
  15 of 15 sampled sources hold; only desktop Chromium's 8-bit GREY420 returns samples for the check; no spec defines
  the YUV-to-RGB conversion a GPU hash would need; `prefer-software` has no recorded reason, a line owed beside it.
* **The cache plan**, 2026-11-14 ([`../client/evidence/cache-plan.md`](../client/evidence/cache-plan.md)): four
  survivors of a sourced screen (OPFS sync, OPFS async, IndexedDB, Cache Storage), each given its best design and an
  advocate before a pre-registered run; the rows in `claude/work-ledger:docs/queue-client-2026-11-14.md`. Its §7, the four designs, written 2026-11-14 before any build: one store worker each, the decoders posting
  slot numbers; OPFS sync writes from the slot with no copy in script; IndexedDB and Cache Storage keep a Firefox private
  window's data where OPFS is off, and cannot say whether a series fits before writing it. Next, an advocate per design. OPFS sync's advocate (2026-11-14): reads before
  write pieces, `truncate` at open, and a second tab that reads, proposed for all four. OPFS async's advocate, 2026-11-14 (§7.2): a file per group of frames up to 8 MiB (a ~17 ms cost a file on Firefox makes a file a frame miss the fill at 512²), a buffer a write in flight, Chromium's quota refusal before close traced; eight disadvantages left, two shared-rule proposals. IndexedDB's advocate (2026-11-14): the value a
  `Blob` (no Snappy pass, no 17 MB SQLite row), one write transaction in flight with reads first, `estimate()` at open.
  Cache Storage's advocate (2026-11-14): a reused or streamed body, `estimate()` at open, Gecko's Snappy and CRC32C and
  WebKit's SHA-1 on every frame both ways; a slot freed once a writer holds its copy, proposed for all four. The protocol, pre-registered 2026-11-15 (§8): the shared proposals that enter (a second tab reads, a slot freed once copied, a miss served from what the writer holds, a bounded wait after eviction), eleven cells with bars and predictions, OPFS-SYNC′ the A/A arm, a floor probe beside every run, six mutants; WebKitGTK installable on the host, not yet run. Next, CACHE-BUILD-HARNESS. The run, 2026-11-18/19 (§9, *measured*, one 4-vCPU container, feeders not decoders): no arm passes on Chromium 153 or Firefox 159, every arm failing L's PSS bar at 512² on both; OPFS-SYNC and OPFS-ASYNC pass R, W and O where IDB and Cache Storage miss R and O on Firefox; Chromium's OPFS-SYNC second tab ended with 3 frames not exact over 4 rounds, unreported by its re-check; WebKitGTK 2.52.6 not run (no `SharedArrayBuffer`, no OPFS). The verdict review, 2026-11-19 (§10): §9 recomputes cell for cell (one correction: Firefox saturated at S2 and S3 4×); no passer on either engine, by rule 3. IDB's and Cache Storage's read losses are their APIs' (the floor at or over the bar); the PSS failures at 512² sit within the A/A pair's own PSS spread; Chromium IDB's ~1.2 GiB is theory, a `Blob` held per frame; T's three are failed re-reads or mismatches, which the rows cannot separate, not shown to be wrong frames painted. Owed: §10.4's run (PSS by process, IDB `value=buffer` on Chromium, T's record, OPFS-ASYNC one handle a group). The cache stays off.
* **Which results hold in which engine** (ENGINE-MATRIX, 2026-11-19, sources only:
  [`../decode/engines.md`](../decode/engines.md)): every row measured or cloud-runnable in Chromium, all but the
  reports in Firefox (its WebCodecs route fails by design, dav1d serves), none measured in Safari, where the view's
  WebCodecs route needs AV1 hardware, WebTransport macOS or iOS 26, and shared memory the embedder's choice.
  ENGINE-SMOKE, 2026-11-20 (§Measured, *measured*, one container, Firefox 160.0.1 and 159.0.1): the demo pair holds in
  Firefox through dav1d, both views; the dispatch rig fails 17 of 781 there, its 8-bit G = 8 groups inexact once
  Firefox's `VideoDecoder` takes them (cause not traced); cell 2's command cannot serve a pair (run instead through
  `demo-pair.sh`); every Chromium offers draft-02 alone; `getStats()` from Chromium 160. ENGINE-REVIEW, 2026-11-21
  (findings in PR 410's body): E1–E26 hold verbatim at their pins; the raw rows carry §Measured; the G = 8 failure is
  the WebCodecs route's alone (the rig's dav1d variant of the same clauses passes on 159 and 160); one blocker, the
  matrix's rows 1, 6, 7, 11 and 12 left uncorrected where §Measured contradicts them. ENGINE-REVIEW-FIX, 2026-11-21:
  those cells and the "So" corrected in place, dated, old text quoted; m1–m4 with them (BCD's Firefox `getStats` note
  quoted and shown stale; 160.0.8173.0 named pre-release; WebKit WebTransport runtime-gated on 26, unconditional
  from 27; `createWritable`'s two settings). ENGINE-REVIEW-FIX-REVIEW, 2026-11-21 (PR 410's body §Re-review): B1 closed, every
  corrected cell matches the raw rows, the four sources re-fetched verbatim, nothing else changed; three nits, one
  outside the fix (Chromium's cell-6 file holds two interleaved D1 runs, two loads of one failing to open). ENGINES-PATH-FIX, 2026-11-23: `engines-smoke/c7-webkitgtk-cache-probe.log` lines 2
  and 3 redacted, a container path made relative to the repository, for `scripts/check_personal_paths.sh`. Next, ENGINES-PAGE.
* **`client/README.md` *Frames*, corrected 2026-11-22** (CLIENT-README-CACHE-FIX): no frame leaves memory, writer
  or not; `FrameStore`'s `budget` is in frames and no caller passes one. The 256 MiB window stays a proposal
  ([`../client/evidence/cache-in-opfs.md`](../client/evidence/cache-in-opfs.md)); the cache stays off.
* **The cache for the evaluation release** (CACHE-DESIGN-1130, 2026-11-30, theory and design only,
  [`../client/evidence/cache-plan.md`](../client/evidence/cache-plan.md) §11): the downloader keeps each frame's coded
  bytes once its decode did not fail (*corrected 2026-12-01, B1: "checks `true`"*), in OPFS by `createWritable` a file a frame, memory where OPFS refuses; a kept
  frame is dispatched from them, never asked of the wire; the decoded window unchanged; the view's decoded cache and
  its three writers removed. Lifting "no re-decoding" and keeping the exact frame: answered yes (Amendment 1).
  Reviewed 2026-12-01 (§11.13): three blockers (the AV1 view has no frame digests, so it is never kept; `ask` and
  the opening run go to the wire uncovered; Amendment 1's answers and R8 against §9's measured 493 MB/s). Fixed in
  place 2026-12-01 (CACHE-DESIGN-1130-FIX, §11.13 *How each closed*): view frames kept on a decode that did not fail,
  checked by their stored bytes' XXH3; the four ways to the wire and a `reading` record; the opening run after the
  cache's open, by a pre-stated rule; decoded frames an arm for CACHE-WRITE-CELLS; no eviction. Three owner answers
  pending (§11.11 questions 3-5), each place marked provisional. Re-reviewed 2026-12-01 (CACHE-DESIGN-1130-FIX-REVIEW,
  §11.14): no blocker; four corrections the build takes with §11.6 (two tests' mutants, a kept head's priority, one
  PR removing the decoded writers, the provisional marks); M1 open for the coordinator. **Built 2026-12-01**
  (CACHE-BUILD-MINIMAL, §11.15, `claude/cache-design-1130`): `client/transport/cache.js` and the downloader's
  `reading` state, on by default in both views; the view's decoded cache and its three writers removed (C3); 17 node
  tests and the `--tabs` browser check (both views), each mutated; disk writes wait until nothing is owed (the first
  build slowed a first open's fill ×1.46 on the page view, **measured**); as built, no difference from the parent beyond
  an A/A pair on a synthetic 200-frame loopback series. Owed: the cells on the three DBT volumes at CLEAN and LTE, the
  gain cells, Firefox, a phone. Next: its review.
* **Two failures from the phone run**, each owed theory, a simulated reproduction, a failing test and its fix as a
  draft PR, then a review: a failed Lossless not retried after a lossy fill; a hidden page losing its AV1 decoder
  mid-group.
* **The memory a navigation leaves** (MEMORY-LEAK-TRACE, 2026-11-23,
  [`../client/evidence/navigation-memory.md`](../client/evidence/navigation-memory.md); findings, no fix): the page view's
  frames are `SharedArrayBuffer`s held on the page's thread, which V8 does not count toward collection, so after a
  navigation they stay resident: one renderer 1.6 → 4.1 GiB over four `dbts_b1` loads in headless Chromium 153, the
  view worker flat in the cloud; not the back/forward cache. The cause is established for the cloud page view only:
  on the phone the loads after its two worker-view loads grew +1 452 and +1 528 MiB, where the same order in the
  cloud (`dbts_b1-q8-g8`) adds +7 and −43, so the phone's growth there is unexplained (the URL's view not proof of
  what ran, hardware decode; PHONE-READ-CODE-CHECK open). The releases in reach are the view worker (VIEW-PAGE's
  call) or transferred buffers on the page view (a copy each paint, and an unrun experiment's to adopt).
  Reviewed 2026-11-23 (PR 434 §MEMORY-LEAK-TRACE-REVIEW, one blocker); fixed the same day (MEMORY-LEAK-TRACE-FIX); re-reviewed (§Re-review): B1 open only in the
  row's status Result, so round two (MEMORY-LEAK-TRACE-FIX-2): that Result corrected in place, and the cloud rig's URL
  (no `overlay=1`, no `beacon=`) and unrecorded series stated in the evidence. Re-reviewed again the same day (§Re-review 2): no blocker open.
* **D0's hardware-decode probe** on `claude/hw-probe` (`lab/devices/`, row HW-PROBE-PAGE): built, headless test
  green in Chromium 153 on software paths only (2026-11-14); draft PR #393, reviewed 2026-11-15 (its body §Review):
  every RGB copy and WebGL2 read there fits studio-range expansion even where the frame says `fullRange: true`, so
  the probe's RGB and paint "exact" counts measure the range, not precision. The phone run stays with `phone-tests`.
* **The owner's decisions of 2026-11-14 to 16** (amendments 16–23 of the client queue): in
  [`../client/design.md`](../client/design.md) §Decided, one row each, and the HTJ2K-only path with a reduced first
  picture and the 220-level checked hardware view in §Open; the rows that carry them, PRs 378, 389, 392, 394–397, 400.
* **Series that are not stacks**, theory and sources only, 2026-11-22
  ([`../client/evidence/non-cine-series.md`](../client/evidence/non-cine-series.md), row NON-CINE-OPTIONS): large
  single frames (half the pictures of a DBT exam) keep the exact frame alone, with an exact level picture first as
  the one arm worth a cloud run (its §7, predictions written); ultrasound stills are a stack of exact frames, held
  back by three ingest refusals; over 12 bits waits. Read, not run: the painter makes no test against
  `MAX_TEXTURE_SIZE` (*built 2026-12-01*, item 4, RELEASE-TEXTURE: below). The owner's five calls are its §8.
  *Reviewed 2026-11-22 (NON-CINE-REVIEW, PR 431):* arithmetic and repository claims hold; one blocker, the level
  picture of a 70 µm frame put at level 1 with a share measured on other series while `ffdm_d`'s measured level-2
  cells (7.0–7.5 %, decode ×0.08, first picture ×0.09–0.27) went unused; eleven minors. *Fixed 2026-11-22
  (NON-CINE-REVIEW-FIX):* level 1 (a phone's device pixels) labelled carried, level 2 measured beside it, §7 cut to
  level 1 and V; the minors in place. *Re-reviewed 2026-11-22 (NON-CINE-REVIEW-FIX-REVIEW):* B1 and m1–m10
  closed, no blocker open; four new minors (n1–n4 in PR 431's body: level 2 is a phone's left–right hanging, not a
  laptop's; every handheld must decode AV1, in software if not hardware). Next: the `non-cine-series` page.
* **The device model**, theory only, 2026-11-20 ([`../decode/mobile/device-model.md`](../decode/mobile/device-model.md)):
  a phone's decode, cache and decoder floors from its fast cores' speed and count, a range per price band, and the
  prediction for the 2026-11-21 round pre-registered (HTJ2K at 14–22 ms effective a `dbts_b1` frame with three
  decoders, half the protocol's carried ratio; arm B wire-bound). Reviewed 2026-11-20 (PR 414 body): two blockers;
  fixed the same day, before the 11-21 12:00 deadline: cell 2 derived (8–10 of 16 below 1, *no difference shown*
  unless the link gives over ~760 Mbit/s), the premium view band 33–48 ms. Re-reviewed 2026-11-20 (PR 414 body §Re-review): no blocker open. Owed: the round's read.
* **The frame's fault model**, theory only, 2026-11-22
  ([`../client/evidence/integrity-model.md`](../client/evidence/integrity-model.md)): the frame check covers the
  store to the decoder and nothing replaces it; uncovered with a green label are a damaged display parameter in the
  metadata, a held frame damaged after its check, a stale texture and frame *j* painted for *i*; a withheld frame
  leaves the previous frame's picture (read in code); three failures share *Lossless check failed*. Reviewed
  2026-11-22 (PR 429 body): one blocker, eleven minors. Fixed 2026-11-22: a refused frame is asked again by the next
  want after every failure, unbounded, on both refs (read in code; the store's half in a scratch run), a finding
  against amendment 22 (§6, fault-bench cell 12). Re-reviewed 2026-11-22 (PR 429 body §Re-review): every finding closed,
  no blocker, two nits; next the `frame-integrity` decision page; six calls
  for the owner in its §9, twelve fault-bench cells in its §8.
* **What a view asks for, a model**, theory only, 2026-11-22 ([`../client/evidence/ask-model.md`](../client/evidence/ask-model.md),
  `claude/ask-model`): one key, a frame's need time, orders the want, the store's letting go and the transport's
  commitment; with no slice skipped each side is asked nearest-first whatever the reader does; `waitAhead` stays
  off for DBT (k is the frames committed, not 8), `span` and `holdEveryOther` have no state to act on. Reviewed
  2026-11-22 (PR 430 body §ASK-MODEL-REVIEW): two blockers, P1's legs fit the window so its arms cannot differ, and
  the window behind a back-and-forth reader not shown under the file's own model. Fixed 2026-11-22 (ASK-MODEL-FIX):
  §5 redone as a simulation of the model (derived; `claude/work-ledger:docs/queue/ASK-MODEL-FIX/legs.py`): under
  no skip a scroll's window at a turn is the leg just crossed whatever the split, so the behind split is struck;
  the hold lets go behind first while the reader moves and stays centred while the reader dwells; P1 now has legs
  longer than the window, P1b a dwell at each turn. Re-reviewed 2026-11-22 (PR 430 body §Re-review): no blocker
  open; four minors for the page (P2's one-way order is a start-up transient, the cine gate needs μ, the closed
  form's gap, item 3's optimum not simulated). Owed: the `asking` page; a protocol row for its §7 only on the
  owner's yes.
* **The visit report** (VISIT-REPORT, 2026-12-03, `claude/visit-report` from `claude/eval-release`, draft PR 483, not merged): PR 370's load report
  brought to the release as the owner asked on 12-03 (Amendment 12): sent only by the user's choice, kept by nginx under
  `VISIT_REPORTS=1`, a button to download it; what it holds and how it is kept,
  [`../adr/telemetry-in-production.md`](../adr/telemetry-in-production.md) §8; its rows `lab/visit-report/rows/`. Owed: its review
  (VISIT-REPORT-REVIEW), delivery by how a page ends on each engine (§5), a phone. PR 370 itself stays unmerged, superseded.
  The review's B1 (anyone could fill the host's disk) closed by VISIT-REPORT-FIX at the receiver: ADR §4, `deploy/README.md` §Visit
  reports (the worst case a day, about 71 MB derived, and the operator's cron cap); `lab/visit-report/rows/check-1203-fix*.txt`.
  Schema 2 (REPORT-FIRST-PICTURE, 2026-12-04, `claude/report-first-picture` from `claude/release-2026-12-03`, for the next release): `firstPictureMs` is
  the first picture painted, whatever it is, and `firstExactMs` the first exact frame's (on the view's delivery, the first *Lossless* press's); the
  host keeps lines of schema 1 and 2. Reviewed, one blocker: the dev host kept schema 1 alone; fixed, it keeps 1 and 2 as the deploy does, with a
  test, and the ADR's `firstExactMs` row names the exact and level deliveries (REPORT-FIRST-PICTURE-FIX). The fix reviewed, no blocker
  (REPORT-FIRST-PICTURE-FIX-REVIEW, 2026-12-04: the dev host and the deploy's nginx keep the same schemas, probed live); for the next release.
  The safety report for exactness failures (the 2026-11-14 decision) is not built.
* **The reports' options** (2026-11-14, theory and a plan,
  [`../client/evidence/report-plan.md`](../client/evidence/report-plan.md)): carriers BEACON, KEEPALIVE, SESSION and
  receivers NGINX, RECEIVER survive the screen; PR 370's build is one candidate. Chromium has no WebTransport
  `getStats()`, so the phone's link comes from the server's QUIC record. Owed: the REPORT-* rows of
  `claude/work-ledger:docs/queue-client-2026-11-14.md`.
  BEACON's advocate (§3.1, 2026-11-14): the hybrid with a delta per hide as its design, the hide-once build its A arm
  (a departure from the owner's 11-11 brief, the owner's to adopt); `pagehide` beside `visibilitychange`.
  KEEPALIVE's advocate (§3.2, 2026-11-14): Chromium keeps a keepalive past the renderer only from the page ("KeepAlive
  is not yet supported in web workers"), Gecko from both; so the safety report goes from the worker at once and from
  the page at hide until confirmed, deduped by a `reportId`.
  SESSION's advocate (§3.3, 2026-11-14): the downloader worker owns the session and spawns the decoders, so the safety
  report never touches the page; a bidi stream per record, acknowledged after the server's append; records sent at
  once and held until acknowledged. Left: nothing outlives the document on any engine (the session is reset at its
  end), and a load whose session never opens reports nothing.
  RECEIVER's advocate (§3.5, 2026-11-14): its own Rust process from crates already locked, not the OpenTelemetry
  Collector (beta webhook receiver, alpha file exporter, no field check); fields checked against one
  `report-fields.json`, UID-shaped runs scrubbed, `204` after the write; the join and dedup at read, for NGINX alike.
  NGINX's advocate (§3.5, 2026-11-14): the plan's log line was not JSON (checked on nginx 1.24), now the body as a JSON
  string beside `$content_length`; the body read early with no hop on nginx ≥ 1.31.5 (`client_body_early_read`), the
  hop on 1.29; a file per kind; the `204` precedes the line, and the error log names the client.
  The protocol (§7, 2026-11-15, pre-registered, nothing run): nine arms (`off`, `off′`, each carrier × its timings),
  cells D (delivery by nine endings), L, C, Y, R, bars and predictions per arm; SESSION predicted to fail D8 (no
  session) and BEACON/KEEPALIVE-H the visible kill. Levers checked on the host: Chromium only by raw CDP (a Playwright
  page never hides or enters bfcache); Firefox 159 and WebKitGTK 2.52.6 hide and bfcache, their renderer kills not
  yet checked. Phone endings written as asks in the phone protocol.
  The run (REPORT-RUN, 2026-11-16 to 11-18, Chromium 153 only, cell D only, loopback, D6 not run; report-plan.md
  §Results): every HTTP arm passes the safety and load bars in every ending that carries them; SESSION fails D8's safety bar (as
  predicted) and SESSION-H the load bar on navigation; every arm delivered the safety report in D5a. Owed:
  REPORT-VERDICT-REVIEW.
  The verdict review (2026-11-18, report-plan.md §Verdict review): rows recomputed, all agree; BEACON-H/Y and
  KEEPALIVE-H/Y pass cell D (provisional: L, C, Y unbuilt), the Y timing leading by 50 points; BEACON-Y against
  KEEPALIVE-Y, rule 3 and the receivers not decided. D5's kill is timed from the page's send, not the mismatch, so
  D5a never tested its race. Owed: D5 retimed, cells L, C, Y, R, D6, Firefox and WebKitGTK.
* **The demo check's worker-view flake**, 2026-11-20 ([`../reviews/worker-flake.md`](../reviews/worker-flake.md)):
  reproduced 1 in 100 on `dbts_a1-q8-g16-cut`; the check read the on-demand count before the view worker's progress,
  posted at most every 100 ms, had come. The product is right; the check now reads it once it has come (#419, draft).

## PRs

| PR | what | state |
| --- | --- | --- |
| #426 | UNIFIED-SIMPLIFY, 2026-11-22: P9's moves (the depth cut in `decode/`, one clock helper, the store worker as `client/view/store-worker.js` (removed 2026-12-01, last at `709c3096`)); P11, S6 found landed; S7 and P3's residue wait on their pages | draft into `claude/unified`; review owed (UNIFIED-SIMPLIFY-REVIEW) |
| #367, #250 | the demo tip into `claude/core`, then `claude/core` into `main` | open; the owner's word |
| #382 | the unified branch's review record | open |
| #401 | stage A of the merge queue: the client line's 62 branches into `claude/merge-a-client` (2026-11-15), the gate and `demo-check.mjs` green; reviewed 2026-11-15, no blocker (`direction`'s line-doc sections owed to the plan's §6 item 5) | draft |
| #439 | `readMin`'s cut-stream fix `4019518a`, lost at `dd681539` (stage B2), restored with its dispatch clause (2026-11-23); its committed bundle rebuilt to its pin, gate green (2026-11-24) | draft; review owed (READMIN-RESTORE-REVIEW) |
| #370 | the client load report | draft; review owed |
| #368 | the integrity and coding-error check on the label ([`codecs.md`](codecs.md#optimal-quality) §Optimal quality) | draft; the owner's |
| #429 | the frame's fault model, theory ([`../client/evidence/integrity-model.md`](../client/evidence/integrity-model.md)) | draft; reviewed, fixed, re-reviewed: no blocker open |
| #369 | a separate proposal, kept out of the unified branch | draft |
| #298 | the asking patterns ([`../client/evidence/what-a-view-asks-for.md`](../client/evidence/what-a-view-asks-for.md); the ADR is on `claude/core-asking-plan` only) | proposed |
| #285 | the cache's writer arms, run: no arm passes on either engine | open |
| #425 | OpenJPH 0.31.0 → 0.33.0 in the client's decoder (upstream's CVE-2026-111151 fix), rebuilt from its pins, the same samples on 50 codestreams (2026-11-21); the ingest's encoder stays 0.31.0 | draft; the owner's merge |
| #289, #299, #302, #303 | a second fold; a frame decoded twice; a repaint before the frame is held; the one-pass AV1 merge | open, not in `core` |

## Owed runs

* **The next phone round**: its amendment written by a session that will not run it ([`../devices.md`](../devices.md)
  §7), recording the decoder route and per-frame arrivals and varying the decoder count; it decides which view is the
  target and what bounds a fill.
* **The delivery comparison**: recorded in [`../client/design.md`](../client/design.md) §Open with its theory; its
  protocol is not written. The link profiles and each arm's regime, theory only, 2026-11-14:
  [`../transport/link-profiles.md`](../transport/link-profiles.md) — the view decode-bound above ~83 Mbit/s, HTJ2K
  wire-bound below ~470–660 if its unmeasured phone decode keeps the cloud's ratio; that decode is the first phone cell.
* dav1d fetched only where WebCodecs refuses (a protocol with an A/A arm, not started); a wake before `l` asks (its
  phone row); the WebGL painter on a real GPU (the owner's machine); Firefox and WebKit.
* **The two on-demand mutants REVIEW-E2E2 left alive** (DEMO-CHECK-MUTANTS, 2026-11-20, *measured*, `dbts_a1-q8-g8-cut`
  only, one 4-core cloud container, headless Chromium on SwiftShader, loopback, 3 runs a cell): traced and closed.
  `wantFrom` asking `c + 8` on demand is dead code under `--view page` (the page's controller asks only the current
  frame, on a miss): equivalent there, killed under `--view worker` (32 frames, not 24). `show()` asking `want + 8` on
  a miss lands in group 1 at the open and in group 0 at the jump, so the final count stays 24 and the old check
  passes it; the new check (#418) fails it 3 of 3: before each on-demand step, the frames received may not
  exceed the groups the steps have reached. The same check also fails the other two mutants wherever the old one did.
  Not run: the other 19 series, `--link`, Firefox, a GPU, a phone.
* **Stale client code** (STALE-CODE, 2026-11-23, `claude/stale-code`): measured in headless Chromium, a page opened
  again runs a module older than the one served; `dev-server.py --revalidate` for the device round; the product's
  two ways out cost round trips or a structural change, so they wait for the owner
  ([`../client/evidence/stale-client-code.md`](../client/evidence/stale-client-code.md)). Reviewed 2026-11-23 (PR 437
  §STALE-CODE-REVIEW): no blocker, both tables reproduced; the flag reaches no round until `claude/phone-run` carries it.
* Each of the view worker's open questions ([`../client/design.md`](../client/design.md) §Open) has its deciding run
  in its evidence file; none is queued.

## Waits for the owner

Whether the product's modules are revalidated on every open (`no-cache`, one line) or served under a build key, now
that a browser can run older client code than the server serves for a tenth of the build's age (2026-11-23,
[`../client/evidence/stale-client-code.md`](../client/evidence/stale-client-code.md)).
Any merge, close or removal (the frame clock's: `git revert 24b80bcd`, [`release.md`](release.md) §Open 7);
which view is the target; the contradictions the fold left open ([`../client/design.md`](../client/design.md) §Open: the
stride ADR against never skipping, the cache file's questions 3 and 4); the coded-bytes digest; turning the cache or telemetry on, and telemetry's rate, sink and retention; a series
without digests; whether one re-ask of a lost ask is enough (#378); cell 3's guard form before the next phone round (#359);
whether an 8-bit view at 1.14–1.86× the bytes is worth a checked hardware path (#389); the settings awaiting a default ([`../client/design.md`](../client/design.md) §Open); anything
structural.

## Pointers

`client/README.md` (§Optimal quality, exact on request; §The viewer), `docs/CLIENTS.md`, `docs/WIRE.md`, `docs/decode/`;
the browser decode reference, [`../decode/browser.md`](../decode/browser.md) and
[`../av1/webcodecs-profiles.md`](../av1/webcodecs-profiles.md) (#339, sources only, checked 2026-11-10);
[`../adr/exactness-in-production.md`](../adr/exactness-in-production.md), `claude/telemetry-client:docs/adr/telemetry-in-production.md`;
`docs/reviews/view-worker-check.md`, `docs/reviews/freeze-e2e.md`, `docs/reviews/experiments-off.md`;
`claude/phone-rows:docs/phone-rows/README.md`, `claude/phone-rows:docs/reviews/phone-blind-read.md`,
`claude/proposals:docs/lines/proposals.md`, `claude/lines-ready:docs/reviews/lines-ready.md`; the work ledger,
`claude/work-ledger:docs/queue/`.

## Devices: runs on real phones and machines

Folded here from `devices.md` on 2026-11-24 (LINES-FOLD); its history is in git.

The device kit (`lab/devices/` and what it runs) is kept and maintained: no cleanup, removal or IMPROVE row touches it but to maintain it.

Last verified 2026-11-15 against `claude/work-ledger` `3db8116a` (the queue files and status files named below),
`claude/phone-protocol` `04797972`, `claude/hw-probe` `af4b6aeb`, `claude/phone-rows` `1354e67f` and
`claude/docs-client`. The product: [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product. The plan and every
reading of a device run: [`../devices.md`](../devices.md). The device kit: `lab/devices/` (its README).

### Devices: goal

Measure on real devices what containers cannot (a phone's decode, its hardware paths, a radio link), with one press
from the owner and no hands after, so every run is comparable and no valid load is lost.

### Devices: who does what

* **Coordination** (what to test, rows commissioned, results read into the subject docs): the device coordination
  session, from this file; any session can take it over from here.
* **Protocols**: written by a cloud session that will not run them, then reviewed by another.
* **Builds** (the runner, the lab levers): cloud rows, tested headless in the container, then reviewed.
* **Runs on the owner's phone and laptop**: a local session, briefed narrowly (PHONE-PROBE-RUN, PHONE-DRY-RUN, the
  round). The probe's local session `phone-tests` has ended: the probe is built and reviewed.

### Devices: in flight

The next round's path, in order:

```text
PHONE-NEXT-PROTOCOL-FIX ─▶ RUNNER-AUTO ─▶ PHONE-LEVERS ─▶ PHONE-DRY-RUN ─▶ the round
  (+ re-review)            (+ review)      (+ review)       (local)          (owner's press)
PHONE-PROBE-RUN (local) and the MOBILE-DECODE rows run beside it; the latter may add cells to the round.
```

| item | where | state |
| --- | --- | --- |
| the protocol's review fixes: nine findings, one blocker (the wake lock is released at each load's navigation; the fix keeps the screen on through Android's stay-on setting, from the laptop) | `claude/phone-protocol:docs/phone-rows/next-round.md` (PR 359), PHONE-NEXT-PROTOCOL-FIX, then its re-review | queued |
| the one-press runner (§10 items 1–5): `GET /next`, failures recorded and passed, the wake lock recorded, the laptop's script, the beacon's new fields, the busy lever; the 11-11 pieces carried by hand | `claude/phone-round` from `claude/hw-probe`, RUNNER-AUTO, then its review | queued, after the fix |
| the levers the client lacks (§10 item 6): arm C2, the decoder count per load, cell 1's in-memory decode bench | `claude/phone-round`, PHONE-LEVERS, then its review | queued, after the runner's review |
| the probe on the phone, the phone's AV1 codec list, whether `logcat` names the component and `adb` reads Chrome's `/proc` | local, PHONE-PROBE-RUN; the probe `claude/hw-probe:lab/devices/` (PR 393) | waits for the phone on the laptop |
| the web's mobile decode options (amendments 19, 20), which may add cells to the round | `claude/mobile-decode`, MOBILE-DECODE-OPTIONS (claimed 2026-11-15), five MOBILE-OPT rows, the comparison and its review | running |

Rows and their briefs: `claude/work-ledger:docs/queue-client-2026-11-14.md` (§The device round's rows; amendments 5,
7, 10, 11, 14–20 bind device work); status files `claude/work-ledger:docs/queue/<ROW>.md`.

**Landed since 2026-11-14**, each read into its subject doc: the hardware decode sources re-checked (PR 387); the
depth cut to 8 bits, theory and measured (`claude/depth8`); the 10-bit hardware routes and their review (PR 392,
[`../decode/hardware-10bit.md`](../decode/hardware-10bit.md)); the probe, built and reviewed headless, software only
(PR 393). The probe review's finding, *measured, cause not traced*: every RGB `copyTo` and WebGL2 read fits
studio-range expansion even where the frame says full range, so the probe's RGB and paint "exact" counts measure
range, not precision.

### Devices: rules for a device run

* One press at the start, nothing after; the screen kept on and the page visible; counted cells only where no hand
  is needed (Wi-Fi with the server wired; the tether only if its switch is scripted).
* Never toggle USB debugging or tethering during a round (the tether comes back on a new address); start the `adb`
  server once per round (each start asks the phone's authorisation again).
* The run's commit is the tip of the branch under review, pinned and checked before the first load.
* A stopping rule counts wall-clock time; no load that ran under the protocol's conditions is excluded.
* Every outcome recorded as it is (an error's name and message, the route taken), never "did not work".

### Devices: open, for the owner

* **Cell 3's guard** (the protocol review's finding 2): whether the worker view is worse only past a stated
  first-picture cost, or whether the first picture alone may reject it. Chosen before the round starts.
* **The run commit's merges**: PRs 376 and 378 (the two 11-11 phone failures) and `claude/phone-round` into the
  unified client. Without 376 and 378 their failure modes are excluded by name (`next-round.md` §1).
* **`lab/phone/`**: merge `claude/phone-rows` into the runner's branch to keep its history, or carry its pieces by
  hand (the default until a word; RUNNER-AUTO does so).
* **A dedicated row for 10-bit hardware routes**, proposed, not queued: every route to a checked 10-bit hardware
  frame, sourced and ranked, each with a probe cell (WebGPU multi-planar import with a GPU-side hash, the `copyTo`
  re-layout, the native client's planes). *Corrected 2026-11-17:* queued by the owner 2026-11-14 (10 bits on hardware
  the goal, 8 bits the fallback), done and reviewed 2026-11-15 (`claude/hw10-routes:docs/decode/hardware-10bit.md`,
  #392): no shipped browser route serves it; its first ask, the phone codec's `P010`, is the probe run's.
* **The one-press runner's third fix round**: the owner's yes, 2026-11-16; its blocker closed 2026-11-17 (#400), so the
  client's levers (PHONE-LEVERS) come next, then the dry run.
* **The 220-level checked hardware view** (studio range, 16 to 235) may be explored further (the owner, 2026-11-16):
  its cells are asks in `claude/phone-protocol:docs/phone-rows/next-round.md`.
* **The 11-11 run's reading**: the six-octet reading is of record (the owner, 2026-11-14). Whether its two failures
  under `bbr` withdraw it, and a cellular arm: [`transport.md`](transport.md) §Waits for the owner (moved 2026-12-06).

Answered 2026-11-15: a native client as the 10-bit hardware route is paused; the web's mobile options come first
(amendments 18, 19).

### Devices: pointers

The last run: `claude/phone-rows:docs/phone-rows/README.md`, `claude/phone-rows:docs/reviews/phone-blind-read.md`;
its state and lessons: `claude/work-ledger:docs/queue/PHONE-RUN.md`. The next round:
`claude/phone-protocol:docs/phone-rows/next-round.md`. The link it measured:
[`../transport/transport-conclusions.md`](../transport/transport-conclusions.md) §1. What bounds a phone's fill:
`claude/fill-split:docs/phone-rows/README.md` *What bounds a fill*. Hardware decode:
[`../decode/hardware.md`](../decode/hardware.md), [`../decode/hardware-10bit.md`](../decode/hardware-10bit.md).
Target links: [`../client/evidence/which-links-a-phone-meets.md`](../client/evidence/which-links-a-phone-meets.md),
[`../transport/link-profiles.md`](../transport/link-profiles.md).
