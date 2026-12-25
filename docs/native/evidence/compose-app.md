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
| C6 the screen | **not compared**: in all four screenshots the system's "System UI isn't responding" dialog is up, and its dim covers the view (every byte differs, the view's pixels at about 0.64 of the paint) | **differs**: the view's picture is about 967 × 961 pixels at (0, 302), not 960 × 960 at (0, 300) as the view reported, so the system scales it (2 310 696 bytes differ, max 183, 2 of 2) (*corrected 2026-12-23*: the system scaled the whole window, not the view: §The iOS screen's cause) |

All *measured*, behaviour only; the fill times in the rows (4.9–9.7 s from the open) are a CI runner's, not a phone's.

**The change, per visit** (ms from the open, *measured*; the asks on the visit's clock less its `open` step, the network
on Rust's, which starts at the open call, so the two differ by the call's few ms): **1-change**, the system's word at
2 236, the new session at 2 240, the runner's `go` and the 55 asks at 2 280, after it; **2-change**, the asks at
1 380, the word at 1 534, the session at 1 537: owed across the re-dial and served by the new session. The second
change at ~23 s, after the fill: one re-dial each, no frame asked after it. As in *RN*, no frame was on the wire when
Wi-Fi went, and Rust records nothing per session.

**Threads** (*measured* where Rust can name them): the core's `collect` on `net` (tokio) in every visit; the paint on
the visit's Kotlin thread, unnamed to Rust (a thread Rust did not start has no Rust name); the decoder on
`client/native`'s `decoder` thread (unnamed to the rows).

**Not as written, before the rerun** (declared here before it runs): the screen check is repeated with the system's
error dialogs hidden (`settings put global hide_error_dialogs 1`) and the focused window recorded beside each
screenshot (`focus.txt`), and the view's size (Android: its width and height; iOS: its bounds at the screen's scale and
the layer's drawable size) added to the rows, so C6's cause can be named. Nothing else changes; this run's rows stay.

### Rerun with the screen's causes recorded (2026-12-23)

As declared above, at `ca6375dbb`: CI run 51298676926, three jobs green, rows in
[`compose-app/run-51298676926-ca6375dbb/`](compose-app/run-51298676926-ca6375dbb/) (`focus.txt` per Android visit;
`sums.txt` against the artifacts as before). Same emulator, image, runtime and Xcode.

| | Android (4 visits) | iOS (2 visits) |
| --- | --- | --- |
| C1–C4 | as the counted run: 56 of 56 exact, every kept paint equal to the reference (max \|Δ\| 0) | the same |
| C5 | 1-change: asks at 1 258, word 1 387, session 1 390; 2-change: asks 1 482, word 1 613, session 1 616 (both owed across the re-dial); second change at ~25 s, one re-dial each, no session ended | not run |
| C6 | **equal**: 0 bytes differ, 4 of 4; the app's window focused (`focus.txt`); the view 960 × 960 at (0, 300) | **differs as before**, 2 310 696 bytes, max 183, 2 of 2; the view reports 960 × 960 pixels at (0, 300) (320 points at scale 3), its layer's drawable 960 × 960, yet the screenshot's picture fits best (*measured*, a search over sizes and offsets) as the paint scaled to about 967 × 965 from y 304 (*corrected 2026-12-23*: the whole window drawn at 1170 × 2532 and scaled to 1179 × 2556, because of the SDK the binary records: §The iOS screen's cause) |

All *measured*, behaviour only. The paint on the surface is exact on both systems: what the core presented, read back,
equals the reference to the code. On the simulator what reaches the screenshot is that texture resized by under 1 %
after the view. ~~**Cause not found.** Theory, two candidates: the simulator's composition of a Metal layer (the *RN*
trial's `UIImageView` was equal on the same runtime), or Compose's placement of the UIKit view. What decides: the same
`CAMetalLayer` view in a plain UIKit window without Compose, on the simulator, and on an iPhone; neither run here.~~
*Retracted 2026-12-23*: neither candidate; the cause is our build (the SDK its binary recorded), measured one change at a
time below, and with it fixed the screen equals the paint.

### The iOS screen's cause (declared 2026-12-23, before its run)

