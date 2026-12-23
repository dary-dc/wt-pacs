# Can a Compose Multiplatform app hold the viewer with no web view and no socket inside the phone?

*Protocol written 2026-12-23 by the session that builds and runs it, before any counted run, and pushed first (its
commit is cited in §Results). Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (behaviour on
an emulator or a simulator only: no time from here is a phone's), **not found**.*

## The decision

[`ways-into-an-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-options/docs/app/evidence/ways-into-an-app.md)
(on `claude/app-options`, PR 707, cited as *WA*) §6 item 5 fixes this trial: "**Compose Multiplatform**, the same:
Android first, then the iOS simulator, the Rust bound by UniFFI, the picture by our painter on the platform's surface
(4.2 c)". "The same" is the React Native trial's series, pass conditions and table
([`react-native-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-react-native/docs/native/evidence/react-native-app.md),
PR 720, cited as *RN*). This runs that trial, no more.

| outcome, per system | leads to |
| --- | --- |
| every pass holds | the way stands as far as behaviour goes; what is left is a phone's time, memory and the screens |
| a pass fails | that part is what the way costs there: its cause named; a fix row where the cause is ours |
| the app cannot be built or booted | nothing learnt on that system; the other is still delivered |

## The app, as built (`lab/compose-app/`)

* **Compose Multiplatform 1.9.3, Kotlin 2.2.21**, Android Gradle plugin 8.13.2, Gradle 8.14.3; one Kotlin module with
  an Android target and an `iosSimulatorArm64` framework. Not the newest (Compose Multiplatform 1.13.0 and Kotlin 2.5.0
  were on Maven Central on 2026-12-23): a set known to work together, pinned. No store, no account.
* **No JavaScript, so the plan is Rust's** (*WA* 4.2 c: "The planning logic in Kotlin or Rust"). `client/native`'s own
  plan, as `window.rs` keeps it: `view.rs`'s `Store` (frames by byte budget) and its `want` (the frames nearest the one
  shown, the later first at equal distance, less those held), with `controller.js`'s `display` rule (the metadata's
  window, else the frame's decoded range) ported to Rust in 15 lines. The store's budget holds the whole series, so the
  want is the fill. Kotlin says only which frame is shown (`show(i)`) and asks for its paint once it is held. The plan in
  Kotlin instead is counted, not built (§Results).
