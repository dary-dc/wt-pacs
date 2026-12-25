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
  the counted run, see §Results), so the square shows a **crop**: of the 1142 × 1785 frame, 1080 × 1080 in portrait
  (57 % of its area) and 586 × 586 turned (17 %), with no fit, zoom or pan to reach the rest (*derived*, from the
  sizes). A visit with the word `fit` paints the frame fitted instead (§Fit, 2026-12-25). The RGBA goes to Slint as an image: **one copy out of the GPU and one back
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
(the two checks of the checks, then plain), two on iOS; since 2026-12-25 a *fit* visit after them on each, reported only. Before each step on Android the system's dialogs are closed
(`CLOSE_SYSTEM_DIALOGS`; added before the counted run, see §Results).

| step | what is done | holds when |
| --- | --- | --- |
| first | the app opened on the series | frame 0 painted; its samples' xxh3 is the series' digest and its RGBA is `client/paint/reference.js`'s on them, byte for byte |
| fill | wait for every frame | every frame decoded and checked exact by the core (`verify.rs`) |
| drag | Android: `input swipe` along the slider, from its left end to its middle; iOS: the simulator takes no touch from the command line, so the app sends Slint pointer events to its own slider 15 s after the first paint (3 s in the try before the counted run) (said so in the verdict as "the app's own events") | a `moved` row, and the frame painted within 3 of where the drag lets go, exact as above: frame 28 of 56 for the swipe, which ends at the slider's middle, and 33 for the app's own press, which ends at 60 %, from the slider's layout as the tap's frame is (*corrected 2026-12-25*: "a frame other than 0" until then, which a one-frame move passed) |
| tap (Android, added before the counted run; reported, not a pass condition) | `input tap` at three quarters of the slider | the frame painted, and which |
| fit (added 2026-12-25 after the counted run; reported, not a pass condition) | a fourth visit on Android (upright, then turned) and a third on iOS with `fit`: the frame fitted to the square | its paint against `reference.js`'s fitted paint, worst code off, against the 1-code bound `../README.md` holds the fitted paint to |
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

Protocol pushed at `f1ed349a7`, amended at `d6e225ea5` (16:26:39 UTC). Counted run: GitHub Actions run 51817083202 on
`61b7d89f9`, created 2026-12-25 16:48:38 UTC. *Corrected 2026-12-25 (its blind review):* the page's commit naming the
tap step and the network step's place, `53c8edd2c`, was pushed at 16:48:45, **7 s after** the counted run was created;
the code and the verdict it describes were pushed before (`b992b88af` 16:48:25, `61b7d89f9`). And the counting rule
moved: the row's Resume at 15:34 counted "the first run after f1ed349a7 that can paint"; runs 51810944632 and
51814362598 painted after it and became tries. Their verdicts are committed (`rust-app/try-*`), and none shows more
than the counted run (Android's drag reached frame 1 or 2 there, 0 here). Raw rows in
[`rust-app/run-51817083202/`](rust-app/run-51817083202/) (each step's `rows.json`, the verdicts, the step logs; the
screenshots and paints left the run as its artifact, their hashes in `sums.txt`). Behaviour only (*measured*, emulator
and simulator).

| check | Android 16 emulator (x86_64, SwiftShader Vulkan) | iOS 18.6 simulator (iPhone 16, Metal) |
| --- | --- | --- |
| first: frame 0 exact, byte for byte against `reference.js` | holds | holds |
| fill: 56 of 56 frames checked exact by the core | holds | holds |
| drag along the slider | **fails**: `input swipe` from the slider's left end to its middle, where the slice should be about 28, leaves it at 0 in all three visits (one `moved` row, at the press, none after); in the two tries it reached frame 1 or 2, and in a second attempt of this run on the same commit 1, 1 and 0, which the check as first written passed (§The checks, corrected) | holds, with **the app's own events** (no system touch on the simulator): frame 35 of 56 (33 expected), exact, in both attempts |
| tap on the slider (reported) | the system's tap at three quarters moves the slice to frame 41 of 56, exact, in all three visits | not run |
| return after leaving | holds: same frame, paint exact, the screenshot's square equal byte for byte | holds, the same |
| rotation | holds: the window 2400 × 1080, the same frame painted at 586 px, exact, the screenshot equal | not run |
| network: the system's word, then a re-dial on it | holds: two words (Wi-Fi off, on), each followed by a session dialled with cause `network`, 30–35 ms after the word is kept (the window's 30 ms tick passes it on) | not run (the simulator's traffic is the Mac's); the path monitor's first update reaches the rows at 1.9 s, kept, not a change |
| *alter* (a sample changed) | caught: "samples differ from the frame's digest" at every step | caught, the same |
| *deaf* (the word not passed on) | caught: the two words present, no re-dial | not run |