A review (blind, 2026-12-23) fitted the rerun's iOS screenshots better as the whole window drawn at 1170 × 2532 and
scaled to the simulator's 1179 × 2556 (mean |Δ| 0.442 over a 900 × 900 box, against 1.442 for the fit above): the
390 × 844-point screen of earlier iPhones at scale 3. *Theory*: the app runs at a compatibility size because of how
`ios/build.sh` links it (`swiftc`, deployment target 15.1, an `Info.plist` without the keys Xcode writes), which the
*RN* trial's Xcode-built app did not share; then neither candidate above is the cause.

**The decision**: is the < 1 % resize ours, in the build, or the system's? **The run**: the app as built and three
copies each changing one thing (`ios/variants.sh`: *plist*, the keys Xcode writes; *minos*, deployment target 18.0;
*sdk*, the SDK the binary records set to the installed one), each launched once on a new iPhone 16 (iOS 18.6 runtime)
to record the screen its process is given (`UIScreen.main` bounds, `nativeBounds`, `scale`, `nativeScale`, the window's
frame; no Compose, `ios/screen.sh`); then the two plain visits, as before, on the first copy whose bounds are
393 × 852 points, else on the app as built; the visits' rows now carry the same screen record. **Predictions and what
refutes them**: S1, the app as built reads 390 × 844 (refuted by 393 × 852: then the theory is wrong and the plain
UIKit `CAMetalLayer` view without Compose decides between the two candidates above, a run of its own); S2, at least one
copy reads 393 × 852, and the visits on it show C6 equal, 0 bytes differ (refuted by any differing byte: then the
resize has a second cause). Which copy fits names the cause; more than one fitting is reported as it falls. Fixtures as
above; the Android job runs unchanged and its rows are not counted here.

### The iOS screen's cause: results (2026-12-23)

As declared above (at `2c5b4acd0`), CI run 51306140395 at `d70d3d68e`, three jobs green, iOS rows in
[`compose-app/run-51306140395-d70d3d68e/ios/`](compose-app/run-51306140395-d70d3d68e/ios/) (`variants.txt`: each
copy's recorded build version and `Info.plist`; `screen-<copy>/screen.json`; the visits' rows; `sums.txt` checked
against the artifact, 12 of 12). Same runtime and Xcode; the installed simulator SDK is 18.5.

| copy | the binary records | the screen the process is given (*measured*) |
| --- | --- | --- |
| base, as `ios/build.sh` built it | minos 15.1, **sdk 15.5** | 390 × 844 points, `nativeBounds` 1170 × 2532, scale 3, window 390 × 844 |
| plist, Xcode's keys added (`DTSDKName` iphonesimulator18.5 and the rest) | minos 15.1, sdk 15.5 | 390 × 844, the same |
| minos, deployment target 18.0 | minos 18.0, sdk 15.5 | 390 × 844, the same |
| sdk, the recorded SDK set to 18.5 | minos 15.1, **sdk 18.5** | **393 × 852**, `nativeBounds` 1179 × 2556, window 393 × 852 |

