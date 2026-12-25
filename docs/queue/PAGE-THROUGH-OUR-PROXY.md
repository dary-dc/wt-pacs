state: done
started: 2026-12-25 16:43 UTC
heartbeat: 2026-12-25 18:44 UTC
by: Exf5JCED
outputs: claude/page-through-our-proxy, 73e4a6300, PR 909

## Resume

2026-12-25 18:22 UTC: 8282abbf4 [ios] rerun of the amended arm (51826314250 died at set -e before unit 1, no rows); lab gate green, product gate needs the WASM pkg (wasm-pack absent here)
2026-12-25 18:04 UTC: 1b33a95d0 Results (Android P1; iOS first run: WebTransport goes round the proxy) + amendment; 57ba65aa4 [ios] run 51826314250 with proxied-ws arm; next: its rows, verdict, line doc, PR
2026-12-25 17:46 UTC: android rows committed 614a54ecc: P1 on the emulator (proxied wifi: 1 WebSocket, 4 moves, 160/160 exact, 3/3); waiting on ios run 51820499212; next: Results in the evidence page
2026-12-25 17:36 UTC: waiting: android run 51819730736 (visits), then ios run 51820499212 queued behind it
2026-12-25 17:16 UTC: bc1af8d55 [ios] fix (page bound to the Mac's address); android run 51819730736 on ac01d9dc7 in progress; first iOS run showed WKWebView sends its loads to the CONNECT proxy (tunnels opened) but the page server was not up
2026-12-25 17:10 UTC: ac01d9dc7: counts as a script (run 51817904740 failed: dash dropped the exported function); waiting on its [android] run and [ios] run 51818354763
2026-12-25 16:59 UTC: waiting on run 51817904740 (android, dd41e7a42) and the [ios] run on 40331ea8b; relay cross-build green; next: artifacts into lab/page-through-our-proxy/rows/, Results
2026-12-25 16:59 UTC: 40331ea8b pushed: iOS job (ios.sh, ios/ProxiedPage.swift), relay with several origins; Android run 51817904740 on dd41e7a42 in progress; next: read both runs' artifacts, commit rows to lab/page-through-our-proxy/rows/, results into the evidence page
2026-12-25 16:55 UTC: dd41e7a42 pushed: relay lab/page-relay, Android app lab/page-through-our-proxy, workflow page-through-our-proxy.yml; next: read its run (gh api actions/runs?branch=claude/page-through-our-proxy), then iOS job
2026-12-25 16:52 UTC: protocol pushed 950087f4f (docs/app/evidence/page-through-our-proxy.md); relay lab/page-relay built locally, not pushed; next: Android app lab/page-through-our-proxy, workflow page-through-our-proxy.yml
2026-12-25 16:44 UTC: claimed 16:44; branch claude/page-through-our-proxy at aa62b4f8d (from claude/app-docs-gather); next: read Chromium and WebKit source on proxy for WebSocket/fetch/WebTransport
2026-12-25 16:43 UTC: claimed. Next: the brief.

## Result

done: branch claude/page-through-our-proxy 73e4a6300, draft PR 909 into claude/app-docs-gather; page docs/app/evidence/page-through-our-proxy.md, protocol at 950087f4f before every counted run.
Source (Chromium 162.0.8239.1, WebKit d8e21fca): both refuse WebTransport under an HTTP CONNECT proxy and send loads and the WebSocket through it.
Android emulator (WebView 133, run 51819730736), measured: the release's page untouched runs exact through the relay (160/160, 3 of 3); across four Wi-Fi switches it keeps one WebSocket while the relay's QUIC moves 4 times, 3 of 3. P1 there.
iOS 26.5 simulator (WebKit 8624.2.5.10.4, runs 51820499212, 51828565565), measured: WKWebView's WebTransport goes round the proxy (against WebKit main's source); with ?client=ws the page runs exact through the relay, 3 of 3.
Mutants (a flipped byte, the override unset) caught on both systems. Not run: an iPhone network change, the relay inside an app, any phone, any time.
No product defect found: the route is not built; that the page must take its WebSocket on iOS is for PAGE-KEPT-WHOLE to take in.
Gate: lab part green; the product part not run here (no wasm-pack for client/transport/wasm/pkg); CI's gate did not run.
