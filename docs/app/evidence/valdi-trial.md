# Does our painter hold in a Valdi screen, with our Rust behind it?

*Protocol written 2026-12-26 by the session that builds and runs it, before any counted run, and pushed first (its
commit is cited in §Results). Labels as in `CLAUDE.md`: **source** (a file and line at a named commit), **theory**,
**derived**, **measured** (behaviour on an emulator or a simulator only: no time from here is a phone's).*

## The decision

Whether Valdi stays beside React Native and Compose as a way to write the screens once, with no web page and our Rust
holding the connection (route C). [`routes-wide-search.md`](routes-wide-search.md) §7 read Valdi's source and left it
standing "to a trial of behaviour"; this runs the smallest trial it specifies.

| outcome, per system | leads to |
| --- | --- |
| every check holds | Valdi stays beside React Native and Compose as far as behaviour goes; what is left is a phone's time, memory and the screens |
| a check fails | that part is what Valdi costs there: its cause named; a fix where the cause is ours |
| the app does not build in CI within the row | nothing learnt on that system past what stopped it, which is itself the build's cost |

## The app, as built (`lab/valdi-app/`)

* **Valdi at `2b02652b8`** (main, 2026-12-25, the commit §7 read), its CLI `@snap/valdi` 1.3.0 (the version main's
  `npm_modules/cli/package.json` names). Not the `1.0.0` tag §7's trial names: `valdi_rust_module`, which item 3 of §7
  cites, is not in `1.0.0` (*source*: `git grep valdi_rust_module 1.0.0` finds nothing; it arrives with `d40f9484`,
  2026-12-09, which is not an ancestor of the tag of 2026-11-30). The project is what `valdi bootstrap -t ui_application` wrote, unchanged
  but for its one module, `modules/valdi_trial`.
* **One screen in Valdi's TypeScript** (`src/App.tsx`): a Remove/Add button, a Rotate button, a slider (a `<view>`
  whose `onTouch` maps x to one of 32 slices), and a `<custom-view>` 300 × 300 points carrying `slice` and `landscape`
  as attributes.
* **The custom view, per phone.** iOS: `SCValdiTrialView`, a `UIView` whose `+layerClass` is `CAMetalLayer`, not
  recyclable (`willEnqueueIntoValdiPool` NO), attaching its layer on its first layout in a window and detaching when it
  leaves the window. Android: `PainterView`, a `SurfaceView` implementing `ValdiTouchTarget` under Valdi's default
  backend, attaching on `surfaceChanged`, detaching on `surfaceDestroyed`. Attributes reach them through Valdi's
  binders (`bindAttributes:` and an `AttributesBinder`). Rotation is asked by the app (`requestGeometryUpdate…` on iOS,
  `requestedOrientation` on Android), since Valdi's Android manifest fixes portrait
  (*source*: `bzl/valdi/app_templates/AndroidDebugAppManifest.xml.tpl:24`).
* **Our Rust, built by Cargo** (`lab/valdi-app/core`): `native-client`'s painter (`client/native/src/paint.rs` on wgpu
  30.0.1, its WGSL shader, the series as 12-bit samples in an `R16Uint` texture) on a thread of its own named
  `painter`, which owns the surface; the views send it commands and notes over a channel. Built as a static library
  for each phone and handed to Bazel as a prebuilt `cc_import`. On Android it is linked into Valdi's `libvaldi.so`,
  whose export list keeps `Java_com_*` and drops the rest (*source*: `src/platform-projects/android/android_exports.lst`),
  so the Kotlin package is `com.wtpacs.valditrial`.
* **The series**: 32 slices of 256 × 256, sample `(16 x + y + 128 slice) mod 4096`, MONOCHROME2, window 2048/4096
  linear, zoom 1 with no fit; the same formula in `verdict.mjs`.
* **Rows**: every view event, attribute, touch and paint is a JSON row in the app's files (`trial/rows.jsonl`) with the
  thread it ran on; the first paint of each slice on each surface, up to 12, is read back (the presented texture when
  the surface allows `COPY_SRC`, else the same paint offscreen; the row says which).
* **The planner's check, a second app** (*added at `e14b8a8a3`, 2026-12-26 21:31:40 UTC, 14 s after run 52011607670 was asked; no run had returned the planner's line before it: that run and 52000521707 both failed to build the planner's app*) (`apps/planner`, `modules/planner_check`), so a failure there leaves the
  painter's app standing: at its creation the screen calls `want(16, 32)` in a Valdi Rust module (`modules/planner`,
  `valdi_rust_module`, the want order of `client/native/src/view.rs` written again in 8 lines, since Bazel's
  `rules_rust` does not build our Cargo crates), then fills `client/view/store.js`, made CommonJS by `commonjs.sh`, with
  a budget of 4 frames around 16, and logs both. Passes when the line reads `Rust want 16,17,15,18,14,19` and the store
  holds `15,16,17,18`, as Node gives on the same file.

