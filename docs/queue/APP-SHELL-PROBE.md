state: done
started: 2026-12-21 14:03 UTC
heartbeat: 2026-12-21 14:26 UTC
by: zvV26uEx
outputs: claude/app-shell-probe 5b1e7a76b, draft PR 584

## Resume

2026-12-21 14:24 UTC: 15:15 0a3c34c9f pushed with README. Running scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/APP-SHELL-PROBE/gate.log; then draft PR into claude/release-v0, docs/lines/native.md, done.
2026-12-21 14:24 UTC: 15:05 36f1f523f pushed: 3 unit tests, 6 mutants caught; smoke in HeadlessChrome 158 passes both pages (isolated, every size exact). Next: README (build commands; no release asset), docs/lines/native.md, draft PR into claude/release-v0.
2026-12-21 14:20 UTC: 14:47 90d3830ea pushed: assembleDebug and 2 unit tests green in the cloud (Gradle 8.14.3 with a Maven Central mirror init script: repo.maven.apache.org answers 429), 4 mutants caught. Next: desktop Chromium smoke via serve.py --echo-port; README; native.md; APK as release asset.
2026-12-21 14:20 UTC: 14:45 2fec42dd5 pushed: assembleDebug and 2 unit tests green in the cloud (Gradle 8.14.3 with a Maven Central mirror init script: repo.maven.apache.org answers 429), 4 mutants caught. Next: desktop Chromium smoke via serve.py --echo-port; README; native.md; APK as release asset.
2026-12-21 14:09 UTC: 14:30 c098d890f pushed (app, page, serve.py, unbuilt). SDK fetched in the cloud (/opt/android-sdk). Next: cd lab/devices/app-shell-probe && ANDROID_HOME=/opt/android-sdk gradle assembleDebug testDebugUnitTest; then smoke in Chromium; README; native.md.
2026-12-21 14:04 UTC: 14:10 branch claude/app-shell-probe from origin/claude/release-v0 made locally, nothing pushed. Next: check SDK fetch, write lab/devices/app-shell-probe/.
2026-12-21 14:03 UTC: claimed. Next: the brief.

## Result

Done: `lab/devices/app-shell-probe/` on `claude/app-shell-probe` (5b1e7a76b), draft PR 584 into `claude/release-v0`, not merged. A Kotlin app with a plain WebView (androidx.webkit 1.18.0) loads a test page from the app at `/coop/` (the client's three headers) and at `/dip/` (plus Document-Isolation-Policy), or from a typed https URL (`serve.py`), with `Profile#setCrossOriginIsolatedAllowlist` called where the WebView offers it. It records isolation and seven capabilities, then times a loopback WebSocket to an echo in the app and a WebMessagePort with ArrayBuffer, from 64 KiB to 4 MiB. Each size gets a byte-exact first echo, a median of 9 round trips and a 32 MiB burst. Rows are saved for `adb pull`.
Built in the cloud (measured): the SDK fetched from dl.google.com; Gradle 8.14.3, AGP 8.13.2, JDK 21; `assembleDebug testDebugUnitTest` green, 3 echo tests, 6 mutants caught. The first test run caught a wrong RFC 6455 constant. Maven Central answered 429, so Google's mirror was used (the README's init script). No APK published: a debug build signed with this machine's key. The README gives the exact commands.
Smoke (measured, function only): `node smoke.mjs` in HeadlessChrome 158 on a 4-core cloud host without a GPU, against serve.py's Python echo. Both pages were isolated and every size came back exact. The rates are the Python echo's, not a measurement. The smoke test found that Chromium splits large WebSocket messages into fragments; the app's echo joins them, and a test now covers it.
Limits: Android only, iOS not probed; it times the last hop only (page to loopback to app), one size at a time, with no decode or paint running. The full gate stops at its wasm-pack prerequisite here; the repo steps that read this change pass (gate.log).
Seen by the way: `ledger.py take APP-SHELL-PROBE` printed APP-SHELL-PROBE-THEORY's line and brief (it matches the row name as a prefix); it claimed the right row.
For the owner: the browser client in an Android app needs two things the study could not settle from documents. Does the page get SharedArrayBuffer, and can it talk fast to a native part of the app? This app checks both on your phone in about a minute per page. Install it, tap the two app-page buttons, optionally load the page from an https URL, then `adb pull` the rows. The checks written apart from the tool judge them.
Owner decision: none now. The phone run waits for this tool's review and the theory row's pre-registered checks.
