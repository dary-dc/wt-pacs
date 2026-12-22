state: done
started: 2026-12-22 22:09 UTC
heartbeat: 2026-12-22 22:16 UTC
by: kNvrKGcg
outputs: claude/app-frameworks, 1cf44dde3, PR 671

## Resume

2026-12-22 22:16 UTC: 23:05: page pushed at 90be345b6 on claude/app-frameworks; next: draft PR into claude/release-v0, then done
2026-12-22 22:12 UTC: 22:45: sources fetched and quotes matched in scratch; writing docs/native/evidence/app-frameworks.md next (not yet pushed)
2026-12-22 22:10 UTC: Started 22:20: branch claude/app-frameworks from claude/release-v0 524e57ed0; reading start docs, then sources, page at docs/native/evidence/app-frameworks.md
2026-12-22 22:09 UTC: claimed. Next: the brief.

## Result

Page: docs/native/evidence/app-frameworks.md on claude/app-frameworks at 1cf44dde3, draft PR 671 into claude/release-v0, not merged. A survey: nothing built or run; 24 official sources quoted verbatim and matched against the fetched text.
As hosts the four are one route: each shows the page in the system web view (WKWebView on iOS, the Android WebView), so the page can do exactly what it does in a thin native app or Tauri; a framework adds screens in its own language plus its runtime and a binding to our Rust QUIC part. React Native's and Flutter's web-view channels carry strings only, so frames go by the loopback WebSocket (source).
As the interface each keeps our Rust (session, decoders, wgpu painter) and none the page's JavaScript: React Native's engine lists no Worker, WebAssembly or WebGL (not found); Flutter's shaders take no unsigned integers or usampler2D (source); Compose's F16 bitmap is exact for 12-bit only up to 2048 (derived). The sure 12-bit paint is our wgpu painter on a native surface, one upload a frame; Flutter's Texture adds a copy on Apple.
In a browser: React Native Web (community) is DOM, our modules run as they are (theory); Flutter web "Supported", our canvas via HtmlElementView; Compose web "Beta".
WKWebView: app-served page reaches the relay but is not isolated (measured, simulator); WebTransport from iOS 26 (source); decode and paint rows on iOS undecided. Nothing eliminated.
Fixtures and limits: read only; simulator and emulator rows are other studies'; no size, start-up or frame time found or measured.
Problems found: none new; the isolation guard in an iOS app is already the owner's decision in ios-shell.md.
Single trial that tells most: the shipped viewer, guard relaxed, in WKWebView on the iOS simulator from the app scheme over the loopback relay, first frame and full fill painted exact.
In plain words: the frameworks do not change what our page can do inside an app; rewriting the interface in one keeps our Rust, not our JavaScript; the iPhone web view is what every route rests on, so test our real viewer there first.
