# Swift screens over our Rust core, against the Compose trial: does the recommendation stand?

*Protocol written 2026-12-25 by the session that builds and runs it, before any counted run, and pushed first (its
commit is cited in §Results). Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (behaviour on
a simulator only: no time from here is a phone's), **not found**.*

## The decision

`routes-by-channel.md` §3 item 2 (on `claude/app-docs-gather`) recommends, by reading alone, Swift screens over our
Rust core ahead of Compose Multiplatform for an iPhone with no web page. The Compose trial ran on the simulator
([`compose-app.md`](compose-app.md)); Swift never did. This trial runs the Swift arm the same way.

| outcome | leads to |
| --- | --- |
| Swift passes the same checks with no second binding and no compositor above our layer | the recommendation **stands** |
| Swift needs as many bindings or as many lines as Compose's iOS half | it **falls**: one shared screen code is then the better buy |
| the app cannot be built or booted | nothing learnt here; the recommendation stays *by reading alone* |

## The app, as built (`lab/swift-app/`)

* **The core as it is**: `lab/compose-app/core`, unchanged but for one line (`pub use gpu::attach_layer`, the call
  being in a private module), wrapped by `swift-app/core`'s eight `extern "C"` functions and the hand-written header
  `wtpacs.h`. No generated binding: the plain header carries every call, so none was needed. Calls carry indices and
  JSON text, never a frame, as in the Compose trial.
* **The screen**: SwiftUI, a black `ZStack` and one `UIViewRepresentable` whose `UIView`'s layer is a `CAMetalLayer`,
  960 × 960 device pixels, 300 below the top, zoom 1, no fit: the Compose trial's screen and no more.
* **The visit**: `Visit.kt`'s plain visit ported line for line to Swift (first frame, fill, jump, ten scroll steps), on
  one thread of its own that also takes the core's events; rows in the same shape. The idle and change visits are not
  ported: the Compose trial ran neither on iOS.
* **Build**: `build.sh` links with `swiftc`, no Xcode project, deployment target 15.1, and records the installed SDK
  in the binary (the cause `compose-app.md` §The iOS screen's cause found), signed ad hoc.
* **The runner's side is the Compose trial's**: `compose-app/serve.sh`, `compose-app/ios/run.sh` (now taking `BUNDLE=`
  and `PROCESS=`), `compose-app/verdict.mjs` unchanged.

## The run (`.github/workflows/swift-app.yml`)

On `dbts_a1` (56 HTJ2K frames, `scripts/demo-series.sh`), `series-server --raw-quic` on the runner, `127.0.0.1` from
the simulator, two plain visits per runtime on a new iPhone 16. The server is built at `0e00b66f4`, the commit the
Compose trial's last iOS run served from: this branch's `server/` does not build on macOS (`set_tcp_user_timeout` is
Linux-only and `lab/safari-session/macos_build.py` here does not swap it; *measured*, run 51795683682). Its fix, the
swap, is PR 798's, reviewed and not yet in `claude/release-v0`, so nothing new is to be done for it here.

* **Leg 1**: `macos-15`, Xcode 16.4, the iOS 18.6 runtime: the Compose trial's machine.
* **Leg 2**: `macos-26`, the newest Xcode, the first iOS 26 runtime and the newest iOS runtime installed.

On each leg both apps are built for their size, the Compose app with its pins unchanged: on leg 2 that build is the
toolkit-upgrade probe (a newer Xcode under the same Kotlin and Compose), its outcome recorded, not fatal. The generated
bindings (UniFFI's Swift, the Kotlin framework's header) are counted from the build.

Passes, per visit, as `verdict.mjs` reads them: first, jump and scroll paints equal to `paintReference` to the code
(`worst` 0) with their samples' XXH3 equal to the bundle's digests; fill 56 exact, 0 inexact; the screenshot's view
rectangle equal to the last paint. **The check's own check**: one visit's folder copied, one byte of `first.samples`
and then of `first.rgba` flipped; each copy must fail the verdict.

## Side by side (read from both trees and the runs)

Counted by one rule for both arms: `wc -l` of files written by hand, blank and comment lines included, the workflow
apart; generated files counted apart. For each: lines per phone and shared; bindings; threads a gesture crosses to the
paint; the layers between our picture and the screen; the app's size (bundle and stripped executable, Xcode 16.4);
what a toolkit's upgrade can break. Then the controls of today's viewer that neither trial has, with their lines in
`client/`.

## Predictions (theory, before any run)

| | prediction | refuted by |
| --- | --- | --- |
| P1 | every pass holds on every runtime, as for Compose (same core, same layer, same build fix) | any check not `worst` 0, or a fill short |
| P2 | one binding (the C header); Compose's iOS half needs two (UniFFI's Swift, Kotlin/Native's export) | a second binding needed |
| P3 | the Swift arm's iOS-only hand-written lines are fewer than Compose's iOS half plus its shared Kotlin | the count |
| P4 | the Swift app is smaller by about the Compose and Kotlin runtimes (theory: several MB of the stripped executable) | sizes within 10 % |
| P5 | the mutants each turn the verdict red | a mutant passing |

## Results

As declared above (protocol at `c7e4e3d60`, amended at `1862b16d8` and `79685f260` before any counted run), CI run
51797110249 at `734607e0e`, three jobs green; rows in
[`swift-app/run-51797110249-734607e0e/`](swift-app/run-51797110249-734607e0e/) (each runtime's `verdict.jsonl`,
the visits' `plain.json`, `sums.txt` of the kept paints and samples, `sizes.txt`, `generated.txt`, `toolchain.txt`,
`mutants.txt`; the paints, samples and screenshots stayed in the run's artifact).

| | leg 1: `macos-15` 15.8.3, Xcode 16.4, simulator SDK 18.5 | leg 2: `macos-26` 26.7.3, Xcode 26.6, SDK 26.5 |
| --- | --- | --- |
| runtimes | iOS 18.6 | iOS 26.2 (the first 26 installed), iOS 26.5 (the newest) |
| visits passing (*measured*) | 2 of 2 | 4 of 4 (2 per runtime) |
| first, jump, scroll | each `worst` 0, samples equal to the digests | the same, both runtimes |
| fill | 56 exact, 0 inexact | the same |
| the screen | 0 bytes differ, view 960 × 960 at (0, 300), screen 393 × 852 points | the same, both runtimes |
| surface | `CAMetalLayer`, the simulator's GPU (Metal), `Bgra8Unorm`, readable (`kept`: surface) | the same |
| the mutants | a sample's byte flipped: exit 1 ("samples differ from the frame's digest"); a paint's byte: exit 1 (`worst` 1) | the same |

**The paints are the Compose trial's bytes** (*measured*): the twelve hashes of `sums.txt` on iOS 18.6 equal, line for
line, those of the Compose trial's run 51312043180 (same series, same core, same server commit), and leg 2's equal leg
1's. The core paints the same picture whichever toolkit holds the layer.

**P1 holds; P5 holds.** No time is quoted: the fill's wall time is in the rows, a simulator's, and not a phone's.

### Rerun with the sizes in bytes (2026-12-25)

Run 51797110249's size step read `stat -f %z` under GNU's `stat`, which printed the file system, so its bytes were
lost (its `du` figures stand). Fixed to `wc -c` at `c0bb1464c`, nothing else changed; CI run 51801297363, three jobs
green, rows in [`swift-app/run-51801297363-c0bb1464c/`](swift-app/run-51801297363-c0bb1464c/): again 6 of 6 visits
pass, the same twelve hashes on each runtime, both mutants red, the Compose app built on both legs.

### Side by side

**Bindings (P2 holds, *measured*).** Swift: one, `wtpacs.h` (13 lines) over eight `extern "C"` functions (79 lines of
Rust), both by hand; nothing generated. Compose on iOS: two, each generated at every build: UniFFI's Swift (812 lines
of Swift, a 615-line C header, a module map) and Kotlin/Native's export of the Kotlin to Swift (a 331-line
Objective-C header), with a Swift class (12 lines) implementing the Kotlin interface over the first.

**Lines written by hand** (*measured*, `wc -l` at `734607e0e`, the rule above; the runner's scripts and the workflows
apart):

| | Swift arm | Compose arm |
| --- | --- | --- |
| shared by both phones | the Rust core, 448 (`lib.rs` 277, `gpu.rs` 124, `display.rs` 47), the same files | the same 448; common Kotlin 231 (`App.kt` 58, `Visit.kt` 173); Gradle 82; UniFFI's runner 15 |
| iOS only | 395: Swift 243 (`Screen.swift` 101, `Visit.swift` 112, `Core.swift` 30), the C layer 104 (`lib.rs` 79, `wtpacs.h` 13, `Cargo.toml` 12), `Info.plist` 26, `build.sh` 22 | 195: `MainViewController.kt` 34, `App.swift` 100, `Info.plist` 26, `build.sh` 35 |
| Android only | not built here: N-pl's Android half is the Compose arm's Android with its Kotlin no longer shared | 152: `MainActivity.kt` 98, `android.rs` 41, the manifest 13 |

So (*derived*): to run on the iPhone, the Swift arm needs 395 lines of its own; the Compose arm needs 195 of its own
plus the 328 Kotlin and Gradle lines it shares with Android (523). To add the iPhone to an Android app, the Swift arm
writes 395, the Compose arm 195: the screen and the visit are written twice (Swift 243 against Kotlin 231), and
`Visit.swift` holds only the plain visit where `Visit.kt` holds the idle and change visits too, so the screen code is
about the same size in both languages. With one screen, the second copy is small; its price grows with the screens
(the list below).

**Threads a gesture crosses to the paint** (*derived*, from the trees; no gesture in either trial, whose visits call
from a thread of their own): in both, UIKit delivers a touch on the main thread and the core's `paint` runs on the
thread that calls it (`gpu::draw` under a lock), so a handler calling `paint` crosses no thread in either. What
differs is the call: Swift → C, which is Rust (one boundary between languages); Kotlin → its Objective-C export →
Swift → UniFFI's C (two).

**Layers between our picture and the screen** (*derived*): Swift: the `CAMetalLayer` in its `UIView`, in SwiftUI's
host for a `UIViewRepresentable`, in the window, composited by Core Animation; SwiftUI's black is a layer of its own,
not a second renderer. Compose: the same `CAMetalLayer` in its `UIView`, in Compose's `UIKitView` container, beside
Compose's own Metal canvas, on which Skia draws the rest of the screen (*theory*: the second compositor
`routes-by-channel.md` names, not inspected in either run). Neither trial measures what that costs: both screens equal the paint to the byte.