**Lines by language** (non-empty, the app's own files at the counted run, `lab/rust-app/`): Rust 462 (`lib.rs` 237 the
window and the visit's rows, `viewer.rs` 146 the core's holder, `android.rs` 37, `ios.rs` 29, `main.rs` 10, `build.rs`
3); Slint 51; **Java 14** (`NetworkWord.java`); the Android manifest 17 and the iOS property list 33 lines of XML; build
scripts 38 lines of shell and 24 of Cargo (*corrected 2026-12-25*: Rust 459 and Cargo 27 counted `build.rs` as Cargo); the runner and verdict 285 (not the app). The core it holds is `client/native`'s, unchanged. **Written
by the toolkit, not by us**: Slint's Android backend carries `SlintAndroidJavaHelper.java`, 679 non-empty lines, which
its build compiles with `javac` and `d8` and loads at run time from memory (S3: `build.rs`, `javahelper.rs`'s
`InMemoryDexClassLoader`); so the APK holds Java even where we write none. On iOS: no line outside Rust but the
property list.

**Sizes** (*measured*, release, LTO): Android, `librust_app.so` 24.3 MB unstripped, `libdecode.so` 3.9 MB, the APK 12.1
MB (x86_64 only); iOS, the simulator binary's disk use 19 556 KiB by `du -k`, 20.0 MB (arm64, decoders linked in; a
disk use, not a file size as Android's are; *corrected 2026-12-25* from "19.6 MB"). Both carry Skia: Slint's iOS guide names
the Skia renderer (S1), and its Android backend depends on `i-slint-renderer-skia` alone (S3, its `Cargo.toml`).

**Found on the way** (the two tries before the counted run, verdicts in `rust-app/try-*`): Skia's prebuilt Android
library needs a newer libc++ than NDK 27's (`__hash_memory` not found at load), so the build takes the newest NDK
offered (30.0 here) and links libc++ statically; a paint fitted to the square differed from the reference by up to 2
codes at 1080 px and 4 at 586 px on the Android emulator and 1 on iOS (try 51810944632's rows), where `../README.md`
holds the fitted paint to 1 code, so the counted run paints 1:1 (exact, as the Compose trial found) and the fitted
paint is its own step since (§Fit); on iOS the app's own press, dispatched while our tick held its
state, re-entered it through Slint's callback and the app died (ours, fixed); the emulator's own "System UI isn't
responding" dialog took a swipe and covered two screenshots (closed before each step since); an idle viewer lets its
session go (`view.rs` `sessions`), so a network word after that dials nothing, by design: the network step runs while
the session is up.

**Seen in the review** (2026-12-25, *measured* on the counted run's screenshots and a second attempt's rows): the
slider's track right of the handle is drawn black on the black window (every pixel `(0, 0, 0)` from the handle to the
end, both systems), so where the series ends is read from the label alone; and on iOS the first step can be kept after
the app's own press (the second attempt's *alter* visit: first paint at 3.96 s, kept after the press at 18.98 s, at
frame 35), which there was caught anyway but on a plain visit would fail the first check for the runner's timing, not
the app's.

## Fit, 2026-12-25

