# Can a Flutter app hold the viewer with no web view and no socket inside the phone?

*Protocol written 2026-12-23 by the session that builds and runs it, before any counted run, and pushed first (its
commit is cited in §Results). Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (behaviour on
an emulator or a simulator only: no time from here is a phone's), **not found**.*

## The decision

[`ways-into-an-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-options/docs/app/evidence/ways-into-an-app.md)
(on `claude/app-options`, PR 707, cited as *WA*) §6 item 4 fixes this trial: "as trial 2's series, pass conditions and
table: the Rust session and decoder by FFI (O36, O37), our painter into a `Texture` (O39), the plan in Rust (`view.rs`)
or in Dart, with what each costs in lines". Trial 2 is the React Native one,
[`react-native-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-react-native/docs/native/evidence/react-native-app.md)
(on `claude/app-trial-react-native`, PR 720, cited as *RN*); its visit, passes and table are taken here unchanged. Its
review (`APP-OPTIONS-REVIEW`'s findings) names no constraint that eliminates Flutter, so it is built.

| outcome, per system | leads to |
| --- | --- |
| every pass holds | the way stands as far as behaviour goes, beside React Native's, for the comparison of the trials |
| a pass fails | that part is what the way costs there: its cause named; a fix row where the cause is ours |
| the app cannot be built or booted | nothing learnt on that system; the other is still delivered |

## The app, as built (`lab/flutter-app/`)

* **Flutter 3.50.4** (stable, 2026-12-21; Dart 3.14.4), its own template, no plugin but `package:ffi`, no store, no
  account. Only the files that differ from the template are kept; the workflow runs `flutter create` at the pinned
  version around them (it keeps files that exist), the SDK's archive checked against the release list's SHA-256.
* **No Dart of ours runs before this**: the browser's planner is JavaScript, so it cannot run here as it is. **The plan
  is in Rust**: `client/native`'s `Store` (`view.rs`), its byte budget and its want around the frame shown, used
  unchanged, with the browser's default budget (256 MiB). The frame's display (its rescale and window, else its decoded
  range) is `client/view/controller.js` `display`'s rule ported to Rust (`core/src/display.rs` `for_frame`), so the
  paint compares with the browser's reference under the same display.
* **The plan in Dart instead** is costed, not written (*derived*, by `wc -l` at `claude/release-v0` `d38be878b`):
  `client/native`'s `Store` is 44 lines of Rust (`view.rs` 240–283); a Dart port of it is of that order (*theory*);
  a port of the browser's planner as React Native ran it, `controller.js` and `store.js`, is 661 lines.
* **Dart, the visit only** (`lib/main.dart`): it asks the Rust for frame *i* (`show`), polls its events, has it paint
  into one RGBA buffer Dart reads without a copy (`lib/core.dart`), and hands that buffer to the native side.
* **Rust, one library** (`core/`): `client/native`'s session (`transport.rs`, `wt-pacs/1` over raw QUIC), decoders
  (`decode.rs` over `ingest/coded-frames/decode.cpp`, OpenJPH and dav1d at `ingest/tools.sh`'s pins, cross-built),
  check (`verify.rs`), store (`view.rs`) and painter (`paint.rs` on wgpu, offscreen, read back) unchanged; the library
  adds the sessions across a change (as *RN*'s), the plan's glue, and C entry points. Built as a `cdylib` for Android
  (`DynamicLibrary.open`) and a `staticlib` linked whole into the iOS app (`DynamicLibrary.process`).
* **The binding: `dart:ffi`, hand-written** (*WA* O36), six C calls, each answering JSON. No call carries a frame's
  samples. flutter_rust_bridge (*WA* O37) generates such a binding; with six calls and no frame crossing, hand-written
  is the smaller thing to keep.
* **The picture: a Flutter `Texture` the native side paints** (*WA* O39). Flutter's fragment shaders take no unsigned
  integer sampler (*WA* O38), so our painter cannot be a Flutter shader; it paints in Rust, and the platform side
  writes its RGBA into the texture: on Android a `SurfaceProducer`'s surface, the RGBA put in a `Bitmap` drawn on
  `lockHardwareCanvas`; on iOS a `FlutterTexture` answering a BGRA `CVPixelBuffer` (the channels swapped by vImage).
  The bytes go Dart → platform over the method channel (a copy, counted below). The view is 960 × 960 device pixels at
  zoom 1, 300 device pixels below the top, `FilterQuality.none`.
* **The network change** (Android): as *RN*: the activity's `ConnectivityManager` default-network callback; here its
  word goes through the method channel to Dart, which calls the Rust; the Rust re-dials make-before-break and asks the
  new session for what the old one still owes. iOS: not emulable, as *RN* found.

## The visit, per system

*RN* §The visit, unchanged: `series-server --raw-quic` on the runner serves `dbts_a1`; the emulator dials `10.0.2.2`,
the simulator `127.0.0.1`. 1 **first frame** (frame 0 painted, its digest and its paint against
`client/paint/reference.js`); 2 **fill** (every frame arrived, each digest matched); 3 **jump** (`⌊n/2⌋`); 4
**scroll** (10 steps, the last compared); 5 **change** (Android: frame 0 alone, then `svc wifi disable`, the rest
asked, `svc wifi enable` 20 s later; passes when the fill completes exact and the jump after it paints exact); 6 **the
screen** (`adb screencap` or `simctl io screenshot` after 4, the view's rectangle, read from Flutter's layout, against
the last painted RGBA). Two rounds of each visit, as *RN*. The iOS app is Flutter's debug build (a simulator runs
Flutter in debug mode only), launched by `simctl`, as the Android one, a release build, by `am start`.

## Predictions (theory, before any run)

| | prediction | refuted by |
| --- | --- | --- |
| F1 | the plan runs in Rust with no line of a planner written: `client/native`'s `Store` as it is | an edit to `view.rs` |
| F2 | the Rust builds for `x86_64-linux-android` and `aarch64-apple-ios-sim` as *RN*'s did, no source change | a change to `client/native` or `decode.cpp` |
| F3 | wgpu finds an adapter: Vulkan or GLES on the emulator, Metal on the simulator, as in *RN* | no adapter |
| F4 | 1–4 pass on both systems | a frame inexact, a paint ≠ reference, a step not painted |
| F5 | 5 passes on Android: one re-dial per change | a stall past 60 s, a frame lost |
| F6 | 6 is equal on both: Flutter composes the texture 1:1 at a whole device-pixel offset with no filtering | any pixel differs (then its cause: scaling, colour space, the texture's format) |
| F7 | the Dart's calls into Rust, the paint among them, run on the platform's main thread: Flutter 3.50's engine runs the Dart UI isolate on it (*source*: `FlutterDartProject.mm` at 3.50.4, "FLTEnableMergedPlatformUIThread=false is no longer allowed.") | a paint whose `main` is false |

**Copies of a frame (derived, counted in the code before the run)**, from the socket to the screen: *RN*'s first six
(the kernel's datagram into quinn's buffer; the envelope's body as `Bytes`, none when one chunk holds it; OpenJPH's
lines into `decode.cpp`'s output; into the `Vec<u8>` of samples; the texture upload; the read-back into the buffer
Dart reads in place), then this app's: the method channel's message (Dart's `Uint8List` into the platform's
`ByteArray` or `NSData`, at least one copy); into the `Bitmap` (Android) or, swizzled, the `CVPixelBuffer` (iOS); on
Android the hardware canvas's upload into the producer's buffer; the engine's sampling of the texture into the
screen. Ten on Android, nine on iOS, against *RN*'s nine; the read-back, the channel and the bitmap are this trial's,
and a surface Rust painted in place (Android's `ANativeWindow`, an `IOSurface`-backed Metal texture) would have none of
them (*theory*).

**Threads (theory)**: Dart's isolate, on the platform's main thread (F7), asks, polls and paints; the platform's code
writes the texture on the same thread; Rust's tokio threads (`net`) dial, read and collect; `client/native`'s decoder
thread decodes; the engine's raster thread composes.

## Fixtures and limits

`dbts_a1` as `scripts/demo-series.sh` makes it; the server as built at the branch's commit, its defaults; Android
emulator `system-images;android-36;google_apis;x86_64` with `-gpu swiftshader_indirect`, NDK 28.2.13676358 (Flutter
3.50.4's own); iOS 18.6 simulator on GitHub's `macos-15`, Xcode 16.4. Flutter's archive and `pubspec.lock` are pinned;
the template's Gradle and Android Gradle Plugin are Flutter 3.50.4's; the `emulator` package is the latest, its
version recorded. Behaviour and order only. The emulator's Wi-Fi and cellular are both its own NAT to the runner, so
the change moves the address and the route, never the path's delay.

## Results

Protocol at `844e3ce8c`, pushed before any run. Counted run: CI run 51316723093 at `c7d9e17a8`, three jobs green, rows
in [`flutter-app/run-51316723093-c7d9e17a8/`](flutter-app/run-51316723093-c7d9e17a8/) (`verdict.jsonl` per system,
each visit's rows, `sums.txt`: the SHA-256 of every kept `.rgba` and `.samples`, which the artifacts
`flutter-app-android` and `flutter-app-ios` hold, kept by GitHub for its retention period, not in the repository).
Emulator 37.3.10.0 (build 16970787), image `BE2A.250530.026.F3`, API 36.

**Before the counted run** (fixes to the build and the harness, none to what is measured): run 51288579991,
`flutter create` writes its own `pubspec.lock` over the app's (restored after it); 51291852108 and 51295381714, iOS
2 of 2 passing as below, Android's Gradle first hidden from the plugin portal by a Maven mirror (removed), then the
first frame painted on screen but no file read back: the runner's `run-as` refuses a release package; 51312781795, a
debuggable release made Flutter build in debug mode and lose its APK. So the Android app writes its rows to its
external files directory (`getExternalFilesDir`), which the shell reads and writes; the iOS app is unchanged.

| | Android (emulator, API 36, x86_64) | iOS (simulator, iOS 18.6 runtime, Xcode 16.4) |
| --- | --- | --- |
| F1 the plan | `client/native`'s `Store` as it is: no planner written, `git diff` empty for `client/` | the same |
| F2 the Rust | built for `x86_64-linux-android` with no source change | built for `aarch64-apple-ios-sim`, no source change |
| F3 the painter | SwiftShader (Vulkan) | the simulator's GPU (Metal) |
| F4 first, fill, jump, scroll | 4 of 4 visits: 56 of 56 frames exact by digest each, each kept paint equal to the reference (max \|Δ\| 0) | 2 of 2, the same |
| F5 the change | 2 of 2 visits: one re-dial per change (Wi-Fi lost, Wi-Fi back), no session ended; after the first, fill and steps exact; after the second, no frame asked | not run |
| F6 the screen | the view's rectangle at (0, 300) equal to the last paint, 0 bytes differ, 4 of 4 | equal, 2 of 2 |
| F7 the paint's thread | on the main thread in every paint (`main` true; the texture written on `main`) | the same |

All *measured*, behaviour only; the fill times in the rows (5.5–10.1 s from the open) are a CI runner's, not a
phone's, and Flutter's engine runs in release (AOT) on Android and debug (JIT) on the simulator. The Impeller
backend on the emulator is OpenGL ES (its log), the texture written by Android's hardware canvas into it.

**The change, per visit** (ms from the open; Dart's steps and Rust's events share the open's instant): **1-change**,
the runner's go at 2 616 (Wi-Fi already off; the 55 asks follow at once, on the old session), the system's word at
2 835, the new session at 3 850, the fill at 5 640: the asks were owed across the re-dial and served by the new
session; **2-change**, go 2 954, word 3 138, session 4 139, fill 6 253. The second change at ~24 s, after the fill:
one re-dial each, no frame asked after it (the jump and scroll paint from the Rust store). As in *RN*, Rust records
nothing per session, so which session carried which frame is not in the rows.

**The plan, by line** (*measured*, `wc -l` at `c7d9e17a8`): in Rust, `client/native`'s `Store` (44 lines) kept, the
app's glue to it (`Plan`, its `ask`, and `show`, 38 lines of `core/src/lib.rs`), and the display's rule ported from
`controller.js` (`for_frame`, 33 lines). In Dart, not written: of the order of the 44-line `Store`, or 661 lines for
the browser's planner (*derived*, §The app, as built).

**Lines written** (*measured*, `wc -l`, the Rust after `cargo fmt`): shared: Dart 226 (`main.dart` 177, `core.dart`
49), the Rust library 572 (`lib.rs` 386, `display.rs` 99 of which `parse`, 51, is copied from *RN*, `ffi.rs` 87), the decoders'
cross-build 85 (copied from *RN*), `pubspec.yaml` 16. Android only: Kotlin 53, its manifest 36 (the template's, with
two permissions). iOS only: Swift 81, the link settings 10 (three `.xcconfig`). The runner's scripts and verdict
(`android/run.sh`, `ios/run.sh`, `serve.sh`, `verdict.mjs`, from *RN*'s): 255; the workflow, `flutter-app.yml`, 222,
not counted. Each job's verdict step ends `|| true`: the verdict is read from `verdict.jsonl`, not the run's colour.

**Copies of a frame**: as derived above, ten on Android and nine on iOS from the socket to the screen; none of the
samples crosses into Dart, which holds an index and receives the painted RGBA in place. Three are this trial's own:
the read-back, the method channel's message, and the bitmap (Android) or pixel buffer (iOS).

**Threads** (*measured* where the rows name them): Dart's isolate and the paint on the platform's main thread
(`main` true; Rust's name for it `unnamed`); the texture written on `main`; the tokio threads (`net`) dial, read and
collect; `client/native`'s decoder thread decodes. The first paint, the painter's start, took 1.0–1.6 s on the main
thread in every visit, later paints up to 0.3 s (a runner's times, *measured*, behaviour only): on a phone a
paint on the main thread holds the interface while it runs (*theory*).

**Verdict, scoped** (one demo series, `dbts_a1`, 56 HTJ2K frames; one emulator image and one simulator runtime on CI
runners; Wi-Fi lost and back on the emulator only, the first change with the asks owed across the re-dial, the second
after the fill): a Flutter app holds the viewer with no web view and no socket inside the phone, with the plan in
Rust as `client/native` has it and no planner written. `client/native`'s session, decoders, check, store and painter
build and run on both systems unchanged; every frame is exact and every compared paint and screen equals the
reference to the code. Not shown: a frame on the wire when Wi-Fi goes, a change on iOS, a paint off the main thread,
a surface painted in place, a phone, time, memory, the screens a reader uses.

## For the owner, in plain words

We built the smallest Flutter app that shows our viewer without a web page inside it. Flutter's own language, Dart,
only says which image to show; our Rust code does everything else: it decides which images to fetch, fetches them,
checks them and draws them, and Flutter puts the drawing on screen. None of our browser code runs here, because it is
JavaScript; the deciding part was already in Rust from the desktop experiment, so nothing had to be rewritten. On
Android's emulator and iPhone's simulator the app opened the demo series, fetched all 56 images, jumped to the middle
and scrolled ten images, and every image was exactly right, checked pixel by pixel against our reference and against
a screenshot. On Android we switched Wi-Fi off and on: each time the app reconnected by itself and the images still
owed all arrived exactly. About 1 100 lines were written, a sixth of them for one platform only. One thing to know:
the drawing runs on the same thread as the app's screen, so on a slow phone it would freeze the screen while it
draws; moving it off is a known next step, not tried here. Not shown: a switch while an image is on its way, a switch
on iPhone, a real phone, or any speed.