**The app's size (P4 holds)** (*measured*, Xcode 16.4 / 26.6, simulator builds, the same core and decoders): the
Swift app's bundle 8 260 / 8 220 KiB, its executable 8 449 488 / 8 405 728 bytes, stripped of local symbols 6 787 040 /
6 737 712; the Compose app's 37 076 / 36 860 KiB, 37 954 176 / 37 735 232, stripped 30 033 696 / 29 813 040. Each
bundle holds its executable, `Info.plist` and signature only, so the difference, about 23 MB stripped, is in the
executable: the Kotlin/Native runtime, Compose and Skia (*theory* for that split). A simulator build is not a store build: neither is thinned or
bitcode-free here.

**What a toolkit's upgrade can break** (*measured* for one upgrade, *derived* for the rest): the Compose app, its pins
unchanged (Kotlin 2.2.21, Compose Multiplatform 1.9.3, UniFFI 0.33.0), built with Xcode 26.6 against SDK 26.5 as it
did with 16.4, and the Swift app likewise; that is one upgrade, not every one. What can break, by reading the trees:
Swift: Xcode and the SDK, which both arms take; the C header is ours and changes only when the core's calls do.
Compose: the same, plus Kotlin/Native's support of each Xcode, the Compose and Kotlin pins moving together, Gradle and
the Android plugin, and UniFFI's generated Swift matching the `uniffi` crate's exact version (`=0.33.0`).