## The visit, per system

On GitHub's runners (`.github/workflows/valdi-app.yml`): an x86_64 Android 16 emulator (API 36, Google APIs, SwiftShader)
on `ubuntu-24.04`; the newest iOS simulator on `macos-26` with Xcode 26.5. Touches by `adb shell input` and by `idb ui`
(one finger: neither injects two pointers, so a pinch is not driven; a one-finger drag on the painter stands for the
route a pinch's touches take).

1. **Launch**: the view attaches and paints slice 0.
2. **Slider**: one drag across it, 1.5 s.
3. **Painter touch**: one drag on the painter.
4. **Leave**: Remove; **return**: Add.
5. **Rotation**: Rotate, then Rotate back.

Screenshots after each step. `verdict.mjs` reads the rows and prints one JSON row per check.

## Checks and predictions (theory, before any run)

| check | passes when | prediction |
| --- | --- | --- |
| read-back exact | every kept paint equals `client/paint/reference.js`'s `paintReference` on the same slice and size, `count` 0 | holds: the painter and shader are the native client's, exact elsewhere on wgpu |
| a drag moves the slice | the drag applies more than one `slice` and paints more than one slice, the last near 31 | holds (§7 item 2: attributes reach the view on the main thread) |
| the painter's touch | `touch` rows on the main thread, none through Valdi's recognisers or the slider | holds on both (§7 item 2: UIKit's hit test on iOS; `ValdiTouchTarget` on Android) |
| leave and return | Remove: the view leaves its window and the surface is dropped (`detached`, had surface); Add: a new view, attached and painted | holds; the view is not recycled (§7 item 1) |
| rotation | a paint follows each orientation asked, no `attach failed` or `paint failed` | holds; Android recreates the activity, so a new view (*theory*: no `configChanges` in the manifest) |
| the screen | the screenshot after Add, at the painter's rectangle, equals the kept paint | holds where the compositor shows the surface unscaled |
| threads | a slider touch: Valdi's JavaScript thread, then main (the attribute), then `painter`; a painter touch: main, then `painter` | as §7 item 2; the JavaScript hop is read from the order of rows, not from a thread name |

Refuted, each as §7 names it: a surface lost on re-layout or black after a rotation; a touch on the painter that
reaches Valdi's recognisers or the slider first.

**What its build asks of ours** is part of the answer: the lines we write and keep beside the ones `valdi bootstrap`
writes, and the minutes of a cold build in CI, from the step times (`out/build.txt`).

## Fixtures and limits

One emulator image and one simulator, GitHub's runners, behaviour only: no time is a phone's. A synthetic series, not a
decoded study. One finger only. Valdi's main at one commit, not a release.

## Results

Protocol pushed at `e5a6bd1b4`, before its first counted run; the planner's check added at `e14b8a8a3`, before any run returned its line (§The app, as built).
Behaviour only; fixtures as §Fixtures. Raw rows: [`valdi-trial/`](valdi-trial/), one folder a run.

### The build (measured, GitHub's runners, cold: no Bazel cache but the downloads)

| run, commit | Android (`ubuntu-24.04`) | iOS (`macos-26`) |
| --- | --- | --- |
| 51991437182, `98876815c` | the painter's app built: Bazel 3 080 s, Cargo 91 s | built: Bazel 3 834 s, Cargo 157 s, output base 11 GB |
| 52000521707, `93b602313` | neither app: two `valdi_application` in one package generate the same `StartActivity.kt` | the painter's built (4 214 s); the second app not (same clash on `main_ios.m`, `Info.plist`) |
| 52011607670, `375074328` | the painter's app built: 3 240 s, Cargo 88 s, output base 26 GB | built: 3 163 s, Cargo 105 s, 12 GB |
| 52019318288, `04aac7b23` | both apps built: 3 888 s, Cargo 92 s, 26 GB | both built: 2 655 s, Cargo 131 s, 12 GB |
| 52027598062, `d989263b8` | both built: 5 184 s, Cargo 115 s, 26 GB | both built: 3 873 s, Cargo 154 s, 12 GB |
| 52056553054, `2fbb40bb4` | both built: 3 906 s, Cargo 92 s, 26 GB | both built: 3 692 s, Cargo 134 s, 12 GB |

**What the build asks of ours** (*measured* by `wc -l` at the last run's tree): 1 496 lines we wrote and keep (the
screen's TypeScript 92, Kotlin 133, Objective-C 172, Bazel 128, the Rust core 377, the Rust module 23, the planner's
check 53, the visits, verdict and workflow 518) beside 10 500 that `valdi bootstrap` wrote (mostly Maven lock files). Bazel 8.2.1 and its Android
SDK, NDK and Maven graph are Valdi's, fetched by Bazel; our Cargo crate goes in as a prebuilt static library, one
`cc_import` a phone. Three things Valdi's build imposed that our code had to meet (*measured*, each a failed run or
step): our JNI symbols must match its export list (`Java_com_*`); one application per Bazel package; and our planner's
JavaScript cannot go in as it is (below). A cold build is 44 to 86 minutes on either runner (one app or two); the container this was
written in could not finish one locally (its disk allowance ran out past 55 GB of Bazel output and sandbox copies).

### The painter's app, run 52011607670 (*measured*, behaviour only)

| check | Android 16 emulator, SwiftShader Vulkan | iOS 26.5 simulator, iPhone 17 Pro, Metal |
| --- | --- | --- |
| read-back exact | 12 of 12 paints equal `paintReference`, `count` 0, read from the presented surface (`Rgba8Unorm`, 788 × 788) | 2 of 2, `count` 0, from the presented surface (`Bgra8Unorm`, 900 × 900) |
| a drag moves the slice | one drag: 29 `slice` attributes applied, 27 slices painted, the last 31 | not driven: the first accessibility dump came back empty, so the drag had no coordinates (fixed for the next run) |
| the painter's touch | 10 `touch` rows, all on the main thread; no TypeScript row during the drag | 2 rows (began, ended), on the main thread |
| leave and return | Remove: surface destroyed, `detached` with a surface, view out of window; Add: a new view, attached, painted; no failure | the same, and the removed view freed (`dealloc`) |
| rotation | asked twice; nothing rotated (screenshots stay 1080 × 2400): the request found no `Activity`, the row of the next run names the context | asked once: the window turned landscape, the view laid out again at the same size and painted; the second tap missed |
| the screen | not compared: the 12 kept paints were spent before Add (fixed: counted per surface) | not compared: the placement read was the landscape one (fixed) |

**Threads** (*measured*, from the rows and the log's thread ids): a slider touch reaches Valdi's JavaScript thread
(Android: every `[JS] valdi-trial: slider` line on tid 3018, the app's main thread 2974), the attribute is then applied
on the main thread, and the paint runs on `painter`: two hops before our code, one after. A touch on the painter:
main, then `painter`; no JavaScript on the way. Surfaces are made and dropped on `painter` only.

### The planner's check

Run 52011607670: neither phone built it. Valdi's compiler minifies JavaScript and its parser refuses `client/view/store.js`:
first "Unexpected character '#'" (the private members), then, with those renamed, "Unexpected token: punc (.)" (`?.`;
the file also has `??`). So §7 item 4's "load as JavaScript once their module syntax is CommonJS" is **refuted** for
this file (*measured*): it needs lowering to ES2019 as well. `commonjs.sh` now runs esbuild 0.28.2
(`--format=cjs --target=es2019`), and the result keeps 15, 16, 17, 18 under Node as the source does.

Run 52019318288 (*measured*): **passes on both phones.** Android's log, from the JavaScript thread: "valdi-trial: Rust
want 16,17,15,18,14,19; the JavaScript store holds 15,16,17,18"; the iOS screen shows the same line
([`planner.png`](valdi-trial/run-52019318288-04aac7b23/ios/planner.png); the simulator's log stream did not catch the
line, the screen did). A call from TypeScript reached a Rust function through `valdi_rust_module` on QuickJS and on
JavaScriptCore, and our store ran once lowered.

### The painter's app, run 52019318288 (*measured*)

iOS, every check: 13 of 13 read-backs exact (`count` 0, from the surface); one drag on the slider applied 32 `slice`
attributes and painted 30 slices, the last 31; the painter's touch on the main thread; Remove and Add as before, the old
view freed; rotation to landscape laid the view out again and painted; **the screen after Add, at the painter's
rectangle, equals the kept paint of slice 31 byte for byte** (`count` 0, 900 × 900 of a 1206 × 2622 screenshot). The
tap meant to rotate back missed (idb's points after the turn), so one rotation, not two, is shown. Android: the
emulator raised its own "System UI isn't responding" dialog over the app at launch and the visit found nothing to
touch ([`1-launched.png`](valdi-trial/run-52019318288-04aac7b23/android/1-launched.png)); the first paint was exact.

### Run 52027598062 (*measured*)

Every check of both phones but rotation on Android, in one run:

| check | Android | iOS |
| --- | --- | --- |
| read-back exact | 13 of 13, `count` 0 | 13 of 13, `count` 0 |
| a drag moves the slice | 33 applied, 31 slices painted, last 31 | 20 applied, 18 painted, last 31 |
| the painter's touch | 6 rows, main thread | 2 rows, main thread |
| leave and return | surface dropped and remade, a new view; no failure | the same, the old view freed |
| the screen after Add | equals the kept paint of slice 31, `count` 0 (788 × 788 of 1080 × 2400) | equals it, `count` 0 (900 × 900 of 1206 × 2622) |
| rotation | **not done: Valdi made the view with the `Application` as its context** (`"context":"android.app.Application"`, no `Activity` reachable), so the view cannot ask the activity to turn | landscape asked, laid out and painted again; the tap back missed |
| the planner's check | the line, on the JavaScript thread | the line, on screen |

Android's rotation is therefore not shown: what a `<custom-view>` made by class name gets is the application, not the
activity (*measured*). A view that needs its activity (orientation, a dialog, the activity's theme) has to be made by a
`viewFactory` the host builds (*theory*, from `native-customviews.md`, its first example; no run made one); nothing in our
product code is affected, so no fix row: it is a cost of Valdi's Android integration to weigh if it is chosen.

### Run 52056553054, the planner's check read from the app's files (*measured*)

In runs 52019318288 and 52027598062 the iOS job ended red at its own step "The planner's check": the step grepped the
simulator's log stream, which never caught the line, while the screen showed it. The planner's app now also writes its
line to `Documents/planner.txt` through the Rust module, and `ios/planner.sh` reads it with `simctl get_app_container`.
This run is green on both jobs: iOS's file reads "Rust want 16,17,15,18,14,19; the JavaScript store holds
15,16,17,18" ([`planner.txt`](valdi-trial/run-52056553054-2fbb40bb4/ios/planner.txt)); Android's log has the same
line, and "not kept: Error: environment variable not found" (no `HOME` there; its check reads the log, as before).
The painter's app, same run: 13 of 13 read-backs exact on each phone, the slider (Android 28 applied, 26 slices; iOS
32, 30), the painter's touch on main, leave and return, the screen after Add equal to the kept paint (`count` 0) on
both. iOS's rotation was refused this time ("BSActionErrorDomain error 2", the view stayed 900 × 900), where
52011607670, 52019318288 and 52027598062 turned; one refusal in four runs, cause not read.
## Verdict (*derived*, scope: one emulator and one simulator, behaviour only, Valdi main at one commit)

**Valdi stays beside React Native and Compose** as a way to write the screens once with our Rust holding the work: our
painter draws exact on both phones inside a `<custom-view>`, a TypeScript slider moves it, a touch on it reaches our
view on the main thread without passing through script, its surface is dropped and remade with its element, the
screen shows exactly what was painted, and a TypeScript call reaches Rust through Valdi's own binding. Rotation is shown
on iOS only: on Android Valdi hands a view made by class name the application, not the activity. What it costs is its build: Bazel, about an hour cold on a CI
runner and more disk than this container has, our Cargo crate kept beside it as a prebuilt library, JNI names fitted to
its export list, and our planner's JavaScript lowered to ES2019 before Valdi takes it. Nothing here is a phone's time
or memory.

## For the owner, in plain words

We built the smallest Valdi app that holds our viewer's picture: one screen written in Valdi's TypeScript with a slider
and two buttons, and in it the same GPU painter the native client uses, drawing into the phone's own surface. It ran
on an Android emulator and an iPhone simulator on GitHub's machines. On both, the picture our painter drew was exactly
the reference picture, pixel for pixel; dragging the slider changed the slice; touching the picture went straight to
our code; removing and re-adding the picture worked cleanly; and the picture on screen matched what we painted byte for
byte. Turning the phone worked on the iPhone simulator; on Android our view could not ask for it, because Valdi gives a
view like ours the app rather than its screen, which a different way of creating the view should fix (*theory*: not tried). A call from Valdi's TypeScript into a small Rust function worked on both, and our existing frame-store
JavaScript ran inside Valdi once it was converted to an older JavaScript dialect, because Valdi's build tool rejects
the newer syntax we use.

So Valdi does what it promised for our case. The price is in the build: Valdi uses Bazel, a first build takes about an hour
on a CI machine, and our Rust has to be built separately and handed to it. That is a real cost to keep,
and it is the main thing to weigh against React Native and Compose. No phone timings or memory were measured: this
was about whether it works, not how fast.