* **Rust, one core** (`lab/compose-app/core/`): `client/native`'s session (`transport.rs`, `wt-pacs/1` over raw QUIC),
  decoders (`decode.rs` over `ingest/coded-frames/decode.cpp`, OpenJPH and dav1d at `ingest/tools.sh`'s pins,
  cross-built by *RN*'s `decoders.sh`, copied), check (`verify.rs`), plan (`view.rs`) and painter (`paint.rs` on wgpu)
  unchanged. The core adds the session loop (*RN*'s, copied: one re-dial, make-before-break, on the system's word) and
  the calls below.
* **The binding: UniFFI 0.33.0, its own generators on each side.** UniFFI "comes with full support for Kotlin, Swift and
  Python" (S1). Its Kotlin is JNA, JVM only; Kotlin on iOS is Kotlin/Native, which that generator does not reach (theory,
  from the generated file's `import com.sun.jna`); the third-party "Kotlin Multiplatform support (Gobley) … letting you
  target both JVM and Native" (S2) would, and is not used, to keep to UniFFI's own. So: the Compose UI and the visit in
  common Kotlin call an interface `Core`; on Android UniFFI's Kotlin implements it, on iOS a Swift class over UniFFI's
  Swift (Kotlin/Native exports the interface as a protocol Swift can implement). Calls carry indices and JSON, never a
  frame.
* **The one call UniFFI cannot carry**: a Java `Surface`. `ANativeWindow_fromSurface` "Return[s] the ANativeWindow
  associated with a Java Surface object … This acquires a reference on the ANativeWindow that is returned; be sure to use
  ANativeWindow_release() when done with it" (S3). So one hand-written JNI function (`Surfaces.window`, 4 lines of Rust)
  turns the surface into an address, and UniFFI's `attach_window` takes the address; the core releases it.
* **The picture: our painter drawing into the platform's own view**, no bitmap. Android: a `SurfaceView` in Compose's
  `AndroidView`, its `ANativeWindow` a wgpu surface. iOS: a `UIView` whose layer is a `CAMetalLayer`, in Compose's
  `UIKitView` ("add the UIKit elements that you want to use to a UIKitView", S4), its layer a wgpu surface
  (`SurfaceTargetUnsafe::CoreAnimationLayer`). The surface's format is the first 8-bit unorm it offers, so a code
  reaches the screen unchanged. The view is 960 × 960 device pixels, 300 below the top, zoom 1, no fit: 1:1 with the
  frame's samples, as *RN*.
* **For the rows only**: a kept paint is the presented texture read back when the surface allows `COPY_SRC`, else the
  same paint offscreen in the same format (`kept` in the rows says which); BGRA swapped to RGBA.
* **The network change** (Android): as *RN*: the default-network callback tells the core, `svc wifi disable`, then
  `svc wifi enable` 20 s later. iOS: plain visits only (the simulator's traffic is the Mac's, *RN*).
* **iOS without an Xcode project**: `ios/build.sh` links the Compose framework (static), UniFFI's Swift module, the
  Swift side and the two static libraries with `swiftc` into an `.app`, signed ad hoc.

## The visit, per system

As *RN* §The visit, on `dbts_a1` (`scripts/demo-series.sh demo dbts_a1`), `series-server --raw-quic` on the runner,
`10.0.2.2` from the emulator, `127.0.0.1` from the simulator; `visit.json` (address, certificate hash, metadata) put in
the app's files by the runner. Two rounds; Android a plain and a change visit per round, iOS a plain one.

1. **First frame**: `show(0)`; once held, painted; its samples' XXH3 against the bundle's digest; the kept paint
   against `client/paint/reference.js`'s `paintReference` on those samples (Node, on the runner): equal to the code.
2. **Fill**: every frame held and exact (`exact` = 56, `inexact` = 0).
3. **Jump**: `show(28)`, painted once held, compared as in 1.
4. **Scroll**: 10 steps of `show(i + 1)`, each painted once held; the last compared as in 1.
5. **Change** (Android): frame 0 alone asked first (`show(0, reach 1)`), then the runner takes Wi-Fi away and the rest
   are asked; Wi-Fi back 20 s later. Passes when the fill completes exact and the jump after it paints exact.
6. **The screen**: `adb screencap` or `simctl io screenshot` after 4, the view's rectangle against the last kept paint.

`verdict.mjs` is *RN*'s, reading `visit.json` from the run's folder. Each job's verdict step ends `|| true`: the verdict
is read from `verdict.jsonl`, never from the run's colour.

## Predictions (theory, before any run)

| | prediction | refuted by |
| --- | --- | --- |
| C1 | the core builds for `x86_64-linux-android` and `aarch64-apple-ios-sim` with no change to `client/native` or `decode.cpp` | a change needed |
| C2 | UniFFI's own Kotlin and Swift bind the core with no hand-written binding but `Surfaces.window` | another call written by hand |
| C3 | wgpu makes a surface on the `SurfaceView`'s window (Vulkan on SwiftShader) and on the `CAMetalLayer` (Metal), each offering an 8-bit unorm format | no surface or no unorm format (then the paint is named as not done there, with its cause) |
| C4 | 1–4 pass on both systems | a frame inexact, a paint ≠ reference, a step not painted |
| C5 | 5 passes on Android: one re-dial per change | a stall past 60 s, a frame lost |
| C6 | 6 is equal on both: the system composes the surface unscaled | any pixel differs (then its cause: scaling, colour space, the interop layer) |

**Copies of a frame (derived, counted in the code before the run)**, from the socket to the screen: the kernel's
datagram into quinn's buffer; the envelope's body as `Bytes` (none when one chunk holds it, else one); the decoder's
input (none: borrowed); OpenJPH's lines into `decode.cpp`'s `int32` output; into the `Vec<u8>` of samples; the texture
upload; the system's composition of the presented surface. Six or seven: *RN*'s nine less the read-back, the copy into
the platform's bitmap and the bitmap's upload, which a surface painted in place does not have. The rows' read-back is
the trial's, not the picture's.

**Threads (theory)**: the visit's coroutine (one thread of Kotlin's `Default` pool) orders the steps; another `Default`
thread waits on the core's events; Rust's tokio threads (`net`) dial, read and store decoded frames; `client/native`'s
`decoder` thread decodes; the paint runs on the calling Kotlin thread; the platform's main thread only lays out the view
and hands the core its surface.

## Fixtures and limits

`dbts_a1` as `scripts/demo-series.sh` makes it (56 HTJ2K frames); the server as built at the branch's commit, its
defaults; Android emulator `system-images;android-36;google_apis;x86_64` with `-gpu swiftshader_indirect`, the latest
`emulator` package (its version recorded in `device.txt`); iOS simulator, the iOS 18.6 runtime, Xcode 16.4, on GitHub's
`macos-15`. Behaviour and order only. The emulator's Wi-Fi and cellular are both its own NAT to the runner, so the
change moves the address and the route, never the path's delay. The store holds the whole series: a phone's budget is
not tested.