Added after the counted run by its fix (the blind review's M1), reported, not a pass condition. Run: GitHub Actions
run 51843867629 on `4d2af95a2` (the app from `lab/rust-app`'s own lock), the same runners and series as the counted run;
raw rows in [`rust-app/run-51843867629/`](rust-app/run-51843867629/). Frame 0 fitted to the square, against
`reference.js`'s fitted paint (*measured*, codes off out of 255, over every RGBA byte):

| system, square | the app's paint against the reference | the same frame and display, our painter on lavapipe (llvmpipe, Mesa 25.2.8), against the reference | the screenshot's square against the app's paint |
| --- | --- | --- | --- |
| Android emulator, SwiftShader, 1080 px | worst **2**, 51 378 bytes of 4 665 600 | worst 1, 393 bytes | equal |
| the same, turned, 586 px | worst **4**, 37 350 of 1 373 584 | worst 1, 129 | equal |
| iOS simulator, Metal, 1179 px | worst 1, 3 078 of 5 560 164 | worst 1, 318 | equal |

The lavapipe arm (this fix's container, the samples and the display the app kept, `client/native`'s `paint-check`
example; `lavapipe/compare.txt`) holds the 1-code bound at all three sizes, so the excess is **the emulator's GPU, not
the painter** (*derived*: the same code, input and display; only the Vulkan device differs). The square on the screen
is the app's paint byte for byte, so the reader on that emulator sees the 4 codes. The rest of the run as the counted
run: every check of the plain visit on iOS holds; on Android the plain visit fails on the drag alone (slice 0 against
28; 1 in *deaf*), now caught by the corrected check, and the tap lands on 41. Not shown: a phone's GPU.

**Verdict, with its scope.** On one emulator and one simulator, behaviour only: a window in Rust alone paints the
series exact on both, for the 1:1 crop it shows (57 % of the frame upright, 17 % turned; there is no fit, zoom or pan
in this window), and fitted within the 1-code bound on iOS and on lavapipe but up to 4 codes off on the Android
emulator, from the emulator's GPU (§Fit); it comes back exact after leaving, survives a rotation on Android, and re-dials on the system's word
on Android with 14 lines of Java of ours. It takes a tap but **not a drag on Android**: the slider does not follow an
`input swipe`, cause not found (between Android's motion events and Slint's touch handling: the backend turns each
`MotionEvent` into its own touch events, S3 `androidwindowadapter.rs`). *Corrected 2026-12-25 by §The drag's results:
the cause is Android's back gesture, which takes a swipe that starts near the left edge; kept from it, the slider
follows (15 more lines of Java, 29 in all), and a fast flick still lands short.* On iOS a drag through Slint's own events works,
a system drag was not tried. So the first outcome stands, with that count, **except the drag**, which is open: until it
is settled, "usable" is not shown on Android. Not shown anywhere: a phone's time or GPU, fit, zoom and pan in the window, a screen reader, text entry, the
store's packaging and signing.

**What follows** (the rule of the same day): the drag is the reader's problem in an all-Rust app, so its cause is a
row of its own, appended with its review: record the pointer events Slint delivers during a swipe, swipe from the
handle's centre and from the track, slower and faster, and say whether the cause is ours, the toolkit's or the
emulator's input. The copy out of the GPU per paint (300 ms for the first paint on SwiftShader, a time not quoted as a
phone's) is a cost of this build only: Slint's `unstable-wgpu-30` would share the painter's device.

### For the owner, in plain words

We built the viewer as an app written in Rust alone: one Rust screen toolkit (Slint) for the slider and the label, our
own Rust for the connection, the decoding, the check and the painting, and no web page. It ran on an Android emulator
and an iPhone simulator. On both it showed every image of the test series exactly, pixel for pixel, but only the middle of each, life-size:
upright the screen holds a little over half of the picture, turned sideways a sixth, and this window has no way to
shrink, zoom or move it. Shrunk to fit, the picture stays within the one shade the rules allow on the iPhone
simulator; on the Android emulator it is up to four shades off, and the same painting on another software graphics
card is within one, so that is the emulator's graphics, not our code. It came back
correctly after the app was left and reopened. On Android it also survived turning the phone sideways, and when Wi-Fi
went off and on it heard the system and reconnected at once. The only code we had to write outside Rust is 14 lines of
Java on Android (29 with the drag's fix; the system's network notice is only offered to Java); on the iPhone, none. The toolkit itself brings
about 680 lines of Java on Android, written and maintained by its makers. One thing did not work: dragging the slider
with a finger on the Android emulator did not move it (once it moved by one image of 56, which the first test wrongly
took for a working drag; the test now asks that it lands near where the finger let go), though tapping it did. The
slider's track past the handle is drawn black on black, so you cannot see where the series ends. The follow-up found why the drag failed (Android's
"back" swipe from the screen's edge took the finger) and fixed it: see §The drag, for the owner in plain words. An
all-Rust app is a real route, not a wish, and the drag now works on the emulator, except a very fast flick. Nothing here says how fast it is on a real phone.

## The drag on Android (protocol pushed 2026-12-25 20:01 UTC, revised after each try, last at 21:01, before the counted run)

**Decides** whether an all-Rust app's screens are usable on Android. Outcomes: (a) the cause is ours (the window's
30 ms tick, a paint on the UI thread, where the press lands): fixed in `lab/rust-app/`, the drag then checked as the
trial's; (b) the toolkit's touch path: the line named with its version, and what a Slint app must do instead; (c) the
emulator's input only: shown by a second input source.

**The path, read in the sources (S4, S5; theory).** The backend turns each `MotionEvent` into a touch event of Slint's
(`MotionAction::Move` → `TouchPhase::Moved`, with the event's history); one finger becomes a mouse press, moves and a
release (`i-slint-core` `input.rs`, `process_moved`: "if self.primary_touch_id == Some(id) { events.push(MouseEvent::Moved
{ ... }) }"). The slider (`common/slider-base.slint`, the `fluent` style its build compiles by default) jumps only on a
press off its thumb, "if (!root.handle-has-hover) { root.set-value(...) }", and follows a move only while its
`TouchArea` holds the grab: "moved => { ... root.set-value(self.pressed-value + ... (touch-area.mouse-x -
touch-area.pressed-x) ...) }". So a swipe that starts on the thumb moves nothing at the press and everything after it;
one that starts on the track jumps at the press, then follows. Nothing read drops moves.

