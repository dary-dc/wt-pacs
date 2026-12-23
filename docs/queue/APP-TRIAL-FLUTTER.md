state: started
started: 2026-12-23 08:25 UTC
heartbeat: 2026-12-23 11:06 UTC
by: 6mZyD8Dt
outputs: claude/app-trial-flutter c7d9e17a8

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
