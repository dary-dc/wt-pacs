state: done
started: 2026-12-25 23:39 UTC
heartbeat: 2026-12-25 23:46 UTC
by: Pn9Emvef
outputs: claude/page-kept-whole e97022228, PR 933 (draft, updated)

## Resume

2026-12-25 23:45 UTC: Page corrected and pushed at e97022228 on claude/page-kept-whole; next: gate --quick, PR 933 body note, done
2026-12-25 23:43 UTC: Sources read (WHATWG WebSockets/Fetch/HTML workers, CookieManager, socket(7), crate index, GitHub signing doc); MainActivity ranges counted 128/42/62; editing the page on claude/page-kept-whole, not yet pushed
2026-12-25 23:40 UTC: Claimed; reading findings, AssetServer.kt, viewer-in-app-shell.md run 5; nothing pushed on claude/page-kept-whole yet
2026-12-25 23:39 UTC: claimed. Next: the brief.

## Result

Done. `docs/app/evidence/page-kept-whole.md` corrected in place on `claude/page-kept-whole` e97022228 (PR 933 updated); reading and theory, nothing run.
B1: on Android the page server keeps its fixed port 47200 (the app ends with a message if the bind fails: the origin, and with it the cache, IndexedDB and localStorage, stays; SO_REUSEPORT needs the same UID, socket(7), quoted). One token made per launch: in the relay's ws_url query (relay on port 0, same check on both systems) and, on Android, a CookieManager cookie that AssetServer requires. Sourced (read 12-25, quoted): RFC 6265 §8.5 (no port isolation), Fetch (same-origin credentials append Cookie), HTML WorkerOptions (module workers same-origin), CookieManager.setCookie (no Secure on http). Weighed: cookie at the relay too (works by WHATWG WebSockets, but iOS would need its own store), shouldInterceptRequest for the transport file (two serving paths; the fallback), no page server (ruled out by setup run 5). WebView conformance is theory: step 4's check (adb-shell curl refused, a no-cookie run fails) decides it.
M1: first usable version is steps 1–5. m1 row names removed; m2 one Kotlin figure, now about 120 (Rust about 285); m3 path and the relay's accept-before-dial; m4 tokio-tungstenite connect + rustls feature; m5 MainActivity split by named lines (128 lab, 42 port, 62 shell, command quoted); m6 cfg(test) rule; m7 iOS costs named (never isolated; no cache below iOS 26); m8 GitHub's runner-signing doc quoted, certificate without a Mac still unsourced. The verdict holds.
Fixtures: code at b9af2ae54; no phone, emulator or Mac. Gate not run (wasm-pack absent, not installed); line-doc size passes on the merge with claude/app-docs-gather; CI did not run.
In plain words: the Android fix is small: a fresh secret at each start that only the app's own web view holds, checked by both servers inside the phone, and one fixed port so the viewer keeps its cache; the app stops rather than show a page if another app holds that port.