**Predictions.** If the path is as read, each arm ends near three quarters of the series (index ≈ 41 of 55) and the rows
hold one pointer row per delivered move. Refuted by: (a) pointer rows during the swipe but the value fixed (the slider's
logic, or our handler); (b) no pointer rows after the press while the system sent moves (the backend or the core); (c)
`input swipe` fails and `input motionevent` passes (the emulator's injection).

**The try (run 51840209917, 2026-12-25, measured, behaviour only; raw rows in
[`rust-app/drag-try-51840209917/`](rust-app/drag-try-51840209917/android/)).** The trial's swipe, pressed at x = 50
physical px (19 logical) and swept over 800 ms, gave the slider two moves (22 and 35 logical) and then the touch's end,
about 110 ms after the press, at 35: the slider never saw the rest of the swipe. The one `input motionevent` arm that
ran (from a quarter of the track, eight moves 0.3 s apart) gave the slider every move, frame 14 at the press to 43 at
the end. (The other nine arms did not run: `adb shell` in the loop read the order's file as its input; fixed.)

**The suspect, then (theory, S6).** Android's gesture navigation takes an inward swipe from the screen's left edge as
"back": "The new system gesture for back is an inward swipe from either the left or the right edge of the screen. This
might interfere with app navigation elements in those areas." The window then hears its touch end. The trial's swipe
starts 50 px from the edge; the motion arm started at 291. An app keeps a control from that gesture with
`View.setSystemGestureExclusionRects()`, and "The `DrawerLayout` and `SeekBar` components support automatic opt-out
behavior out of the box" (S6). Slint 1.19.1's Android backend sets no exclusion (no such call in S4). **The fix** in
`lab/rust-app/`: the app keeps the slider's rectangle (24 logical px above and below its centre) from the back gesture,
as Android's own slider does: `android/Edges.java` (one call on the UI thread) from `keep_from_edges` in `lib.rs`.

**Predictions, sharpened.** With gesture navigation and the slider left open (the trial's app), a swipe from the edge
ends early and moves the slice little; from the thumb (68 px) or the track (291 px) it follows. With the slider kept,
or with three-button navigation (no back gesture), every arm ends near index 42 (theory: 43 from the edge, 42 from the thumb, 43 from the track, by `slider-base.slint`'s arithmetic at 2.625 px per logical px). Refuted by: an edge arm that fails
with the slider kept, or under three-button navigation (then the cause is elsewhere, and (b) or (c) is next); an
open edge arm that passes under gesture navigation (then the gesture is not the cause).

**The second try (run 51843265970, 2026-12-25, measured, behaviour only; raw rows in
[`rust-app/drag-try-51843265970/`](rust-app/drag-try-51843265970/android/)), not counted.** The 30 arms of each visit
switched the navigation between arms, and each switch relaunched the activity: the rows began again (the last arms'
`at` is about 10 s from a start), so an arm's rows and its window no longer matched, and arms ran while the new window
filled. Its table is not read. What it does show: the exclusion took (`dumpsys window`: "mSystemGestureExclusion=SkRegion((42,1302,1038,1428))"),
and the last arm read whole (a swipe from the left end over 3 000 ms, in one window's life) followed every move to 42,
the paints 212–222 ms each on the window's thread between the moves.

**Arms** (`lab/rust-app/android/run.sh` `drags`, after the trial's steps): four visits, the navigation set before each
starts: `open` (gesture navigation, the slider left to the back gesture, `{"open": true}`), `plain-three`
(three-button, kept), `plain` (gesture, kept), `open-three` (three-button, open); in each, every combination of start
(the track's left end, 8 px in, as the trial pressed; the thumb's centre; a quarter of the track) and input (`input
swipe` over 200, 800 or 3 000 ms; `input motionevent` DOWN, eight MOVEs 0 or 0.3 s apart, UP), 15 arms, from a reset
tap at the track's left end, to three quarters of the track, in the order `random.Random(1225…1228)` gives. **Measured in each:** the pointer positions Slint
gives the slider's parent (a `TouchArea` over the controls, rows only, `pointer`), the `moved` rows, the navigation mode
the system reports. **Pass:** the last `moved` index 42 ± 3. **Fixtures:** the trial's (`dbts_a1`, 56 frames; one API 36
x86_64 emulator, SwiftShader, on a GitHub Linux runner). Behaviour only; no time here is a phone's.

### The drag's results (run 51847393685 at `f248efd57`, 2026-12-25, measured, behaviour only)

Raw rows, each arm's order and the system's exclusion region per visit in
[`rust-app/drag-run-51847393685/`](rust-app/drag-run-51847393685/android/) (`table.txt` is the table below by arm).
Fixtures: `dbts_a1`, 56 frames; one API 36 x86_64 emulator (Android 16, SwiftShader) on a GitHub Linux runner; the
pointer positions are the system's injected ones (`input`), not a finger's. Passes are arms ending at index 42 ± 3:

| visit (navigation, slider) | from the left end | from the thumb | from a quarter of the track |
|---|---|---|---|
| `open` (gesture, left to the back gesture) | **0 of 5**: the touch ends at 67–160 px | **0 of 5**: ends at 87–158 px | 5 of 5 |
| `plain` (gesture, kept) | 5 of 5 | 3 of 5 | 5 of 5 |
| `plain-three` (three-button, kept) | 4 of 5 | 3 of 5 | 5 of 5 |
| `open-three` (three-button, left) | 4 of 5 | 3 of 5 | 5 of 5 |

The system reports the region kept in the two kept visits and none in the others (`dumpsys window`:
"mSystemGestureExclusion=SkRegion((42,1302,1038,1428))"; "SkRegion()").

**1. The trial's failure is Android's back gesture (outcome a: where the press lands; fixed).** Under gesture
navigation a drag that starts within the edge's reach (the left end at 50 px, the thumb at 68 px) is taken by the
system after its first moves: the slider hears the touch end at 67–160 px, every time; from 291 px it follows. Keeping
the slider's rectangle from the gesture (`android/Edges.java`, 15 lines of Java, and `keep_from_edges` in `lib.rs`),
or removing the gesture (three-button navigation), makes the same drags follow to the end. Android's own `SeekBar`
does this unasked (S6); Slint 1.19.1's slider on Android does not (no exclusion call in S4), so **a Slint app on Android
must keep its sliders (and any horizontal drag near an edge) from the back gesture itself**, through
`View.setSystemGestureExclusionRects`, which only Java or JNI reaches. The trial's own drag (from the left end to the
middle over 800 ms) now moves the slice in every visit, to 23, 24 and 23 (`alter`, `deaf`, `plain`), but its check as
corrected on `claude/rust-app-trial` (within 3 of 28, where the finger let go) is not met: the residual below.

**2. A residual, in every visit: a fast drag stops short.** Five failures outside `open` are the swipes of 200 ms (to 6–15)
and from the thumb over 800 ms (33–38); every slow swipe and every `motionevent` arm passes there. The rows show why
(for example `plain`, from the thumb over 200 ms): moves to 120 and 180 px each paint a frame on the window's thread
(140–143 ms on SwiftShader; 474 paints in the four visits, 109–292 ms, median 138), and the next thing the slider
hears is the release at 789 px; the moves between were not delivered to it, and Slint's slider takes no value from a
release ("if (event.kind == PointerEventKind.up) { ... return; }", S5). So it is ours (the paint holds the window's
thread for longer than a fast drag lasts) and the toolkit's (the release's position is dropped, where Android's
`SeekBar` sets its value on the release too: not read here, *not sourced*). Whether Android coalesced the moves away
or the backend dropped them is not shown. Emulator: whether a phone's paint is short enough not to show it is not
measured.

**Verdict, with its scope.** On one emulator, behaviour only: the drag on Android is usable in an all-Rust app once
the app keeps the slider from the system's back gesture (15 lines of Java); a fast flick lands short while each frame's
paint holds the window's thread. **What follows** (the rule of the same day): the fast drag's fix is a row of its own,
appended with its review: paint off the window's thread (the painter's work handed back to it as an image) and the
slider's value taken from the release, the simplest first, checked by these arms.

### Rerun on the merged tree (run 51851709187 at `8c9ca6a19`, 2026-12-25, measured, behaviour only)

The branch with `claude/rust-app-trial`'s later work merged in (its fitted visit, its corrected drag check) and the
drags moved after the trial's steps. Raw rows in [`rust-app/drag-run-51851709187/`](rust-app/drag-run-51851709187/android/),
same fixtures. **The trial's checks:** the `plain` visit passes every one, its drag included (within 3 of 28), and
`alter` and `deaf` catch what they should. **The arms:** where the slider is kept, 12 of 15 (`plain`) and 11 of 15
(`plain-three`) pass, and every failure is a swipe of 200 or 800 ms (6–38): the residual, as before. Under
three-button navigation with the slider open, 10 of 15, the same fast swipes. The `open` visit under gesture
navigation is not read: its arms ran before the window was upright again after the rotation (pointers up to 1 779 px),
so its starts are not the protocol's; the runner now waits for an upright layout before the arms. Its edge and thumb
arms still end at 67–281 px, as in the counted run.

### The drag, for the owner in plain words

On Android, dragging the slider failed because the system took it: on phones that navigate by gestures, a swipe that
starts near the screen's left edge means "go back", so Android took the finger away from our app after a few
millimetres. Android's own slider protects itself from this automatically; the Rust toolkit's slider does not, so our
app now tells Android "this strip is a slider, leave it alone", in 15 lines of Java. With that, a drag from anywhere on
the slider follows the finger to the end on the emulator, with gesture navigation and with the older three buttons. One
smaller problem is left and named: a very fast flick stops short, because the app spends about a seventh of a second
drawing each new image on the same thread that listens to the finger, and the toolkit's slider ignores where the finger
was lifted. That is a fix of our own, the next task. Nothing here was measured on a real phone, and no time from the
emulator is a phone's.

## The flick on Android (protocol pushed 2026-12-25, before the counted run)

**Decides** whether the all-Rust slider follows a flick. Outcomes, simplest first: (a) the release's position is enough:
the simplest fix stands and the paint stays on the window's thread; (b) the moves must reach the slider: the paint goes
off the window's thread; (c) neither: the backend's line that drops the moves is named, with its version, and what a
Slint app must do.

**The cause, read (S5; theory).** Slint's slider returns on the release without a value ("if (event.kind ==
PointerEventKind.up) { ... return; }"), though the core gives every item under the grab the release's position before
it (`handle_mouse_grab` runs `input_event_filter_before_children`, which sets `mouse-x`, for each item in the stack).
So a drag whose moves are not delivered ends where its last delivered move was.

**Fix (a), in `ui/app.slint`:** a `TouchArea` over Slint's slider takes the press, each move and the release, and puts
the thumb's centre under the finger (fluent's thumb is 20 px); Slint's slider only draws. It removes the slider's own
relative arithmetic (`pressed-value` plus the move since the press) from the path a touch takes, and the dependence on
the moves arriving at all. **Arm (b), in `src/lib.rs`:** the painter on a thread of its own, one job at a time, the
image handed back to the window at its next tick (`Paint::Aside`); the visit's `aside`. It removes the paint's 109–292 ms
from the window's thread.