**The controls of today's viewer that neither trial has** (*derived*, `wc -l` at `734607e0e` of `client/viewer/`;
`viewer.js` ranges by line): the price of every screen again, written once more in Swift (or once in Compose for both
phones):

| control | where | lines |
| --- | --- | --- |
| the slice slider | `slider.js` | 14 |
| cine, play and pause | `viewer.js` 140–146 | 7 |
| zoom, rotate, flip, invert, reset | `viewer.js` 148–163 | 16 |
| keyboard shortcuts | `viewer.js` 156–175 | 20 |
| wheel: slices, zoom | `viewer.js` 176–180 | 5 |
| mouse or pen: window and level, pan | `viewer.js` 182–202 | 21 |
| touch: one finger slices or window and level, two pinch and pan; the finger switch | `touch.js`, `viewer.js` 203–210 | 103 + 8 |
| lossless on request (the exact series beside the optimal one) | `pair.js`, `viewer.js` 120–124, 337–383 | 62 + 52 |
| the status line, quality mark, overlay, the bar's tap-to-show | `screen.js`, `viewer.js` 428–467 | 80 + 40 |
| full screen | `fullscreen.js` | 18 |
| the series list | `list.js`, `list.html` | 139 + 43 |
| telemetry: the report, its switch, the one-time ask | `telemetry.js`, `viewer.js` 212–265, `index.html`'s ask | 158 + 54 |
| the room each panel takes on resize | `viewer.js` 468–484 | 17 |

About 860 lines of JavaScript and HTML in all (*derived*), the plan (`controller.js`, `store.js`) apart, which the
trials take from Rust instead. Not counted: `strip.js` (105, a lab view behind `?strip=1`), the dial-link and the
page's lab parameters. A port is not line for line, so this is the size of the list, not of the Swift.

### Verdict, scoped

One demo series (`dbts_a1`, 56 HTJ2K frames), plain visits only, three simulator runtimes on GitHub's
runners, behaviour only: **the recommendation stands on what it was read for.** Swift reaches every check the
Compose trial reached, with the same bytes on the screen, through one binding written by hand and no generated code,
and no toolkit renderer beside our layer; the app is under a quarter of the Compose app's size. **What it costs is the
screens written twice**: for this one screen, 243 lines of Swift beside 231 of Kotlin, and 395 lines for the iPhone
against Compose's 195; for the viewer, the list above. Not shown: a phone's time or memory, an iPhone, the Android
half of the Swift route, a gesture, the change and idle visits on iOS.

## For the owner, in plain words

The iPhone app was built a second way: the screen written in Swift, Apple's own language, over the same Rust core that
fetches, decodes and paints the images. It passed every check the Compose version passed, on iOS 18.6, 26.2 and 26.5
simulators, and put exactly the same pixels on the screen. It needs one small hand-written bridge where Compose needs
two generated ones, and it is about 8 MB where the Compose app is about 38 MB. The price is that every screen is
written twice, once for Android and once for the iPhone; with one screen that is little, and today's viewer has about
thirteen controls to write again. Whether one shared screen code is worth a heavier app and two generated bridges is
your call; nothing here measured a real phone.