## Sources (fetched 2026-12-23 UTC)

* S1 UniFFI's manual, <https://mozilla.github.io/uniffi-rs/latest/>: "UniFFI comes with full support for Kotlin, Swift
  and Python".
* S2 UniFFI's README, <https://github.com/mozilla/uniffi-rs/blob/main/README.md>: "Kotlin Multiplatform support
  (Gobley)": "The repository contains Kotlin Multiplatform bindings generation for UniFFI, letting you target both JVM and
  Native."
* S3 Android NDK, Native Activity, <https://developer.android.com/ndk/reference/group/native-activity>:
  `ANativeWindow_fromSurface`, quoted above.
* S4 Kotlin Multiplatform, UIKit integration, <https://kotlinlang.org/docs/multiplatform/compose-uikit-integration.html>:
  "To use UIKit elements inside Compose Multiplatform, add the UIKit elements that you want to use to a UIKitView from
  Compose Multiplatform. You can write this code purely in Kotlin or use Swift as well."

## Results

Protocol at `0b998fb82`, pushed before any run. The run at that commit did not reach a visit (the release build was not
debuggable, so `run-as` refused; `ios/build.sh` took a relative path): fixed at `0935f8345`. Counted run: CI run
51293435174 at `0935f8345`, three jobs green, rows in
[`compose-app/run-51293435174-0935f8345/`](compose-app/run-51293435174-0935f8345/) (`verdict.jsonl` per system, each
visit's rows, `sums.txt`: the SHA-256 of every kept `.rgba` and `.samples`, which stay in the workflow artifacts
`compose-app-android` and `compose-app-ios` for GitHub's retention period). Emulator 37.3.10.0 (build 16970787), image
`BE2A.250530.026.F3`, API 36; iOS 18.6 runtime, Xcode 16.4.

| | Android (emulator, API 36, x86_64) | iOS (simulator, iOS 18.6 runtime, Xcode 16.4) |
| --- | --- | --- |
| C1 the core | built for `x86_64-linux-android`, no change to `client/native` or `decode.cpp` | built for `aarch64-apple-ios-sim`, the same |
| C2 the binding | UniFFI's Kotlin, and `Surfaces.window` only by hand | UniFFI's Swift, nothing by hand |
| C3 the surface | the `SurfaceView`'s window, SwiftShader (Vulkan), `Rgba8Unorm`, readable (`kept`: surface) | the `CAMetalLayer`, the simulator's GPU (Metal), `Bgra8Unorm`, readable |
| C4 first, fill, jump, scroll | 4 of 4 visits: 56 of 56 frames exact, each kept paint equal to the reference (max \|Δ\| 0) | 2 of 2, the same |
| C5 the change | 2 of 2 visits: one re-dial per change (Wi-Fi lost, Wi-Fi back), no session ended, the fill and the steps exact | not run |
| C6 the screen | **not compared**: in all four screenshots the system's "System UI isn't responding" dialog is up, and its dim covers the view (every byte differs, the view's pixels at about 0.64 of the paint) | **differs**: the view's picture is about 967 × 961 pixels at (0, 302), not 960 × 960 at (0, 300) as the view reported, so the system scales it (2 310 696 bytes differ, max 183, 2 of 2) |

All *measured*, behaviour only; the fill times in the rows (4.9–9.7 s from the open) are a CI runner's, not a phone's.

**The change, per visit** (ms from the open, *measured*; the asks on the visit's clock, the network on Rust's):
**1-change**, the system's word at 2 236, the new session at 2 240, the runner's `go` and the 55 asks at 2 378, after
it; **2-change**, the word at 1 534, the session at 1 537, the asks at 1 415, before it: owed across the re-dial and
served by the new session. The second change at ~23 s, after the fill: one re-dial each, no frame asked after it. As in
*RN*, no frame was on the wire when Wi-Fi went, and Rust records nothing per session.

**Threads** (*measured* where Rust can name them): the core's `collect` on `net` (tokio) in every visit; the paint on
the visit's Kotlin thread, unnamed to Rust (a thread Rust did not start has no Rust name); the decoder on
`client/native`'s `decoder` thread (unnamed to the rows).

**Not as written, before the rerun** (declared here before it runs): the screen check is repeated with the system's
error dialogs hidden (`settings put global hide_error_dialogs 1`) and the focused window recorded beside each
screenshot (`focus.txt`), and the view's size (Android: its width and height; iOS: its bounds at the screen's scale and
the layer's drawable size) added to the rows, so C6's cause can be named. Nothing else changes; this run's rows stay.