**Desk check (2026-12-25, theory checked, not the product's run):** the `.slint` file compiled for Slint's test
platform, and events sent to it: a press at 2 % of the track, one move to 10 %, the release at 75 % (55 frames) ends at
42 with the fix and at 4.6 with Slint's slider alone.

**Visits** (`android/run.sh`): the drag's four (`open`, `plain-three`, `plain`, `open-three`, seeds 1225–1228), each
with the fix, and two more under gesture navigation with the slider kept: `undone` (`{"slintSlider": true}`, the fix
undone, seed 1229) and `aside` (the fix undone and the paint off the thread, seed 1230). In each, the drag's 15 arms as
written. **Predictions.** With the fix, every arm within 42 ± 3 where the slider is kept (`plain`, `plain-three`) and
under three-button navigation with it open (`open-three`); in `open`, the edge and thumb arms still lost to the back
gesture. `undone` fails some 200 and 800 ms swipes, as the drag's runs did; refuted if it passes all 15 (then the
runs' failures were not this cause). `aside` passes all 15 if the paint alone holds the moves back (outcome (b) would
also fix it); fails the fast swipes if the moves are dropped elsewhere. The trial's checks, the drag within 3 of 28
included, hold in `plain`. **Pass:** `lab/rust-app/arms.py` (the last `moved` index of each arm, 42 ± 3), and
`verdict.mjs` for the trial's checks. **Fixtures:** the drag's (`dbts_a1`, 56 frames; one API 36 x86_64 emulator,
SwiftShader, on a GitHub Linux runner; injected input). Behaviour only; no time here is a phone's.

