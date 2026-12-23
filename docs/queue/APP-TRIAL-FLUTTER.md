state: started
started: 2026-12-23 08:25 UTC
heartbeat: 2026-12-23 08:25 UTC
by: 6mZyD8Dt
outputs: (none yet)

## Plan

Decided: APP-TRIAL-REACT-NATIVE's protocol (PR 720, `docs/native/evidence/react-native-app.md`) with Flutter in place of React Native: same series, pass conditions (first frame and fill exact by digest, a jump, ten scroll steps painted equal to `client/paint/reference.js`, the screenshot equal to the paint; the session across an emulated Wi-Fi loss on Android), same table of results. No eliminating constraint for Flutter in `docs/queue/APP-OPTIONS-REVIEW/findings.md`: built.
Options, simplest first: (a) the RN trial's Rust core (`client/native`'s view, session, decoders) behind a C ABI, called from Dart by `dart:ffi`; the picture a Flutter `Texture` whose surface the Rust side paints (Android `SurfaceProducer`, iOS `FlutterTexture` with a `CVPixelBuffer`); the planner in Rust as `client/native` has it, Dart's port counted, not written (derived: the JS planner's lines); (b) the planner in Dart, written: only if (a)'s Rust planner cannot run the protocol's jump and scroll.
Rules out: a Flutter build or texture path that cannot be done on the runner is the result, named with its cause.
Checked: the protocol page pushed before the counted run (its commit cited); the CI job (`.github/workflows/flutter-app.yml`, Linux emulator, macOS simulator, contents: read, actions pinned) uploads rows; paints recomputed from `.rgba`; comment budget, links, line-doc size on the branch merged onto `claude/release-v0` in a scratch tree; `scripts/gate.sh --quick` where it runs, skipped steps named.

## Resume

2026-12-23 08:25 UTC: claimed. Next: the brief.

## Result
