state: done
started: 2026-12-24 22:47 UTC
heartbeat: 2026-12-24 22:54 UTC
by: 5Pjqqdyd
outputs: claude/app-features-by-route 288fccd5d, PR 838

## Resume

2026-12-24 22:53 UTC: evidence page pushed 43852b4b6; next: README pointer, docs/lines/app.md, size check on app-options, PR, done
2026-12-24 22:50 UTC: needs inventoried from client/ at 2b7610d05; BCD 8.1.14 extracted in scratch; official pages fetched (WebViewAssetLoader, TWA, Capacitor config, Tauri webviews, WKPreferences fullscreen, onRenderProcessGone, WebContent terminate); next: write docs/app/evidence/features-by-route.md + bcd rows, push
2026-12-24 22:47 UTC: branch claude/app-features-by-route at ef69954cb (release-v0 + app-options merged); next: inventory needs from client code, write docs/app/evidence/features-by-route.md
2026-12-24 22:47 UTC: claimed. Next: the brief.

## Result

Done, reading only: `docs/app/evidence/features-by-route.md` on `claude/app-features-by-route` 288fccd5d, draft PR 838 into `claude/app-options`.
33 needs read from `client/` at 2b7610d05 (file, product/lab/next, what the code does without each), crossed with Android WebView and WKWebView by where the page is served (our https; the app's origin or scheme), TWA, Tauri and Capacitor (as those columns), browsers and Electron as controls; native links; each need's native counterpart for the ways without a web view.
Sources: MDN browser-compat-data 8.1.14 (raw rows and script committed), seven platform pages quoted, the earlier simulator and emulator runs by name. Every "no" has a source or a run.
Verdict (derived, scope: reading plus simulator/emulator behaviour): no need of today's product rules out a route that keeps the page; isolation is no longer a product need (ad333f40f).
Losses on iOS: no Fullscreen API in WKWebView (an app is full screen anyway), no navigator.connection, no deviceMemory or page-memory figure in the report; cache across visits only from iOS 26; WebTransport from 26.4 by MDN.
Pairs not had together (measured): on iOS isolation (https page) and a loopback link (refused from https); on Android isolation and a WebView without the allowlist (133).
Not known, the probe's cases: AV1 WebCodecs in each web view, AV1 hardware by chip (device), WebTransport in each web view over a whole series, a page's memory limit (device), app-scheme storage, cookies and beacons, rAF at 120 Hz (device).
No defect or waste found for the reader, server or network; nothing to fix.
For the owner: nothing the page uses is missing from the phone web views in a way that rules a way out; the iPhone lacks a few extras the page already copes without. What could still change the choice is whether the AV1 decoder and WebTransport work inside each web view and how much memory a page gets; the probe can test the first two on emulators, the last needs a phone.
