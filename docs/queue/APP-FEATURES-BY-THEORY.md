state: done
started: 2026-12-26 17:10 UTC
heartbeat: 2026-12-26 17:27 UTC
by: gLCgeEbJ
outputs: claude/app-features-by-theory, f3249bc90, PR 1007

## Resume

2026-12-26 17:25 UTC: 6d4511ee7 pushed: features-by-theory.md written; next: correct features-native-routes.md in place (six points, its §Where this page corrects), line doc app.md (at 12251 of 12288 bytes: trim), gate, draft PR into claude/app-docs-gather
2026-12-26 17:22 UTC: All three source sets in (web views and links 21 items, platforms 19, toolkits 14; BCD 8.1.14 spot-checked); writing docs/app/evidence/features-by-theory.md; next: push, correct features-native-routes.md in place, line doc, draft PR into claude/app-docs-gather
2026-12-26 17:18 UTC: Platform sources in (19 items); waiting on web-view and toolkit sources; nothing pushed yet; next: write docs/app/evidence/features-by-theory.md
2026-12-26 17:13 UTC: Sources being gathered by three subagents (web views and links; Android/iOS APIs; toolkits); nothing pushed on claude/app-features-by-theory yet; next: write docs/app/evidence/features-by-theory.md from their quotes, push, draft PR into claude/app-docs-gather
2026-12-26 17:12 UTC: Claimed 17:12; branch claude/app-features-by-theory from claude/app-docs-gather 863b412e6 (local, nothing pushed); next: gather official sources (three subagents: web views and links, Android/iOS APIs, toolkits), then write docs/app/evidence/features-by-theory.md, push, draft PR into claude/app-docs-gather
2026-12-26 17:10 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/features-by-theory.md` on `claude/app-features-by-theory` at `f3249bc90`, draft PR 1007 into `claude/app-docs-gather`. Reading only, nothing run.
Rows: 25 features of the release's viewer (`2c2fc1849`) and 16 wants; columns: the page alone, A (with a table by link), B, Swift and Kotlin, Compose Multiplatform, React Native, Flutter, .NET MAUI, Slint, Valdi, no Rust of ours. About 80 official sources quoted (platform and toolkit documents, MDN's data 8.1.14; engine or toolkit source only where the documents are silent, marked). Our code and trials only as marks beside cells.
No feature is ruled out on any route by the documents. The "no" cells name a price: a page cannot lock orientation, see an iPhone network change, choose or move a connection; WebCodecs AV1 is off in WebKit; the iPhone's script messages carry no binary; Lockdown Mode removes the page's paint and WebTransport; no toolkit shows a 16-bit picture with its own image type (each must host our native surface); a build with none of our Rust needs outside QUIC, WebSocket and HTJ2K libraries on Android.
The "possible if" cells to check first: iPhone full screen for a web page not documented (iPad only per MDN); iOS 17 for the page's paint, 26 for its cache, 26.4 for WebTransport; Slint's surface import is unstable and undocumented on iOS; quinn documents no phone; our Rust's choice of network on iOS not documented for a BSD socket.
`features-native-routes.md`: seven cells corrected in place (iOS full screen, the page's threads, the choice of network, the kept folder, hardware AV1, `.handover`, the iPhone's threaded decoder).
Problems found: none in the product, so no fix row; the corrections are to a page, made in place.
Gate: `scripts/gate.sh --quick` stops at its prerequisite (the WASM client's build needs the wasm32 target and binaryen, not installed here, not installed by this row); the repo steps run by hand: comment budget ok, line docs within 12 288 bytes, links show only the 4 unresolved that predate this branch (none in its files). CI did not run. Logs: `docs/queue/APP-FEATURES-BY-THEORY/`.
Next: APP-FEATURES-BY-THEORY-REVIEW (blind).
