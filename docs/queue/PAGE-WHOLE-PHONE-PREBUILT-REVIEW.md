state: done
started: 2026-12-26 21:47 UTC
heartbeat: 2026-12-26 21:56 UTC
by: tMZW6dZp
outputs: docs/queue/PAGE-WHOLE-PHONE-PREBUILT-REVIEW/findings.md (ledger e96944bf4); ready to merge claude/page-whole-phone-prebuilt f5e9c9d84, PR 1012

## Resume

2026-12-26 21:48 UTC: read run.sh, build.sh, Lab.kt, MainActivity.kt, workflow; building series-server and loopback-relay in /tmp/claude-0/rev for the wrong-hash check. Next: findings.md in docs/queue/PAGE-WHOLE-PHONE-PREBUILT-REVIEW/.
2026-12-26 21:47 UTC: claimed; reading the diff eebbe38fc..f5e9c9d84 (claude/page-whole-phone-prebuilt, PR 1012). Next: run.sh PAGE_APK= path line by line, wrong-hash failure, arms/proof against eebbe38fc.
2026-12-26 21:47 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: claude/page-whole-phone-prebuilt, f5e9c9d84 (PR 1012 into claude/page-whole-phone-kit). It is not merged.
- run.sh with PAGE_APK=, read line by line: nothing calls Gradle, the Android SDK's build tools or the NDK. libs.sh now runs only in build.sh. adb, openssl, python, node and the laptop's own series-server are all it needs. cargo is needed only for the relay-on-host mutant.
- The CI artifact page-whole-phone-apks: SHA256SUMS checks OK. Its APK has no baked transport file, so an app started without wt_url fails and cannot dial an old server. The series-metadata check passed the right file and refused the same file with one byte added.
- An app given another server's hash fails, with no fallback. Arm (a): the hash replaces the web's roots (wtransport's set_certificate_verifier). Measured with the host relay (same code) against series-server: refused over QUIC and over TCP, WebSocket closed 1006; with the right hash it stayed open. Arm (b): measured in desktop Chromium, wrong hash rejected and right hash ready; the page's WebSocket fallback to wss was refused (self-signed). WebView doing the same is theory.
- The arms and the proof against eebbe38fc: visits.py and the proof are unchanged. Arms (a) and (b) only gain the start extras; Chrome and Compose are unchanged. The mutant's ws_url replaces exactly what the old sed edited. The raw rows match the page.
- Minors m1-m4 for the gathering row, in docs/queue/PAGE-WHOLE-PHONE-PREBUILT-REVIEW/findings.md. m2: a phone holding either app from another signing key refuses the install, so uninstall both first.
- Not run: scripts/gate.sh stops at its prerequisites (no wasm pkg) and nothing was installed. CI's gate does not run on a PR into the kit's branch.
- In plain words: the downloaded kit really needs no Android build tools. If the app is pointed at the wrong server it fails instead of quietly using something else. It is ready to merge into the kit's branch.
