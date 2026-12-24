state: done
started: 2026-12-24 20:43 UTC
heartbeat: 2026-12-24 20:49 UTC
by: ouvgAYTE
outputs: claude/work-ledger 0abbe678b (page), dd1281612 (rows appended); no PR

## Resume

2026-12-24 20:48 UTC: Page pushed at 0abbe678b (docs/queue/APP-SHELL-PHONE-FIRST/page.md). Next: append APP-SHELL-TAURI-ARM and its review to queue-measure-2026-12-22.md, then ledger.py done.
2026-12-24 20:45 UTC: Claimed 20:44. Read AS (release-v0 c5089e005), ios-shell, viewer-in-app-shell, candidate-discovery. Next: fetch Tauri/Capacitor/Android/Apple sources on isolation headers, WebView access, asset serving, QUIC binding; write docs/queue/APP-SHELL-PHONE-FIRST/page.md on the ledger.
2026-12-24 20:43 UTC: claimed. Next: the brief.

## Result

Page: docs/queue/APP-SHELL-PHONE-FIRST/page.md (ledger 0abbe678b). Nothing built or run; no product branch edited, so no line doc changed.
Verdict, provisional, on reading only: with desktop dropped, the system WebViews used directly lead, Tauri 2 second, Capacitor third; none ruled out.
iOS: no item separates the three. Each puts the page on an app scheme in WKWebView (wry 0.58.2 source; Capacitor's iosScheme). That page is not isolated and does reach the relay (ios-shell.md, simulator).
Android: Tauri's header list leaves out Document-Isolation-Policy, which the allowlist needs (Tauri docs, verbatim). Tauri also serves every request through shouldInterceptRequest (wry source). That is the path on which viewer-in-app-shell.md's shell could not start the decoders. So the header and the serving path both become our own code in Tauri as well.
What still carries Tauri: the Rust QUIC part in-process with no binding of its own. That holds only if the QUIC part is the Rust core on iOS too, which is the owner's open decision (quic.md §5 item 1). The OS's network signal still has to cross JNI/FFI in Tauri.
Every run so far used plain WebViews. Appended APP-SHELL-TAURI-ARM and its review so that Tauri does not lose for lack of a build (CI emulator and simulator, behaviour only).
Scope: Tauri docs of 2026-11/12, wry 0.58.2, Capacitor v9 docs; the measured lines cited come from simulators, one emulator and one S23; nothing on a phone.
Owner: no new decision. The QUIC part's language on iPhones now also decides the shell.
