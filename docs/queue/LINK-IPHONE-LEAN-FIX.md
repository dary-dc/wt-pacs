state: done
started: 2026-12-26 00:42 UTC
heartbeat: 2026-12-26 00:49 UTC
by: AJVSvie7
outputs: claude/link-iphone-lean, a4e1ae843, PR 923

## Resume

2026-12-26 00:45 UTC: Pushed 94f870759, a4e1ae843; line docs within size merged onto claude/app-docs-gather. Running: client/transport/wasm/build.sh (gate prerequisite), then scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LINK-IPHONE-LEAN-FIX/gate.log; then done.
2026-12-26 00:45 UTC: (1) and (2) pushed: 94f870759, a4e1ae843. Next: gate --brief to /tmp/wt-ledger/docs/queue/LINK-IPHONE-LEAN-FIX/gate.log, line-doc size check merged onto target, PR 923 comment-free update, done.
2026-12-26 00:43 UTC: (2) done at 94f870759 (product_test.sh three bundles, mutants fail). Next: (1) correct §Results 3 of leanest-link-on-the-iphone.md in place, §What it changes, §For the owner, docs/lines/app.md; gate; PR 923.
2026-12-26 00:43 UTC: Claimed; on claude/link-iphone-lean at 32e74ddc6. Next: (2) product_test.sh three bundles (head.js:28 app client), then (1) correct §Results 3 of docs/app/evidence/leanest-link-on-the-iphone.md and the lines resting on it, docs/lines/app.md; gate; push; PR 923.
2026-12-26 00:42 UTC: claimed. Next: the brief.

## Result

Done on `claude/link-iphone-lean` (PR 923, draft, into `claude/app-docs-gather`): 94f870759, a4e1ae843.
(1) `leanest-link-on-the-iphone.md` corrected in place (dated 2026-12-26): §Results 3 says what it claimed (viewer held 0.71–0.99 of a scroll, holds to 476 ms, 13–39 ms a frame) and why that was the probe's `MessageChannel` (`viewer-scroll-hold.md`, run 51860602448: the channel loop waits 0.02–0.67 on an empty page, the window loop sees the viewer free 0.88–0.96 while scrolling); its table relabelled as the loop's waits, no number of it given as the viewer's hold. P8 "not decided by this run" (refuted only by the other page, 0–3 holds over 50 ms, longest 135 ms); the verdict's delay, §What it changes, §For the owner and `docs/lines/app.md` corrected.
§Results 1 and 2b checked: no `MessageChannel` holds or times anything there (a 50 ms busy loop by `setTimeout` holds; arrivals on our worker's clock joined by stream pings; the shared worker's port never started). Unaffected.
(2) `product_test.sh` names three bundles: `head.js` line 28 `app: ["/client/transport/ts/dist/app-session.js"]` makes the app client the product's; claim, check and `build.sh`'s comment changed together. Mutants: the old two-bundle list fails; a build without `app-session.js` fails.
Gate: `--parts lab,native` OK (199 s, five skips named in the log); the product part could not start here (its prerequisite, the WASM client, needs wasm-pack, absent; not installed by rule); `product_test.sh` and the comment budget run alone, both ok. CI did not run on the head. Line docs within size merged onto the target. Log: `docs/queue/LINK-IPHONE-LEAN-FIX/gate.log`.
Fixtures: the cited runs' (three iOS 26 simulators, one shared Mac runner, scripted scroll, `dbts_a1`); nothing new measured.
For the owner: the iPhone page had said our viewer keeps the phone's main thread busy most of a scroll. That was the meter, not the viewer; the page now says so where it said it, and the build test now expects the app's link file the product really ships. The product half of the gate still owes a run where the WASM tool exists (CI or a full container).
