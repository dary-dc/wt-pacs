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
`macos-15`. Behaviour and order only. The emulator's Wi-Fi and cellular are both the emulator's own NAT to the runner,
so the change moves the address and the route, never the path's delay.

## Results

Not yet run.
