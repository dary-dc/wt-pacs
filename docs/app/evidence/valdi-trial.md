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
* **The planner's check, a second app** (*added 2026-12-26 21:40 UTC, before its first counted run*) (`apps/planner`, `modules/planner_check`), so a failure there leaves the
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

*None yet.*
