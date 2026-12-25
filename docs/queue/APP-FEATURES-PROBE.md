state: done
started: 2026-12-24 23:06 UTC
heartbeat: 2026-12-25 00:53 UTC
by: PQaZvXFY
outputs: claude/app-features-by-route 8886a7380; PR 838 (draft, not merged); docs/app/evidence/features-by-route/probe.md

## Resume

2026-12-25 00:31 UTC: 01:07 still waiting on iOS of run 51690580765; next as before
2026-12-25 00:21 UTC: 00:55 Android results written (probe.md, 94cb5a495); waiting on iOS of 51690580765. Next: probe/51690580765/ios/, iOS results, §7 in features-by-route.md, line doc, row for §6 items 11-13, draft PR
2026-12-25 00:07 UTC: 00:33 waiting on run 51690580765 (5b981bd10) for the iOS rows; Android counted already. Next: probe/51690580765/ios/, results in probe.md, §7 in features-by-route.md, line doc, a row for §6 items 11-13 (added after the protocol), draft PR
2026-12-25 00:01 UTC: 00:20 Android counted (51687240464, probe/51687240464/android/). iOS of that run stopped in round 1 on a simctl timeout (kept as setup, probe/setup-51687240464-ios/); Safari 26.5's WebTransport refused against aioquic: diagnostics added 5b981bd10. iOS counted run = the run at 5b981bd10. Next: wait, copy features-ios to probe/<run>/ios/, results
2026-12-24 23:55 UTC: 00:08 Android rows of 51687240464 pushed (e4267e7fa, probe/51687240464/android/); iOS job still running. Next: its artifact features-ios to probe/51687240464/ios/, then results
2026-12-24 23:50 UTC: 23:58 run 51687240464 at 4e80c0aac still running (Android on the snapshot, iOS rounds); next as before
2026-12-24 23:35 UTC: 23:40 counted run is 51687240464 at 4e80c0aac (ios.sh executable, OpenSSL 3 on the Mac); earlier runs setup only. Next: wait for it, copy artifacts features-android/features-ios to docs/app/evidence/features-by-route/probe/51687240464/, results + verdict in probe.md, §7 pointer in features-by-route.md, line doc, draft PR into claude/app-options
2026-12-24 23:32 UTC: 23:33 setup run 51685145620 kept raw (docs/app/evidence/features-by-route/probe/setup-51685145620/), tools fixed and protocol amended at 25005fcd2; counted run is 51686796690 (or the newest app-features-probe run on the branch at or after 25005fcd2; 51686089067 at 18b23ba21 is pre-fix, its iOS rows a second setup). Next: wait for it, copy artifacts to probe/<run id>/, write results + verdict in probe.md, a §7 pointer in features-by-route.md, line doc, PR into claude/app-options
2026-12-24 23:26 UTC: 00:20 run 51685145620: iOS job failed (macos-26 has Xcode 26.6 only, no iOS 27 runtime); fixed 18b23ba21 to run iOS-26-2 and iOS-26-5; Android running. Next: read both runs' artifacts (gh api actions/runs/<id>/artifacts), fix, then results. Gate not runnable here (client/transport/wasm/pkg missing): CI's gate read instead
2026-12-24 23:18 UTC: 23:58 pushed protocol 2d53004c9 and probe+workflow on claude/app-features-by-route; next: read the app-features-probe workflow run (gh api actions/runs?branch=claude/app-features-by-route), fix harness defects, then results in docs/app/evidence/features-by-route/probe.md
2026-12-24 23:09 UTC: 23:20 claimed; reading done. Next: pre-registration in docs/app/evidence/features-by-route/probe.md on claude/app-features-by-route, then lab/devices/features-probe/ (page, servers, android.sh, ios.sh) and .github/workflows/app-features-probe.yml
2026-12-24 23:06 UTC: claimed. Next: the brief.

## Result

Done: the features probe (`lab/devices/features-probe/`, workflow `app-features-probe`) on `claude/app-features-by-route` 8886a7380, in draft PR 838 (into `claude/app-options`, not merged).
Pre-registered at ef73e4623 before any run; setup runs 51685145620 and 51687240464's iOS job kept raw (three tool faults fixed, protocol amended before counting).
Counted: Android 16 emulator, WebView 133 and 162, Chrome 133 and desktop 158 (run 51687240464, replicated in 51690580765); iOS 26.2 and 26.5 simulators, Safari (run 51690580765); 3 of 3 rounds agree in every cell.
Answered (behaviour only): AV1 exact in WebView, absent on the iOS simulator's chip; WebTransport 32 MiB exact in WebView from the app's https origin; an iOS app scheme has a quota, keeps localStorage, IndexedDB and OPFS across a relaunch, never sets a cookie, reaches our server by sendBeacon, is never isolated (probe://, tauri://, capacitor://); isElementFullscreenEnabled gives WKWebView the element Fullscreen API.
Moved cells: Android's WebView offers Fullscreen only with a WebChromeClient that shows the view; an Android shell must enable DOM storage.
Open: WebTransport in WKWebView on 26.5 refused after the handshake by the aioquic stand-in (18 handshakes, no request), not tried against our server; iOS 27 (no runtime on macos-26); Android loopback origin; §6 items 11-13 added after the protocol. Row APP-FEATURES-PROBE-2 and its review appended for them.
Gate: the full gate stops here at its prerequisites (client/transport/wasm/pkg missing); lab part (quick, no browser) OK; CI runs no gate on this branch.
Evidence: docs/app/evidence/features-by-route/probe.md, §7 of features-by-route.md, the front page's line.
For the owner: inside the apps' web views on Android and iPhone simulators, almost everything the viewer needs works, provided the Android app switches on saved settings and full screen. Whether an iPhone app's web view can use our fast connection is still unknown: it reached our test server and gave up, and the next row tries our real server. Nothing here says how fast a phone is.
