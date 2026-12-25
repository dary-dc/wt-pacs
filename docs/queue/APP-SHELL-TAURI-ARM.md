state: done
started: 2026-12-24 21:35 UTC
heartbeat: 2026-12-25 01:04 UTC
by: qbALZiSJ
outputs: claude/app-shell-tauri-arm 7132991fe, draft PR 847

## Resume

2026-12-25 00:42 UTC: Android rerun 51691911916 still running (snapshot arm); next: its rows into viewer-in-tauri.md §Rerun, then ledger.py done
2026-12-25 00:22 UTC: draft PR 847 into claude/release-v0; Android rerun 51691911916 at 0eca8986d running; next: its rows into viewer-in-tauri.md §Rerun, then ledger.py done
2026-12-25 00:22 UTC: release-v0 merged in at d884fb3b7 (line doc conflict resolved; its run cancelled, the rerun at 0eca8986d continues); gate steps that can run here pass (comment budget, line docs, links, paths); the gate's prerequisite wasm-pack is not in this container; next: draft PR, rerun rows
2026-12-25 00:11 UTC: counted run 51683813039 reported at 0eca8986d (viewer-in-tauri.md §Results); Android rerun with a trace running at 0eca8986d; next: design.md line, line doc, gate, draft PR, then the rerun's rows
2026-12-24 23:49 UTC: run 51683813039 (237c79112): Android stock arm running past the build; iOS counted job running; next: read both
2026-12-24 23:29 UTC: iOS Tauri = plain shell cell for cell (setup 4); counted iOS run 51683813039 at 237c79112 named at 87c12fb83; next: its Android job (adb reverse retry), then rows and Result
2026-12-24 23:09 UTC: run 51681052805 (790fbd891): Android refused adb reverse (port in use), retried from 237c79112, queued; its iOS job running; next: read iOS rows, then Android of the next run
2026-12-24 22:48 UTC: setup run 2: iOS Tauri app runs every visit (return refused ?fill=0, now ?preset=on-demand); setup run 4 at 790fbd891+; next: read its Android, then name the counted run
2026-12-24 22:37 UTC: run 51674206271's iOS job running its visits (40 min in); run 3 at 60657cbec queued behind it; next: read both
2026-12-24 22:18 UTC: setup run 3 queued at 60657cbec (version 0.1.0 for Android); run 51674206271's iOS job still running; next: read both
2026-12-24 21:58 UTC: setup run 2 at f3e0b3528 (serve.sh's app-session.js, macOS server build fixed); next: read run's ios and android jobs, fix the Tauri build, then the counted run
2026-12-24 21:45 UTC: 2026-12-24 22:20 UTC: app, runs, workflow and protocol at 05f506879 on claude/app-shell-tauri-arm (setup run); next: read the workflow app-shell-tauri-arm's run, fix the build, then the counted run named in viewer-in-tauri.md §Results
2026-12-24 21:37 UTC: 2026-12-24 21:45 UTC: claimed; reading tauri/wry source for the harness (Rust driver over IPC, Kotlin onWebViewCreate for the allowlist); next: lab/viewer-tauri on claude/app-shell-tauri-arm, protocol page, workflow
2026-12-24 21:35 UTC: claimed. Next: the brief.

## Result

Built a Tauri 2 app (lab/viewer-tauri) and ran the viewer-in-app-shell protocol on it unchanged, on the same CI fixtures: the iOS 18.6 and 26.2 simulators, and one x86_64 Android 16 emulator with WebViews 133 and 162. Behaviour only; nothing ran on a phone. The protocol was pushed at 05f506879, before any run; the counted runs were named at 87c12fb83. Counted: run 51683813039. Android rerun with a trace: run 51691911916. Page: docs/native/evidence/viewer-in-tauri.md.
iOS: on Tauri's scheme every cell matches the plain WKWebView shell (all passes 3 of 3; 18.6 keeps no cache, as before).
Android, Tauri's own protocol: "decoder 1 crashed" on every visit, on both WebViews, as predicted.
Android, tauri-plugin-localhost (Document-Isolation-Policy from on_request, the allowlist from MainActivity.onWebViewCreate): the same as the plain shell's loopback server, isolated on 162. The exception: on WebView 133, 2 of 18 visits never loaded. The trace shows the plugin stopped serving after 33 files. The suspected cause is that it writes every response from one thread; this is derived from its source, not shown.
Which leads: iOS level; Android the plain shell, narrowly, until APP-SHELL-TAURI-LOCALHOST-STALL (appended with its review) is run. App code beside the shared page and relay: Tauri about 68 lines (Rust, JSON, Kotlin, plist), the plain shells about 127 (Swift, Kotlin).
Still waits on quic.md §5 item 1, the QUIC part's language: the Rust core on both phones favours Tauri (no binding); each system's own language favours the plain shells.
Also fixed: serve.sh packed an app-session.js that the release never builds; macos_build.py now also patches set_tcp_user_timeout, which is Linux-only and stopped the release's server building on macOS. Not a product fault: the server ships on Linux.
Gate: comment budget, line-doc size, links and personal paths pass with the release merged in. The full gate did not run here: its WASM prerequisite needs wasm-pack, which this container lacks. Draft PR 847 into claude/release-v0.
In plain words: Tauri runs the viewer exactly like the plain iPhone app. On Android it needs its small built-in web server, which stalled twice in 36 loads on the older web view; a follow-up row tests a fix. Tauri needs about half the app code. Your choice of language for the phone's network part decides most of the rest.
Owner's decision: quic.md §5 item 1 (unchanged, now with this evidence).
