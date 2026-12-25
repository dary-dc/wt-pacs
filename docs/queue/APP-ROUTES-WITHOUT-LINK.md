state: done
started: 2026-12-25 00:40 UTC
heartbeat: 2026-12-25 00:46 UTC
by: Uh7G5B92
outputs: claude/app-routes-without-link 61f8a94e4, PR 848

## Resume

2026-12-25 00:45 UTC: 2026-12-25 01:35 UTC: page pushed at bbed9485b. Next: scripts/gate.sh --brief, then draft PR into claude/app-options, then done.
2026-12-25 00:43 UTC: 2026-12-25 01:10 UTC: read app README, decision.md, resources-by-route, routes-compared, WA §5/§9.3, local-link-cost §4/§6, features-by-route §4-5, viewer-over-its-own-webtransport results, EMULATOR-SWITCH-ORDER result. Next: write docs/app/evidence/routes-without-a-link.md on claude/app-routes-without-link (ef14f00f3), README Open 5 line, line doc, gate, draft PR into claude/app-options.
2026-12-25 00:41 UTC: 2026-12-25 00:50 UTC: branch claude/app-routes-without-link at ef14f00f3 (app-options + the three merges, line-doc conflicts kept both). Next: read the app docs, write docs/app/evidence/routes-without-a-link.md.
2026-12-25 00:40 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: docs/app/evidence/routes-without-a-link.md on claude/app-routes-without-link (61f8a94e4), draft PR 848 into claude/app-options; theory, nothing built or run.
Found: the link is the small cost (one S23, at most 13.8 ms a paced frame on a 53–65 ms network, no link binds a fill, measured); the web engine is the large one (emulator, unreviewed: >= ~79 MiB at rest, ~238 of the ~323-tick gap). Every page-kept route keeps the engine, link or not.
No-link routes split: the page's own transport (K-f WebTransport, K-e HTTP/3 fetch) saves the link's code and failure cases only; no web view saves the engine too, at every screen again and a second client. Calls between Kotlin/Swift/JS and Rust in one process carry no frame: not a link in that sense; Android's JavaScriptEngine is (another process).
What only a link (or no web view) gives: a connection held ready on mobile, the network's choice, noticing on iOS, a move the app controls. A signal-only link buys iOS's noticing alone.
Order, phones first: Android K-e first (moved 20 of 20 on the emulator, but the emulator is shown not to switch as the phone does), settled by the sitting's planned "HTTP/3 fetch across a switch" cell; then the page kept with its link against Compose on the phone's memory, processor and native decode (no SIMD on Arm). iOS: no web view first, provisional, no iPhone at hand. No row appended: the deciding trial already exists.
Corrected in place: README's K-f row (run on emulator and simulators, not owed).
Fixtures: one S23 (WebView 159, one LTE evening); one Android 16 emulator, WebView 133, software paint, one 56-frame series, unreviewed; trials' behaviour only; no iPhone.
Gate: stops at its prerequisites in this container (no wasm-pack, not installed); repo steps run alone, green but 3 unresolved links in files the branch does not change; CI did not run.
Owner: whether to run the sitting's "HTTP/3 fetch across a switch" cell (it decides Android's first route); whether iOS's order (no web view first) stands until an iPhone is at hand.
