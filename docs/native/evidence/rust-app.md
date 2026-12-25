# Can the viewer be an app in Rust alone, its screens included, on Android and on iOS?

*Protocol written 2026-12-25 by the session that builds and runs it, before any counted run, and pushed first (its
commit is cited in §Results). Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (behaviour on
an emulator or a simulator only: no time from here is a phone's), **not found**.*

## The decision

`ways-into-an-app.md` §5.11 (on `claude/app-docs-gather`, cited as *WA*) has the full-Rust way "not run (not planned)",
and names the cheapest thing that settles it: "`client/native`'s window on the emulator, a series painted exact" and
"the same on the simulator". The core ran on both under Compose ([`compose-app.md`](compose-app.md)); its own window,
with its screens in a Rust toolkit, never did. This decides whether an all-Rust app is a route or a wish.

| outcome | leads to |
| --- | --- |
| our window paints a series exact on both, takes a touch, and hears of a network change, with no more than a few dozen lines outside Rust | the way stands, with that count |
| it needs a screen layer of another language to be usable | screens in Swift, Kotlin or Compose, the reason named |
| it cannot be built or booted on a system | nothing learnt there; the other system is still delivered |

**Predictions** (*theory*, before the run). The session, decoders, check, plan and painter are the Compose trial's and
pass as there. The window opens on both through Slint's own start. Lines outside Rust: one Java class on Android
(`NetworkCallback` is a class an app extends, *WA* §5.15), none on iOS (`nw_path_monitor` is C), plus the manifest and
the property list. *Refuted by:* a check below failing for a cause in the toolkit or the platform's start rather than
in our code; or a Java, Kotlin, Swift or Objective-C file this app must carry beyond the one class.

## The app, as built (`lab/rust-app/`)

* **One toolkit: Slint 1.19.1.** The trial takes the toolkit the survey of Rust's screen toolkits favours if it is done, else
  Slint. The survey was running, not done, when this was built (2026-12-25 14:49 UTC): Slint, by that rule, not by a
  comparison here. Its iOS guide: "This is implemented through the Winit backend and the Skia Renderer" (S1). Its
  Android module: the entry is `android_main`, `slint::android::init(app)`, the feature `backend-android-activity-06`,
  and "The APK's activity must be `android.app.NativeActivity` or a subclass" (S2, paraphrased by the fetch, not
  verbatim). So the start on Android is android-activity's, which winit's Android support is built on too, not winit's
  own: said so, since the brief asked for winit's.
* **The core, unchanged**: `client/native`'s session (`view.rs` `sessions`: one re-dial, make-before-break, on the
  system's word), decoders, check (`verify.rs`), plan (`view.rs` `Store` and `want`, the store holding the whole
  series) and painter (`paint.rs` on wgpu). `src/viewer.rs` holds them as the Compose trial's core does, without its
  bindings (copied from `lab/compose-app/core/src/lib.rs`, so the two trials run the same core).
* **The screen** (`ui/app.slint`): the frame as an `Image`, square, at whole device pixels below the safe area's top
  (`image-rendering: pixelated`); a label; a `Slider` whose value is the slice. Our painter paints offscreen at the
  square's size in device pixels, the frame 1:1 with its samples and centred (as the Compose trial; amended before
  the counted run, see §Results), and the RGBA goes to Slint as an image: **one copy out of the GPU and one back
  in per paint** (*theory*: a cost the Compose trial, painting into the platform's surface, does not pay; Slint's
  `unstable-wgpu-30` feature would share our wgpu device and remove it, not tried here).
* **The network's word.** Android: `android/NetworkWord.java` extends `ConnectivityManager.NetworkCallback`, as the
  Compose trial's Kotlin does (a change is an `onAvailable` for a network other than the last); Rust loads it from the
  APK through the activity's class loader, registers its one native method and calls
  `registerDefaultNetworkCallback` over JNI (`src/android.rs`). iOS: `nw_path_monitor_create` and its update handler as
  a block from Rust (`src/ios.rs`); every update after the first is a change.
* **The builds, with no Gradle and no Xcode project.** Android (`android/build.sh`): `aapt2` links the manifest,
  `javac` and `d8` the one class, the two libraries zipped in, `zipalign`, `apksigner` with a throwaway key. iOS
  (`ios/build.sh`): cargo's binary for `aarch64-apple-ios-sim`, the property list Slint's guide asks for (its scene
  delegate `SlintWindowSceneDelegate`), signed ad hoc.

## The checks

The runner drives the app from outside and keeps, at each step, the app's rows, its last paint (RGBA and the samples it
was painted from) and a screenshot (`android/run.sh`, `ios/run.sh`); `verdict.mjs` judges. Three visits on Android
(the two checks of the checks, then plain), two on iOS. Before each step on Android the system's dialogs are closed
(`CLOSE_SYSTEM_DIALOGS`; added before the counted run, see §Results).

| step | what is done | holds when |
| --- | --- | --- |
| first | the app opened on the series | frame 0 painted; its samples' xxh3 is the series' digest and its RGBA is `client/paint/reference.js`'s on them, byte for byte |
| fill | wait for every frame | every frame decoded and checked exact by the core (`verify.rs`) |
| drag | Android: `input swipe` along the slider, from its left end to its middle; iOS: the simulator takes no touch from the command line, so the app sends Slint pointer events to its own slider 15 s after the first paint (3 s in the try before the counted run) (said so in the verdict as "the app's own events") | a `moved` row, a frame other than 0 painted, exact as above |
| tap (Android, added before the counted run; reported, not a pass condition) | `input tap` at three quarters of the slider | the frame painted, and which |
| return | Android: Home, then the activity started again; iOS: Settings launched, then the app | the same frame shown, its paint exact, the screenshot's square equal to it byte for byte |
| rotate (Android) | `user_rotation 1` | the window wider than tall, the same frame painted at the new side, exact, the screenshot's square equal |
| network (Android; run right after the fill, amended before the counted run) | `svc wifi disable`, 20 s, `svc wifi enable`, 20 s | a word from `NetworkWord` passed to the core, then a session dialled with cause `network` after it |

**Checks of the checks.** *alter*: one sample's byte flipped before the paint; the first check must fail (the samples
no longer match the digest). *deaf*: the network's word kept in the rows but not passed to the core; the network check
must fail with the word present. The run passes when the plain visit holds and both are caught.

**Counted.** Lines by language, from the files (non-empty lines; generated files apart: Slint's Rust from the `.slint`
file, its Java helper); the APK's and the binary's sizes.

**Fixtures and limits.** The demo's first set `dbts_a1` as `scripts/demo-series.sh` makes it; GitHub's `ubuntu-24.04`
runner with an Android 16 (API 36) x86_64 emulator, `swiftshader_indirect`; `macos-15` with Xcode 16.4 and an iOS 18.6
iPhone 16 simulator. Behaviour only. Not run: rotation on the simulator (no command turns it), a touch from the system
on the simulator, a network change on the simulator (its traffic is the Mac's), a screen reader, text entry, a store
build.

## Results

None yet.

## Sources (fetched 2026-12-25 UTC)

* S1: Slint, iOS platform guide, `docs/astro/src/content/docs/guide/platforms/mobile/ios.mdx` at tag `v1.19.1`
  (raw.githubusercontent.com/slint-ui/slint).
* S2: Slint's `slint::android` module, docs.rs/slint/latest/slint/android.
* S3: `i-slint-backend-android-activity` 1.19.1 from crates.io: `build.rs` and `java/SlintAndroidJavaHelper.java`.
