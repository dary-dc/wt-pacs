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

Not yet run.
