state: started
started: 2026-12-25 14:49 UTC
heartbeat: 2026-12-25 15:03 UTC
by: nHgWFTTz
outputs: claude/rust-only-how-far 9e0a7240b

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
