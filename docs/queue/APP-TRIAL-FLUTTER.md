state: done
started: 2026-12-23 08:25 UTC
heartbeat: 2026-12-23 11:28 UTC
by: 6mZyD8Dt
outputs: claude/app-trial-flutter 52a8e62e1, draft PR 738

## Plan

Decided: APP-TRIAL-REACT-NATIVE's protocol (PR 720, `docs/native/evidence/react-native-app.md`) with Flutter in place of React Native: same series, pass conditions (first frame and fill exact by digest, a jump, ten scroll steps painted equal to `client/paint/reference.js`, the screenshot equal to the paint; the session across an emulated Wi-Fi loss on Android), same table of results. No eliminating constraint for Flutter in `docs/queue/APP-OPTIONS-REVIEW/findings.md`: built.
Options, simplest first: (a) the RN trial's Rust core (`client/native`'s view, session, decoders) behind a C ABI, called from Dart by `dart:ffi`; the picture a Flutter `Texture` whose surface the Rust side paints (Android `SurfaceProducer`, iOS `FlutterTexture` with a `CVPixelBuffer`); the planner in Rust as `client/native` has it, Dart's port counted, not written (derived: the JS planner's lines); (b) the planner in Dart, written: only if (a)'s Rust planner cannot run the protocol's jump and scroll.
Rules out: a Flutter build or texture path that cannot be done on the runner is the result, named with its cause.
Checked: the protocol page pushed before the counted run (its commit cited); the CI job (`.github/workflows/flutter-app.yml`, Linux emulator, macOS simulator, contents: read, actions pinned) uploads rows; paints recomputed from `.rgba`; comment budget, links, line-doc size on the branch merged onto `claude/release-v0` in a scratch tree; `scripts/gate.sh --quick` where it runs, skipped steps named.

## Resume

2026-12-23 11:06 UTC: 2026-12-23 11:06 UTC: run 51312781795: iOS 2/2 pass a third time; Android's debuggable release made Flutter build in debug and lose the apk; fixed instead at c7d9e17a8 (files in the app's external dir, read by adb shell); its run in flight; next: read it, artifacts, Results
2026-12-23 10:45 UTC: 2026-12-23 10:45 UTC: run 51295381714: Android painted frame 0 on screen but the runner read no files (run-as refused: release package not debuggable); fixed at 568942bfb (isDebuggable in the kept build.gradle.kts); its run in flight; next: read it, artifacts into docs/native/evidence/flutter-app/, Results
2026-12-23 10:16 UTC: 2026-12-23 10:16 UTC: run 51295381714: Android visits still running past 50 min (visits timing out at 900 s each, cause unread until the job ends); next: its log and artifact flutter-app-android
2026-12-23 09:46 UTC: 2026-12-23 09:46 UTC: run 51295381714 (d59428f29): iOS 2/2 pass again (screen 0 bytes differ); Android built and installed, its visits running long (likely a visit timing out); next: read its log and artifact, fix, rerun
2026-12-23 09:14 UTC: 2026-12-23 09:14 UTC: run 51291852108 (5b842a199): iOS 2/2 plain visits pass 1-4, screen equal (0 bytes); Android's Gradle failed (the Maven mirror init script hid the plugin portal: removed, d59428f29); next run in flight; next: read it, then artifacts into docs/native/evidence/flutter-app/, Results
2026-12-23 08:56 UTC: 2026-12-23 08:56 UTC: run 51288579991 (8ff4dd694): both Rust cross-builds green; flutter create overwrote pubspec.lock (fixed: restored after it, 5b842a199); run 51291852108 in flight; next: read it, fix build errors, then rows into docs/native/evidence/flutter-app/
2026-12-23 08:38 UTC: 2026-12-23 08:38 UTC: branch claude/app-trial-flutter from release-v0 d38be878b; protocol docs/native/evidence/flutter-app.md at 844e3ce8c; app, Rust library, flutter-app.yml at 8ff4dd694 pushed, its first CI run in flight; next: read it (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/app-trial-flutter), fix, rerun, rows into docs/native/evidence/flutter-app/
2026-12-23 08:25 UTC: claimed. Next: the brief.

## Result

claude/app-trial-flutter at 52a8e62e1 (from claude/release-v0 d38be878b), draft PR 738: lab/flutter-app/ (Flutter 3.50.4, template filled by flutter create in CI), lab/flutter-app/core (one Rust library over client/native, six C calls for dart:ffi), .github/workflows/flutter-app.yml, docs/native/evidence/flutter-app.md with rows; native line doc.
Protocol at 844e3ce8c, pushed before any run. Counted run: CI 51316723093 at c7d9e17a8 (Android emulator API 36 x86_64, SwiftShader Vulkan, Impeller GLES; iOS 18.6 simulator, Xcode 16.4, Metal). Measured, behaviour only.
Passes: Android 4 of 4 visits, iOS 2 of 2: 56 of 56 frames exact by digest; first frame, jump and 10 scroll steps painted equal to client/paint/reference.js (max delta 0); the screenshot's view equal to the paint (0 bytes).
Change (Android): Wi-Fi lost and back, one re-dial per change, the asks owed across the first re-dial served by the new session, no frame lost, 2 of 2; the second change after the fill carries no frame. iOS not emulable, as in the React Native trial.
The plan in Rust: client/native's Store unchanged, no planner written; glue 38 lines, controller.js's display rule ported (33). In Dart, not written: of the order of the Store's 44 lines, or 661 for the browser's planner (derived).
Lines written ~1 080: shared 899 (Dart 226, Rust 572, decoders' build 85, pubspec 16), Android only 89, iOS only 91. Copies: ten (Android) and nine (iOS) socket to screen, none of the samples into Dart; three are this trial's (read-back, method channel, bitmap or pixel buffer).
Threads: the paint runs on the main thread (measured, both systems), first paint 1.0-1.6 s there on a runner; tokio net reads and collects, the decoder thread decodes.
No defect of ours found: no fix row. Not run here: scripts/gate.sh (the WASM client's build is missing in the container; log in docs/queue/APP-TRIAL-FLUTTER/gate.log); line-doc size, links, comment budget, lab lock drift checked on the merged tree.
In plain words: a Flutter app with no web page inside showed the demo series exactly right on Android's emulator and iPhone's simulator, our Rust code deciding, fetching, checking and drawing, Flutter only putting the drawing on screen; on Android it reconnected by itself when Wi-Fi went off and on. The drawing runs on the screen's own thread, which would freeze a slow phone's screen while it draws.
Owner: whether a paint off the main thread (or a surface Rust paints in place) is worth a further trial before the comparison of the app trials.
