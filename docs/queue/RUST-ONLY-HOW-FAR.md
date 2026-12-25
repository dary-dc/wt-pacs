state: done
started: 2026-12-25 14:49 UTC
heartbeat: 2026-12-25 15:04 UTC
by: nHgWFTTz
outputs: claude/rust-only-how-far cb3ade4a2, PR 889

## Plan

Reading only; one evidence page on `claude/rust-only-how-far` (from `claude/channels-joined`), a draft PR into it.
1. Read `ways-into-an-app.md` (§5.11, §5.15) and `client/native` as they stand: what Rust already holds and what the
   trial apps put in Kotlin/Swift, with their line counts (measured with wc, generated apart).
2. For each need in the brief's list (start/lifecycle ... packaging/signing), per platform, sort into: must be
   Java/Kotlin/Swift/ObjC (the platform offers it only as a class to extend or an ObjC/Swift-only API), a tool writes it
   (cargo-apk/xbuild/android-activity, Tauri's generated shell, Xcode templates), Rust reaches it (NDK C, JNI via `jni`,
   `objc2` bindings, `nw_` C). Each from the platform's own docs or the binding's source, quoted.
3. Toolkits (Slint, egui, Dioxus, Makepad, Xilem, others): their own page and source; phones today, coverage of the
   list, licence, size, maintainer, a store app. Tauri 2 mobile: what its plugin interface allows for form B.
4. One table A/B/C x Android/iPhone and a line count by language, estimated ones labelled.
Ruled out: building or running anything (that is RUST-APP-TRIAL). Checked by the blind review opening every "must".

## Resume

2026-12-25 15:03 UTC: 16:05 page complete 9e0a7240b. Next: README's open item 6 line, line doc app.md, gate --quick, draft PR into claude/channels-joined, done
2026-12-25 14:54 UTC: 15:40 draft page pushed 472cc117e on claude/rust-only-how-far (platform tables; toolkits, Tauri, line table, sources, plain words are placeholders). Next: fill them from the toolkit survey, then line doc, README line, PR, gate
2026-12-25 14:53 UTC: 15:30 more sources: jni-min-helper 0.4.7 (prebuilt dex: proxy, broadcast receiver), CONNECTIVITY_ACTION/PendingIntent route; cargo-apk APK only, xbuild unmaintained, Play needs AAB. Toolkit survey still running. Next: write the page
2026-12-25 14:52 UTC: 15:15 platform sources read (NativeActivity, NetworkCallback class, netlink bind barred API30+, InMemoryDexClassLoader, multinetwork NDK, objc2 define_class, wry 0.58.2 source: iOS WKWebView bound in Rust, 1445 lines Kotlin on Android); toolkit survey running. Next: write docs/app/evidence/rust-only-how-far.md
2026-12-25 14:50 UTC: 14:58 plan pushed (ledger 31a559df7); branch claude/rust-only-how-far from claude/channels-joined d7297b7b0, nothing pushed yet. Next: platform sources (NativeActivity, NetworkCallback, netlink, objc2), toolkit survey; page docs/app/evidence/rust-only-how-far.md
2026-12-25 14:49 UTC: claimed. Next: the brief.

## Result

Done 12-25: `docs/app/evidence/rust-only-how-far.md` on `claude/rust-only-how-far` (from `claude/channels-joined`), draft PR 889 into it; read, not run.
iPhone: no line must be Swift or Objective-C on A, B or C; objc2 defines Objective-C classes from Rust, wry binds iOS's WKWebView itself (625 lines of Rust; objc2-web-kit 0.3.2 binds it for macOS only); the rest is files a tool writes (plist, entitlements, project, signing).
Android: every Java callback needs Java bytecode ("It's not possible to subclass an Activity from Rust / JNI code alone"); the NDK gives window, input, configuration, window flags and the socket's network, no network-change callback, and netlink bind is barred from API 30.
Lines (estimates labelled): C 0 to 40 of Kotlin (the network's word: 9 in the trial, or a crate's prebuilt dex, or polling); A and B a web view's client classes, 100 to 300 of ours or 1 445 Tauri's wry writes; Rust kept 3 287 (wc).
Toolkits: none calls itself finished on phones; Slint the furthest (keyboard, safe areas on both), on Android via 1 190 lines of its own Java in a loaded dex; AccessKit on Android only with GameActivity; no store app found for any.
Tauri: form A fits; form B's layer under the page is not in its interface (plugins are Kotlin and Swift; re-parenting by its handles, theory).
Nothing to fix: no defect or waste found (reading only). Gate: --quick stops at prerequisites (WASM client not built here); its docs steps run by hand green; CI did not run.
"Two languages new to us" is a few dozen Android lines on C, a web view's Kotlin on A and B, nothing on the iPhone; the larger cost is the screens.
