state: done
started: 2026-12-26 17:13 UTC
heartbeat: 2026-12-26 19:37 UTC
by: HDB4Agsp
outputs: claude/iphone-paint-corrected 49077f100, PR 1024

## Resume

2026-12-26 19:34 UTC: 3351618a1, PR 1024; run 51992983584 still in visits; waiting
2026-12-26 19:14 UTC: 3351618a1, PR 1024; run 51992983584 in progress; waiting
2026-12-26 18:54 UTC: 3351618a1, draft PR 1024 into claude/app-docs-gather; run 51992983584 in progress. Next: its rows into §3, verdict, ledger done
2026-12-26 18:54 UTC: 3351618a1: run 51984312184 recorded (checks 18/18 exact, return refused ?fill=0); run 51992983584 with ?preset=on-demand in progress. Next: its rows into §3, the verdict and plain words, draft PR into claude/app-docs-gather, ledger done
2026-12-26 18:51 UTC: 583a5a434: counted run 51984312184 still in visits (~80 min; likely check timeouts); waiting to the job's 150 min limit
2026-12-26 18:41 UTC: 583a5a434: counted run 51984312184 still in visits (~65 min); waiting
2026-12-26 18:21 UTC: 583a5a434: counted run 51984312184 still in visits (~45 min); waiting up to the job's 150 min
2026-12-26 18:11 UTC: 583a5a434: counted run 51984312184 still in visits (~30 min in); waiting
2026-12-26 17:52 UTC: 583a5a434: counted run 51984312184 in its visits step; waiting. Next: §3 results from artifact iphone-paint-ios, rows committed under docs/app/evidence/page-paint-on-iphone/, PR, done
2026-12-26 17:42 UTC: 583a5a434: counted run 51984312184 started (51983094253 stopped before any visit: app-session.js not built in 796's tree, patch drops the copy). Gate lab,native green here (product part needs the WASM pkg, not buildable here). Next: §3 results, PR, done
2026-12-26 17:32 UTC: d2dc587e8: counted run 51983094253 started (setup run failed at macOS server build, fixed). Pages corrected, line doc updated. Next: §3 results from the run's artifact, gate (WASM pkg missing in container), draft PR into claude/app-docs-gather, ledger done
2026-12-26 17:21 UTC: 19075615e: pages corrected (README, features-by-route, page-kept-whole, app-on-computers, decision). Setup run 51981166691 still in series job. Next: when it passes, push a header touch to the workflow to start the counted run; fill §3 results; line doc; gate; draft PR into claude/app-docs-gather
2026-12-26 17:20 UTC: cc77029eb: page-paint-on-iphone.md §1,§2,§4 sources, §3 pre-registered; setup run 51981166691 in progress. Next: once setup passes, push a workflow touch to start the counted run; then results in §3, correct README.md :45 :89 :188, features-by-route.md :35 :85 :211, page-kept-whole.md :278, decision.md :274-277, app-on-computers.md :25; line doc docs/lines/app.md; draft PR into claude/app-docs-gather
2026-12-26 17:16 UTC: e704a1bc4: workflow iphone-paint-corrected (run 51981166691) runs PR 796's page (4836f5ec9) in lab/viewer-shell/ios on iOS 18.6 and 26.2 sims; next: sources (WebKit docs/source, App Store 2.5.6, EU/Japan entitlements, Android WebView/GeckoView), then docs/app/evidence/page-paint-on-iphone.md and the pages repeating the condition
2026-12-26 17:13 UTC: claimed. Next: the brief.

## Result

Done. `docs/app/evidence/page-paint-on-iphone.md` on `claude/iphone-paint-corrected` (49077f100), draft PR 1024 into `claude/app-docs-gather`.
Sources: the painter's calls need iOS 17+ (webkit.org/blog/14445, BCD); WKWebView is the same WebKit (2.5.6). WebKit's source (main, read 12-26): the call that held the runners, the transferred WebGL canvas's commit with its synchronous flush and 15 s GPU-process timeout, is taken on Apple's platforms whatever the GPU; PR 796's bitmap hand-off does not take it (transferToImageBuffer, bitmaprenderer's own buffer: no flush). Read, theory.
Check (measured, behaviour only): PR 796's page in lab/viewer-shell/ios on the iPhone 16 simulator, iOS 18.6 and 26.2, macos-15, dbts_a1 56 frames, two counted runs: 36/36 check visits exact, read-backs |Δ| 0, cine 13–15 frames in 1.5 s, 6/6 returns (jump, steps, back after 15 s away); user agent takes the hand-off; screenshots show the picture. Run 1's return visit refused ?fill=0 (PR 796's old rig copy; the target branch's rig is current).
Engines: iPhone WebKit through WKWebView everywhere; the EU/Japan embedded-engine entitlement excludes "content embedded within or only obtainable via the app"; Android the system WebView or GeckoView.
Pages corrected: app README (paint cell, iPhone line, gap 2, plain words), decision.md, features-by-route.md, page-kept-whole.md, app-on-computers.md; lines/app.md.
Gate: --quick --parts lab,native green here; product part needs the WASM client build, not makeable in the container; CI's gate does not run on a PR into this branch.
For the owner: the iPhone's condition is now "PR 796 (or its idea) merged, iOS 17+, not Lockdown Mode"; the freeze's call is made on every Apple device, so a real GPU would not have spared today's paint. Real-phone speed still owed. Whether PR 796 merges, and in which form, is yours.