S1 holds and S2 holds: the two plain visits ran on the *sdk* copy, C1–C4 as before (56 of 56 exact, every kept paint
equal to the reference, every kept `.samples` matching its frame's digest), and **C6 equal: 0 bytes differ, 2 of 2**,
the view 960 × 960 at (0, 300) in a 1179 × 2556 screenshot. The review's `fit.py` on these screenshots: 0.000 for the
geometry the view reports, 3.754 and 3.923 for the two scaled fits. **The cause** (*measured*, one change at a time):
the SDK version the app's binary records. Linked against 15.5, the system gives the process the 390 × 844 screen of
earlier iPhones and scales its whole window to the iPhone 16's; the `Info.plist` keys and the deployment target do not
move it. Why `swiftc`'s link records 15.5 when the installed SDK is 18.5: **not found**. The resize was ours, in the
build; the two candidates named under the rerun are retracted, and neither the plain UIKit view nor an iPhone is needed
to explain it.

**Taken into the build** (declared here before its run): `ios/build.sh` sets the recorded SDK to the installed one
after the link, as the *sdk* copy did; the next run's *base* copy is then that build, and its screen and its two visits
are the check.

**The fix's run**: CI run 51312043180 at `0e00b66f4`, three jobs green, iOS rows in
[`compose-app/run-51312043180-0e00b66f4/ios/`](compose-app/run-51312043180-0e00b66f4/ios/) (`sums.txt` 12 of 12). The
build as made now records minos 15.1, sdk 18.5; all four copies read 393 × 852 points (`nativeBounds` 1179 × 2556), so
the visits ran on the build itself: C1–C4 as before, every kept `.samples` matching its digest, and **C6 equal, 0 bytes
differ, 2 of 2**; `fit.py` 0.000 for the view's own geometry in both (*measured*, behaviour only, one runtime).

## What the trial records

**The binding** (*measured*, the generated files): UniFFI's Kotlin (1 345 lines, JNA) and Swift, both generated from
the built library at each run, none committed; written by hand on top: the `Core` interface (6 calls, common), its
Android implementation (6 lines), its Swift one (12), and `Surfaces.window` (JNI, 4 lines of Rust, 7 of Kotlin).

**The plan** (*derived*): here `client/native`'s plan, so none of the browser's `controller.js` (531 lines) and
`store.js` (130) runs and nothing in Kotlin plans; what is new for it is the display rule (15 lines of Rust). That plan
is `window.rs`'s, simpler than the browser's (no decode-first order, no jump wait, no level choice): parity with the
browser's plan is not shown. The plan in Kotlin instead (*theory*): a port of those ~660 lines, line for line, with the
`Store` and its want then in Kotlin and Rust's `show` replaced by a `want(order)` call as *RN*'s.

**Lines written** (*measured*, `wc -l` at `ca6375dbb`): shared: the Rust core 509 (`lib.rs` 338, `gpu.rs` 124,
`display.rs` 47 copied from *RN*), the bindings' runner 3, common Kotlin 219 (`App.kt` 58, `Visit.kt` 161), Gradle 82 (`build.gradle.kts` 6, `settings.gradle.kts` 15,
`app/build.gradle.kts` 57, `gradle.properties` 4; first given as 80, corrected 2026-12-23);
Android only: `android.rs` 41, `MainActivity.kt` 98, the manifest 13; iOS only: `MainViewController.kt` 34,
`App.swift` 81, `Info.plist` 26, `build.sh` 31. The decoders' cross-build 85 (*RN*'s, copied). The runner's scripts and
verdict (`android/run.sh`, `ios/run.sh`, `serve.sh`, `verdict.mjs`): 253; the workflow, `compose-app.yml`, 229, not
counted.

**Copies of a frame**: as derived above, six or seven from the socket to the screen; none crosses into Kotlin or
Swift. The rows' read-back of the presented texture is the trial's own.

**Verdict, scoped** (one demo series, `dbts_a1`, 56 HTJ2K frames; one emulator image and one simulator runtime on CI
runners; Wi-Fi lost and back on the emulator only, the first change across the re-dial or just before the asks, the
second after the fill): a Compose Multiplatform app holds the viewer with no web view and no socket inside the phone.
`client/native`'s session, decoders, check, plan and painter build and run unchanged on both systems behind UniFFI's
own generated Kotlin and Swift, with one JNI call written by hand; every frame is exact and every paint the core
presents equals the reference to the code; the screen equals it too, on Android and, once the build records the
installed SDK, on the iOS simulator (*corrected 2026-12-23*: this said "resized by under 1 %, cause not found"; the
resize was our build's, §The iOS screen's cause). Not shown: a frame on the wire when Wi-Fi goes, a change on iOS, the
browser's plan, a phone, time, memory, the screens a reader uses.

## For the owner, in plain words

We built the smallest Compose Multiplatform app that shows our viewer without a web page inside it. The screen is
Compose; underneath, our Rust code does everything else: it connects, fetches, checks, decides which image to fetch
next, and draws straight into the phone's own drawing surface, so no image ever passes through Kotlin or Swift. The
connection between Kotlin or Swift and Rust is generated by a standard tool (UniFFI); only one small piece had to be
written by hand on Android, to hand Rust the drawing surface. On Android's emulator and iPhone's simulator the app
opened the demo series, fetched all 56 images, jumped to the middle and scrolled ten images, and every image was
exactly right, checked pixel by pixel. On Android, switching Wi-Fi off and on made the app reconnect by itself each
time, with every image still arriving exactly. On the iPhone simulator the screenshot first showed our exact drawing
slightly enlarged (less than 1 %); the cause was in how we built the app: it told iOS it was made with an older iPhone
toolkit, so iOS drew the whole app for an older, slightly smaller screen and stretched it. Built to say the toolkit it
was really made with, the app gets the full screen and the screenshot equals our drawing exactly. One thing to know: this app uses
our Rust code's own simpler fetching plan, not the browser's planning code, which Compose cannot run (it would have to
be rewritten in Kotlin, about 660 lines). Not shown: a real phone, speed, memory, a switch on iPhone, or a switch while
an image is on its way.