### The flick's results (run 51860913110 at `e31e61d31`, 2026-12-25, measured, behaviour only)

Protocol pushed first at `9d22b372b`. Raw rows, each arm's order and the exclusion region per visit in
[`rust-app/flick-run-51860913110/`](rust-app/flick-run-51860913110/android/) (`arms.txt` is `arms.py`'s table by arm).
Fixtures: `dbts_a1`, 56 frames; one API 36 x86_64 emulator (Android 16, SwiftShader) on a GitHub Linux runner; injected
input, not a finger. Pass: the arm's last `moved` index within 42 ± 3.

| visit (navigation, slider, touch, paint) | arms within 42 ± 3 | the arms that miss |
|---|---|---|
| `plain` (gesture, kept, the fix) | **15 of 15** | none |
| `plain-three` (three-button, kept, the fix) | **15 of 15** | none |
| `open-three` (three-button, left open, the fix) | **15 of 15** | none |
| `undone` (gesture, kept, Slint's slider alone) | 12 of 15 | swipes of 200 ms from the edge (8) and the track (15); from the thumb over 800 ms (38) |
| `aside` (as `undone`, the paint off the window's thread) | 14 of 15 | the 200 ms swipe from the edge (38) |
| `open` (gesture, left open, the fix) | not read | the first arm's edge swipe went back: the app left the screen and the other 14 ran on the home screen (`open-drags-screen.png`) |

**1. The release's position is enough (outcome a).** With the fix, every arm passes where the slider is kept, and with
three-button navigation where it is not. Undone, the same app on the same emulator misses three fast swipes, as the drag's
runs did, so the arms catch the fix taken out. The trial's checks hold in `plain`, the drag included (28, within 3 of 28);
`alter` and `deaf` are caught; iOS's `plain` passes (its own events land at 0.6, within 3). Each paint still holds the
window's thread 108–362 ms in `plain` (153 paints); the slider no longer needs the moves that this holds back.

**2. The paint off the thread alone mostly works, but not entirely.** In `aside` the window's thread is free and the moves
reach Slint's slider: 14 of 15, and the one miss is a 200 ms swipe that ends 4 short. The prediction was all 15, so it is
refuted as stated: removing the paint from the thread is not enough for a 200 ms flick on this emulator (whether Android
merges the moves or the 30 ms tick lets them through late is not shown). That arm's code (`Paint::Aside`) stays in
`lab/rust-app/` as a visit's lever only; the app's default paints on the window's thread.

**3. `open` under gesture navigation:** the back gesture sent the app away in this run. In the drag's runs, the same first
arm only ended the touch. This visit is about the slider left open, the trial's mistake, and nothing is claimed from it.

**Verdict, with its scope.** On one emulator, behaviour only: the all-Rust slider follows a flick once the app takes the
release's position: a `TouchArea` over Slint's slider, 25 lines of `ui/app.slint`, the paint left where it is. It removes the slider's
relative arithmetic and its need for every move from the path a touch takes. Slint's own slider loses a fast flick to
any thread that is busy (S5: no value on the release). **No fix row follows:** the defect is closed by this change.
How long a phone's paint takes is not measured.

### The flick, for the owner in plain words

A quick flick of the slider used to stop short. While the app drew each new image, it could not listen to the finger,
and the toolkit's slider ignores the point where the finger is lifted. Our app now handles the touch on the slider
itself, and it puts the slider where the finger was let go. On the emulator every flick, fast or slow, now lands where
it should (45 of 45 tries across three setups), and putting the old slider back makes some flicks miss again. Moving the
drawing to a separate thread helped too, but less: one fast flick still missed, so we keep the simpler fix. This was a
phone emulator with simulated touches, not a real phone or a real finger.

## Sources (fetched 2026-12-25 UTC)

* S1: Slint, iOS platform guide, at tag `v1.19.1`:
  raw.githubusercontent.com/slint-ui/slint/v1.19.1/docs/astro/src/content/docs/guide/platforms/mobile/ios.mdx.
* S2: Slint's `slint::android` module, docs.rs/slint/latest/slint/android.
* S3: `i-slint-backend-android-activity` 1.19.1 from crates.io: `build.rs` and `java/SlintAndroidJavaHelper.java`.
* S4: `i-slint-backend-android-activity` 1.19.1 from crates.io: `androidwindowadapter.rs` (`process_inputs`, `MotionAction::Move`).
* S5: `i-slint-core` 1.19.1 and `i-slint-compiler` 1.19.1 from crates.io: `input.rs` (`TouchState::process_moved`),
  `items/input_items.rs` (`TouchArea`), `widgets/common/slider-base.slint`, `typeloader.rs` (the default style, "fluent").
* S6: Android Developers, "Gesture navigation" (developer.android.com/develop/ui/views/touch-and-input/gestures/gesturenav),
  §Conflicts with back gestures, fetched 2026-12-25.
