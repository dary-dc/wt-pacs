# Can a React Native app hold the viewer with no web view and no socket inside the phone?

*Protocol written 2026-12-23 by the session that builds and runs it, before any counted run, and pushed first (its
commit is cited in §Results). Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (behaviour on
an emulator or a simulator only: no time from here is a phone's), **not found**.*

## The decision

[`ways-into-an-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-options/docs/app/evidence/ways-into-an-app.md)
(on `claude/app-options`, PR 707, cited as *WA*) keeps React Native as the one no-web-view way that keeps our planning
JavaScript, and fixes its trial in §6 item 2. This runs that trial, no more, to tell whether the way can hold the
viewer at all.

| outcome, per system | leads to |
| --- | --- |
| every pass holds | the way stands as far as behaviour goes; what is left is a phone's time, memory and the screens |
| a pass fails | that part is what the way costs there: its cause named; a fix row where the cause is ours |
| the app cannot be built or booted | nothing learnt on that system; the other is still delivered |

## The app, as built (`lab/rn-app/`)

* **React Native 0.81.6**, its own template, Hermes, no Expo, no store, no account; Android emulator and iOS simulator.
* **JavaScript, run as it is** (after Metro's transpile, *WA* review B4): `client/view/controller.js`, `store.js`,
  `clock.js`'s `now`, `client/decode/depth-cut.js`, imported from the repository by path, not copied. `App.js`
  constructs the `Controller` as `client/view/view.js` does, with three stand-ins under it: the downloader (its
  `want(misses, decoded)` calls the native module), the paint (`paint(f, d)` calls the native module with the frame's
  index and the display) and the events (`emit` collected for the rows).
* **Not run**: `downloader.js`, `consumer.js`, `cache.js`. They carry the frame's bytes (*WA* review B4: `cache.read`,
  `cache.write`, the decoder workers), and here **the bytes stay in Rust**: the JavaScript sees an index and a frame's
  shape (`exact`, width, height, bits, min, max), never its samples. Which of *WA* §3's ~2 500 lines ran untouched is
  counted from the app's bundle, by module.
* **Rust, one native module** (`lab/rn-app/core/`): `client/native`'s session (`transport.rs`, `wt-pacs/1` over raw
  QUIC), its decoders (`decode.rs` over `ingest/coded-frames/decode.cpp`, OpenJPH and dav1d at `ingest/tools.sh`'s
  pins, cross-built), its check (`verify.rs`) and its painter (`paint.rs` on wgpu, offscreen, read back) unchanged; the
  module adds the ask queue, a store of decoded frames, and C and JNI entry points.
* **The binding: hand-written**, the platform's own module (a Kotlin `ReactContextBaseJavaModule` over JNI; an
  Objective-C `RCTBridgeModule` over C), through React Native's interop layer. Why not *WA*'s others: Nitro and JSI's
  `ArrayBuffer` earn their cost by moving bytes into JavaScript, which this trial forbids; the generated
  `uniffi-bindgen-react-native` says of itself "should not yet be used in production" (*WA* O28). No call carries a
  frame, so the binding's copy cost is not on the frame's path.
* **The view**: a native view (`ImageView` on Android, `UIImageView` on iOS) shows the painter's RGBA, 1:1 device
  pixels (zoom 1, no fit), so the paint can be compared with the CPU reference to the code.
* **The network change** (Android): the app's `ConnectivityManager` default-network callback tells the Rust, which
  re-dials make-before-break and asks the new session for what the old one still owes (D1 as
  [`migration-arms-emulated.md`](migration-arms-emulated.md) fixed it); the emulator's change is `svc wifi disable`,
  then `svc wifi enable`, as [`emulator-network-switch.md`](../../transport/evidence/emulator-network-switch.md). On
  iOS the simulator's traffic is the Mac's and it has no network of its own to lose: its change is named as not
  emulable here unless a run shows otherwise, and the cell says which.

## The visit, per system

`series-server --raw-quic` on the runner serves `dbts_a1` (`scripts/demo-series.sh demo dbts_a1`, as
`viewer-in-app-shell.yml`); the emulator reaches it at `10.0.2.2`, the simulator at `127.0.0.1`. One visit, scripted in
`App.js` and read from the app's files:

1. **First frame**: open, frame 0 shown; its samples' XXH3 against the bundle's digest; its paint against
   `client/paint/reference.js`'s `paintReference` (Node, on the runner) on those samples: equal to the code.
2. **Fill**: every frame arrived, each digest matched (`controller.seen.exact` = frame count, `fillMs` set).
3. **Jump**: `show(⌊n/2⌋)`, then painted exact as in 1.
4. **Scroll**: 10 steps of `show(i + 1)` each awaited and painted; the last compared as in 1.
5. **Change** (Android): a second visit with the cache of decoded frames empty, `svc wifi disable` once the first
   frame is shown, `svc wifi enable` 20 s later; passes when the fill completes exact and a jump after the change
   paints exact.
6. **The screen**: `adb screencap` (Android) or `simctl io screenshot` (iOS) after 3 and 4, the view's rectangle
   compared with the painted RGBA (theory: equal, if the system composes the view's bitmap unscaled).

## Predictions (theory, before any run)

| | prediction | refuted by |
| --- | --- | --- |
| R1 | controller.js and store.js run untouched on Hermes after Metro's transpile, with at most two stand-ins: `performance.timeOrigin` (clock.js) and `Promise.withResolvers` (store.js `arrival`) | any other edit or global needed |
| R2 | the Rust builds for `x86_64-linux-android` and `aarch64-apple-ios-sim` with OpenJPH and dav1d cross-built, no source change | a change to `client/native` or `decode.cpp` |
| R3 | wgpu finds an adapter: Vulkan or GLES on the emulator's `swiftshader_indirect`, Metal on the simulator | no adapter (then the paint is named as not done there, with its cause) |
| R4 | 1–4 pass on both systems | a frame inexact, a paint ≠ reference, a step not painted |
| R5 | 5 passes on Android: one re-dial per change, the old session's frames finished or re-asked | a stall past 60 s, a frame lost |
| R6 | 6 is equal on both (the view at 1:1) | any pixel differs (then its cause: scaling, colour space) |

**Copies of a frame (derived, counted in the code before the run)**, from the socket to the screen: the kernel's
datagram into quinn's buffer; the envelope's body as `Bytes` (no copy when one chunk holds it, else one); the
decoder's input (none: borrowed); OpenJPH's lines into `decode.cpp`'s `int32` output; into the `Vec<u8>` of samples;
the texture upload; the read-back; the RGBA into the platform's bitmap; the system's upload to the screen. Nine, of
which the read-back and the bitmap copy are this trial's and not a product's (a surface painted in place has neither).

**Threads (theory)**: the JavaScript thread holds the order, the store's index and the controller; the module's queue
thread takes each call; Rust's tokio threads read the network; one decoder thread decodes; the paint runs on the
module's call thread; the main thread only sets the bitmap.

## Fixtures and limits

`dbts_a1` as `scripts/demo-series.sh` makes it; the server as built at the branch's commit, its defaults; Android
emulator `system-images;android-36;google_apis;x86_64` with `-gpu swiftshader_indirect`; iOS simulator on GitHub's
`macos-15`. Behaviour and order only. Not every version is pinned: the first runs took the runner's default Xcode
(16.4, recorded, not chosen) and the rerun chooses 16.4; the Android `emulator` package is the latest, its version
recorded in the rerun's `device.txt`; the CocoaPods resolution is kept from the rerun as `ios/Podfile.lock`. The emulator's Wi-Fi and cellular are both the emulator's own NAT to the runner,
so the change moves the address and the route, never the path's delay.

## Results

Protocol at `2792a1fab`, pushed before any run; rerun after the review at `612e43a35` (§Rerun, below). Counted run: CI run 51266081279 at `c005a4c5b`, rows in
[`react-native-app/run-51266081279-c005a4c5b/`](react-native-app/run-51266081279-c005a4c5b/) (`verdict.jsonl` per system,
each visit's rows); the run before it (51261685419 at `041ea5df5`, same results, the screen compared under the status
bar) in [`run-51261685419-041ea5df5/`](react-native-app/run-51261685419-041ea5df5/). Two earlier runs did not reach a
visit (the Android module refused, the event pump started before the open: fixed, below).

**As written, and where not** (fixed before the counted run, not after it):

* The change visit asks frame 0 alone, then the rest once the runner has taken Wi-Fi away (`go`). The controller's fill
  is timed from the open (`fillMs` 3 546 and 4 208 ms), so the first change falls inside it, but no frame but the
  first was asked before the system's word, so none was on the wire when Wi-Fi went. Per visit (ms from the open, *measured*): **1-change**,
  the system's word at 1 655, the 55 asks at 1 768, the new session at 2 661: the asks were owed across the re-dial and
  served by the new session's want; **2-change**, the word at 1 631, the new session at 1 636, the asks at 1 795, after
  it. Rust records nothing per session, so which session carried which frame is not in the rows. The fill ends before
  Wi-Fi returns 20 s later: **after the second change no frame is asked** (the jump and scroll paint from the Rust
  store), so for it only the re-dial is shown.
* iOS ran the plain visits only (the simulator has no network of its own to change, as written).
* The view sits 300 device pixels below the top, so the system's status bar is not over it; the screen is compared
  once, after the scroll.

| | Android (emulator, API 36, x86_64) | iOS (simulator, iOS 18.6 runtime, Xcode 16.4) |
| --- | --- | --- |
| R1 the JavaScript | ran; both stand-ins needed, as predicted (`performance.timeOrigin`, `Promise.withResolvers` absent) | the same |
| R2 the Rust | built for `x86_64-linux-android` with no source change | built for `aarch64-apple-ios-sim`, no source change |
| R3 the painter | SwiftShader (Vulkan) | the simulator's GPU (Metal) |
| R4 first, fill, jump, scroll | 4 of 4 visits: every frame's digest matched (56 of 56), each kept paint equal to the reference to the code (max \|Δ\| 0) | 2 of 2, the same |
| R5 the change | 2 of 2 visits: one re-dial per change (Wi-Fi lost, Wi-Fi back), no session ended; after the first, the fill and steps exact, no frame lost; after the second, no frame asked, so only the dial | not run |
| R6 the screen | equal to the painted RGBA, 0 bytes differ, 4 of 4 | equal, 2 of 2 |

All *measured*, behaviour only; the fill times in the rows (3.5–7.7 s) are a CI runner's, not a phone's.

**What of our JavaScript ran untouched** (*measured*: `git diff` against `claude/release-v0` empty for `client/`):
`client/view/controller.js` (531 lines), `store.js` (130), `clock.js` (85, `now` used), `client/decode/depth-cut.js`
(6): 752 lines. **Stand-ins**: the two globals (6 lines); `wasm-glue.js`, which `controller.js` imports for a hash this
app never takes (Metro redirect, 4 lines: its `import.meta` has no meaning in a bundle); the downloader (1 line: the
store's `want` to the module), the paint (8), the event pump that hands each frame's shape to `controller.take` (14).
**Not run**: `downloader.js`, `consumer.js`, `cache.js` (1 349 lines), because the bytes stay in Rust; their work is
`client/native`'s `view.rs` downloader and decoders, used unchanged; `view-worker.js` and `view.js`, whose seams
`App.js` replaces. So of *WA* §3's ~2 500 lines, 752 ran untouched here (*measured*), against the ~1 600 its review's
advocate derived for the bytes-in-JavaScript form.

**Lines written** (*measured*, `wc -l` at `612e43a35`): shared: `App.js` 149, Metro 21 (its config 17, the stand-in 4),
the Rust module 360 (`lib.rs` 237, `display.rs` 47 copied from `paint-check.rs`, `ffi.rs` 76), the decoders'
cross-build 85. Android only: `android.rs` 80, Kotlin 153 (`Core`, `CoreModule`, `CorePackage`, `FrameViewManager`;
the template's `MainActivity.kt` and `MainApplication.kt`, 48, not counted). iOS only: Objective-C 133, its header and
podspec 26. The runner's scripts and verdict (`android/run.sh`, `ios/run.sh`, `serve.sh`, `verdict.mjs`): 253; the
workflow, `rn-app.yml`, 212, not counted. Each job's verdict step ends `|| true`, so a run is green whatever its
visits: the verdict is read from `verdict.jsonl`, never from the run's colour.

**Copies of a frame**: as derived above, nine from the socket to the screen; none crosses into JavaScript, which
holds an index and a shape. Two are this trial's own: the painter's read-back and the copy into the platform's bitmap
(on Android a third, the direct buffer into the `Bitmap`); a surface painted in place would have neither.

**Threads** (*measured* from the rows where Rust can name them, the rest from the code): the JavaScript thread holds the
order and the store; the module's call thread (`core-calls`, named by Kotlin and by the dispatch queue, unnamed to Rust)
paints; the tokio threads (`net`) dial, read and collect decoded frames; `client/native`'s `decoder` thread decodes;
the main thread only sets the image. The rows' `net` is the thread of `collect` (`lib.rs`), which takes decoded frames,
not the decoder's, which is unnamed to the rows: the first runs' rows call the field `decodeThread`, the rerun's
`collectThread`.

**Verdict, scoped** (one demo series, `dbts_a1`, 56 HTJ2K frames; one emulator image and one simulator runtime on CI
runners; Wi-Fi lost and back on the emulator only, the first change before the fill's asks and across the re-dial,
the second after the fill): a React Native app holds the viewer with no
web view and no socket inside the phone. Our controller and store run on Hermes untouched with two one-line globals;
`client/native`'s session, decoders, check and painter build and run on both systems unchanged; every frame is exact
and every compared paint and screen equals the reference to the code. Not shown: a frame on the wire when Wi-Fi goes, a
frame asked after the second change, a change on iOS, a phone, time, memory, the screens a reader uses.

### Rerun at the fixed commit (2026-12-23, after the blind review)

Run as written (the protocol above unchanged), after the review's fixes: `lab/Cargo.lock` at the root lock's versions
(`scripts/dep_audit.py`'s `lab_lock_follows_root()` empty; the painter now built against wgpu and naga 30.0.1, the
product's), `jni` 0.22.4 under `android.rs`, Xcode 16.4 chosen, each visit's `.rgba` and `.samples` uploaded. CI run
51272740727 at `612e43a35`, three jobs green; rows in
[`react-native-app/run-51272740727-612e43a35/`](react-native-app/run-51272740727-612e43a35/), with `sums.txt` per system:
the SHA-256 of every kept `.rgba` and `.samples`, checked against the artifacts `rn-app-android` and `rn-app-ios`
(which hold the files themselves, kept by GitHub for its retention period, not in the repository). Emulator 37.3.10.0
(build 16970787), image `BE2A.250530.026.F3`; `ios/Podfile.lock` committed from this run.

| | Android (4 visits) | iOS (2 visits) |
| --- | --- | --- |
| R1–R4 | as the first run: both stand-ins, SwiftShader (Vulkan), 56 of 56 exact, every kept paint equal to the reference (max \|Δ\| 0) | as the first run: Metal, 56 of 56, max \|Δ\| 0 |
| R5 | 1-change: the system's word at 1 971 ms, the 55 asks at 2 161, the new session at 2 973 (asks owed across the re-dial); 2-change: word 1 620, session 1 622, asks 1 966 (after it); second change at ~26 s, one re-dial each, no frame asked after it | not run |
| R6 | 0 bytes differ, 4 of 4 | 0 bytes differ, 2 of 2 |

All *measured*, behaviour only; ms are from the open, the asks on the app's clock and the network's events on Rust's,
whose origins differ by under 0.25 s (Rust's open dial at 32–230 ms). `collectThread` is `net` in every visit. The
first run's rows stay as they were; this run moves none of its findings.

## For the owner, in plain words

We built the smallest phone app that shows our viewer without a web page inside it: React Native for the app, our
existing planning code (which frame to fetch next, which to keep) running unchanged in its JavaScript engine, and our
Rust networking, decoding and drawing code underneath, which never hands the pictures to JavaScript. On Android's
emulator and iPhone's simulator it opened the demo series, showed the first image, fetched all 56 images, jumped to the
middle and scrolled ten images, and every image was exactly right, checked pixel by pixel against our reference and
against a screenshot. On Android we also switched Wi-Fi off and on during the visit: each time the app reconnected by
itself. The images asked right after Wi-Fi went off all arrived exactly; by the time Wi-Fi came back every image had
already arrived, so that second reconnection is shown working but carried nothing. Two small gaps had to be filled for our code to run (a timing value and one promise
helper that React Native's engine lacks), and about 1 000 lines were written for the app, a third of them for one
platform only. What this does not show: a switch while an image is on its way, a switch on iPhone, a real phone,
or any speed; and the app has none of the viewer's real screens yet.
