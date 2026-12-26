# Our page and our transport inside a Flutter app: what Flutter is around them, and does it carry route A?

*Theory pushed 2026-12-26 by one session before the build and before any counted run; the trial's results are added
below it as they land. Labels as in [`../README.md`](../README.md): **source** (quoted from the page named), **read**
(code read at a version), **measured** (a run, its fixture named), **derived**, **theory**. An emulator or a simulator
shows behaviour and order only: no time from one is a phone's.*

## The decision

Route A ([`../README.md`](../README.md) §A) keeps the release's page whole in the system's web view and moves only the
network into our Rust, in the app's own process. Its plain form is a Kotlin app and a Swift app
([`page-whole-android.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-android/docs/app/evidence/page-whole-android.md),
[`page-whole-iphone.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-iphone/docs/app/evidence/page-whole-iphone.md)).
This page asks whether A can be built in Flutter instead, and what Flutter then adds or takes away.

| outcome | leads to |
| --- | --- |
| the Flutter app does every visit the plain shell does, frames exact, the QUIC client in the app's process | Flutter is *viable* for A; whether to choose it rests on what it brings beside the page (§5), not on the page |
| it does on one system only | *viable if* on that system; the other's obstacle named at its source |
| it does not | the step that failed, and whether Flutter or our code is the cause |

## 1. What Flutter is, in plain words

**Source**, Flutter's architectural overview (docs.flutter.dev, "reflects Flutter 3.50", read 2026-12-26):

* A Flutter app is an ordinary app to the system: "Flutter applications are packaged in the same way as any other
  native application. A platform-specific embedder provides an entrypoint; coordinates with the underlying operating
  system for access to services like rendering surfaces, accessibility, and input; and manages the message event loop.
  The embedder is written in a language that is appropriate for the platform: currently Java and C++ for Android,
  Swift and Objective-C/Objective-C++ for iOS".
* Its own screens are drawn by its engine, not by the system's buttons: "The engine is responsible for rasterizing
  composited scenes whenever a new frame needs to be painted. It provides the low-level implementation of Flutter's core
  API, including graphics text layout, file and network I/O, a Dart runtime, and compile toolchain."
* **Threads.** "As of Flutter 3.29, the UI and platform threads are merged on iOS and Android. Specifically, the UI
  thread is removed and the Dart code runs on the native platform thread." The *platform thread* is the system's main
  thread (Android's, below). So the app's Dart code, the web view's calls from the app, and on iOS every
  `WKURLSchemeHandler` answer share one thread. The engine draws on its own raster thread.
* **A system view inside Flutter** is a *platform view*: "Flutter solves this by introducing platform view widgets
  (AndroidView and UiKitView) that let you embed this kind of content on each platform." A web view is such a view.
  On iOS: "iOS only uses Hybrid composition, which means that the native UIView is appended to the view hierarchy"
  (*Hosting native iOS views*). On Android, the default is the *texture layer*: "Platform View -> Renders to texture ->
  Uploads to Impeller -> Impeller composites Flutter content and Platform View content", "Default behavior or standard
  AndroidView" (*Hosting native Android views*); the other mode, hybrid composition, "Causes thread merging of raster &
  platform, which degrades Flutter FPS".
* **Calling native code** is done two ways: a *platform channel* (a message to Kotlin or Swift, answered later) or
  `dart:ffi`, a direct call into a C function: on iOS "Use static linking", "Symbols from a statically linked library
  can be loaded using DynamicLibrary.executable or DynamicLibrary.process" (*Binding to native iOS code using
  dart:ffi*). Flutter's lab app of the rewrite route already calls our Rust this way
  ([`flutter-app.md`](../../native/evidence/flutter-app.md)).

**Theory**, the processes once our page is in: the app's process holds Flutter's engine and Dart, the Kotlin or Swift
embedder, and our Rust relay with its QUIC socket; the web view's page runs where the plain shell's runs (Android's
WebView renderer process, iOS's WebKit web content process). Flutter adds a Dart runtime and its engine to the app's
process and changes nothing in the web view's.

```
 app process ─ main thread: Flutter's embedder, Dart, the web view's calls, (iOS) the scheme's answers
             ├ raster thread: Flutter's engine drawing its screens and, on Android, the web view's texture
             └ our relay's threads: QUIC to the server, a loopback WebSocket to the page
 web view's processes ─ our page whole: its asks, decoders, paint (as in the plain shell)
```

## 2. Which web view, and how much of it our code reaches

`webview_flutter` 4.14.1 (pub.dev, read from its archive 2026-12-26): "On iOS the WebView widget is backed by a
WKWebView." "On Android the WebView widget is backed by a WebView." Its platform classes, read in
`webview_flutter_android` 4.14.1 and `webview_flutter_wkwebview` 3.27.2:

| what A's plain shell uses | `webview_flutter_android` | `webview_flutter_wkwebview` |
| --- | --- | --- |
| a page server of our own on the loopback, keyed by a cookie (Android's link today) | *yes*: the page is any URL; its `CookieManager` sets the cookie (*read*: `CookieManagerProxyApi.java`) | — |
| the app's scheme (`WKURLSchemeHandler`, iOS's link today) | — | **no**: the plugin's `WKWebViewConfiguration` offers user content controller, data store, preferences, inline media, app-bound domains and media types (*read*: `pigeons/web_kit.dart`); no scheme handler, and none appears anywhere in the package's Dart or Swift (*read*: a search of the archive) |
| answering a request in the app (`shouldInterceptRequest`) | **no**: the word appears only in a doc comment of `WebResourceRequest` (*read*: `pigeons/android_webkit.dart`) | — |
| the cross-origin-isolation allowlist (`androidx.webkit` profile) | no Dart API (*read*: no `allowlist`, `Profile` in its pigeon file) | — |
| the native view itself, from Kotlin or Swift | `WebViewFlutterAndroidExternalApi.getWebView(binding, identifier)` | `FWFWebViewFlutterWKWebViewExternalAPI.webView(forIdentifier:withPluginRegistry:)` |

A scheme handler lives on the configuration (`WKWebViewConfiguration.setURLSchemeHandler`, "Registers an object to
load resources associated with the specified URL scheme"), and the configuration is fixed when the web view is made:
`init(frame:configuration:)` "saves a copy of your configuration object. Changes you make to your original object after
calling this method have no effect on the web view's configuration", and `WKWebView.configuration` "returns a copy
of the configuration object, changes you make to that object don't affect the web view's configuration" (*source*,
Apple's documentation, read 2026-12-26). So the native-view handle above, which arrives after the plugin made the web
view, cannot add one (*theory* from those two). **On iOS, `webview_flutter` cannot carry iOS's link of today; on Android it can.** The other way the brief
names, **a native view of our own**, is a platform view whose factory, in Kotlin or Swift, makes the web view exactly as
the plain shell does: every link of §A stays as open as in the plain shell, because the web view is the plain shell's.

## 3. Our Rust: built in and started

The relay library is `lab/loopback-relay` of the plain shells (at `claude/page-whole-iphone` `956fa267d`), unchanged:
on Android a `cdylib` with JNI entries named for `net.wtpacs.pagewhole.Relay`, on iOS a `staticlib` with three C
entries (`relay_start`, `relay_network_changed`, `relay_stop`, `relay.h`). Two ways to start it from Flutter:

* **From Dart by `dart:ffi`.** iOS's C entries can be called so (static link, `DynamicLibrary.process()`); Android's are
  JNI and would need a C entry added. Either way the relay's port and key must then reach the native web view by a
  platform channel, and Android's network handle and its change callback (`ConnectivityManager`) exist only in
  Kotlin, so a Kotlin side is needed anyway (*theory*).
* **From the native side**, as the plain shells do: the factory that makes the web view starts the relay, writes its
  port and key into the page's transport file and loads the page; Kotlin's network callback and Swift's path monitor
  tell the relay of a change. Nothing crosses into Dart.

**The second is simpler**: no new entry in the relay, no message between Dart and the native side, the plain shell's
code reused as it is. It is the one built. The first's obstacle is the JNI-only entry on Android and the channel for
port, key and network, shown above.

## 4. The links of §A that Flutter leaves open

With the native view of our own, every link the plain shell has stays open on each system, and nothing Flutter adds
sits on the frame's way: socket → relay (app process) → loopback WebSocket → the page's worker. The frames never touch
Dart or Flutter's engine (*theory*). With `webview_flutter` instead: Android keeps its loopback page and WebSocket
links; iOS loses the app's scheme, leaving only an `http://127.0.0.1` page from a page server of our own, which was
never run on iOS (`features-by-route.md` §Results: "The loopback origin not run").

## 5. What Flutter gives and costs against the plain Swift and Kotlin shell

*Theory* unless marked.

* **Gives**: screens beside the page (sign-in, a series list, settings) written once in Dart for both systems and drawn
  the same on both; Flutter's tooling, hot reload in debug; its packages.
* **Costs**: a Dart runtime and Flutter's engine in the app's process beside the web view's own engine: more size and
  start time; Dart shares the main thread with the web view's calls and with iOS's scheme answers (§1, *source*), so
  heavy Dart work beside the page could delay the page's files on iOS; on Android the web view is drawn into a
  texture that Flutter composites, one more copy of each displayed frame of the page on the GPU (*source*, the texture
  layer's chain above), or hybrid composition with its merged threads; Flutter's release pace and upgrades, and the
  plugin or our view kept in step with them.
* **The same**: the page, its decoders, paint and gestures, the relay, the network's notice, the background's limits.

## 6. The simplest A in Flutter, piece by piece (what the trial builds, `lab/shells/flutter`)

* **Dart**: one widget filling the screen with the platform view `viewer` (`AndroidView` or `UiKitView`); nothing else.
* **Android, Kotlin**: a `FlutterActivity` that registers the view's factory; the factory makes the WebView as the
  plain `MainActivity` does (the per-launch key, the relay started with the default network's handle, the transport
  file, the page server, the cookie, the isolation allowlist, the network callback); the plain shell's `Relay`,
  `AssetServer` and lab driver `Lab` used as they are. Texture layer, Flutter's default.
* **iOS, Swift**: a `FlutterAppDelegate` that registers the factory; the factory makes the WKWebView with the plain
  shell's `AppScheme` and starts the relay on the path monitor's first path, as `App.swift`'s `Viewer` does; the plain
  shell's `App.swift` (its own `@main` app left out) and `Lab.swift` used as they are.
* The relay library unchanged; the page the plain shells' (the viewer of `956fa267d`'s tree, its `ws` client as shipped).

**Predictions**, each with what refutes it:

1. Every visit of the plain shell passes in the Flutter app on both systems, the plain shell beside it. *Refuted* by a
   frame not exact, a fill or an ask that fails in Flutter and passes plain in the same round.
2. Painted equals decoded in a platform view (the page's own readbacks). *Refuted* by a readback that differs.
3. The QUIC socket is the app's: on Android the UDP socket to the server is held by the app's own process (its inode
   among the main process's descriptors), on iOS by the app's process and by no WebKit process. *Refuted* otherwise.
4. The app sent home for 60 s and back answers the next ask; on Android a change of the default network re-dials and
   the asks around it paint. *Refuted* by an ask that does not paint, or one that paints in plain and not in Flutter.

## Protocol

*Fixtures.* `scripts/demo-series.sh`'s first set, `dbts_a1` (56 HTJ2K frames), served by `series-server --raw-quic
--websocket` on the runner. Android: one API 36 x86_64 Google APIs emulator on GitHub's `ubuntu-24.04`, its own
WebView. iOS: the iOS 26.2 simulator, iPhone 16, on `macos-15`, Xcode 16.4. Flutter 3.50.4 stable (the archive's
SHA-256 from Flutter's release list, as `flutter-app.yml`). The tree is `claude/page-whole-iphone` at `956fa267d`
(the plain shells, the relay and the page as their reviewed runs had them), with this branch's `lab/shells/flutter`
laid over it. The Flutter app is built in debug on both (a simulator runs Flutter only in debug; on Android debug keeps
`run-as`, which the plain shell's driver reads its files with): Dart is compiled just in time, which changes no step of
the page or the relay.

*Arms*, interleaved: **plain** (the plain shell as built by its own scripts) and **flutter**, in each round's order
seeded before the run (`random.Random(20261227 + round)` over every arm and visit), two rounds.

*Visits*, the plain shell's, run by `lab/shells/flutter/{android,ios}/run.sh` with each arm's app:

1. **fill**: `?check=cine&deadline=300`, the page's check with cine (every frame against its hash, the readbacks,
   1.5 s of cine and the count of frames it showed). The plain shell's `Lab` asks `check=1`; the one edit, made in CI
   before either app is built, is the same for both arms.
2. **on demand**: `?check=1&deadline=300&preset=on-demand`: the asks, two raced, each exact.
3. **return**: the page's first picture, a jump to the last slice and five wheel steps, then the doors (another
   process at the relay without the key), **the QUIC owner row**, the app sent home for 60 s, then the middle slice asked.
4. **change** (Android): first picture on Wi-Fi, Wi-Fi off with mobile data up, slice 20 asked; Wi-Fi back, slice 40.

*The QUIC owner row.* Android: the app's uid, its main process's pid and name, every UDP socket of `/proc/net/udp{,6}`
held by that uid, and whether each one's inode is among `/proc/<pid>/fd` (read by `run-as`). iOS: `lsof -nP -iUDP`
on the Mac, every process holding a UDP socket, with the app's process and each `com.apple.WebKit` process named.

*Mutants*, each a one-line edit of the Flutter arm that must fail a named visit: Android, the cookie never set (fill
times out with nothing drawn); iOS, the key left out of the page's `ws_url` (fill fails at the relay's door, 403).

*Added 2026-12-26 after the setup run (51983453281 at `cf1146c5e`, one round, not counted; rows in
[`setup-51983453281/`](../../../lab/shells/flutter/rows/setup-51983453281)), before the counted run:* every visit of
both arms passed and both mutants failed as named, but Android's doors came back empty in both arms: the app's uid was
read by an `adb shell` that took the `/proc/net/tcp` lines from the pipe meant for the parser. The uid is now read
first and every `adb shell` of the driver reads nothing; the page's door without the cookie is added to the row. The
readbacks were compared between the arms in the setup run: the same four SHA-256 on each system.

*Raw rows* leave as the workflow's artifact (`.github/workflows/shell-flutter.yml`, a push to this branch only,
`contents: read`, no secret) and are committed under `lab/shells/flutter/rows/`.

## Results

*Measured*, counted run 51987919460 at `20b879156` (the theory at `413af3ba5`, the protocol's addition at
`20b879156`), rows and a summary line per visit in
[`run-51987919460/`](../../../lab/shells/flutter/rows/run-51987919460) (`summary.txt`, `lab/shells/flutter/summary.py`).
Android: API 36 Google APIs x86_64 image `BE2A.250530.026.F3`, WebView 133.0.6943.137, SwiftShader. iOS: the iOS 26.2
simulator (23C54), iPhone 16, Xcode 16.4, `macos-15`. Flutter 3.50.4, debug builds. Two rounds, both arms interleaved.

| visit, each round | Android plain | Android Flutter | iOS plain | iOS Flutter |
| --- | --- | --- | --- | --- |
| fill, every frame against its hash | 56 / 56, 56 / 56 | 56 / 56, 56 / 56 | 56 / 56, 56 / 56 | 56 / 56, 56 / 56 |
| cine, frames shown in 1.5 s | 16, 15 | 15, 15 | 15, 15 | 15, 15 |
| on demand (3 asks, two raced) | 3 / 3, 3 / 3 | 3 / 3, 3 / 3 | 3 / 3, 3 / 3 | 3 / 3, 3 / 3 |
| painted against decoded, worst \|Δ\| of 4 readbacks | 1 every time | 1 every time | 0 every time | 0 every time |
| first picture, jump to 56, five wheel steps | painted | painted | painted | painted |
| another process at each door without the key or cookie | 403 | 403 (two ports) | 403 | 403 (two ports) |
| the QUIC socket's process | the app's, `net.wtpacs.pagewhole` | the app's, `net.wtpacs.shell_flutter` | `PageWhole` | `Runner` |
| the ask after 60 s away | painted | painted | painted | painted |
| Wi-Fi off, slice 20; Wi-Fi back, slice 40 | painted, painted | painted, painted | not run | not run |

* **The page is the same page.** Every readback's SHA-256 is the same in both arms on each system, visit by visit
  where the canvas is the same size (1082 × 2273 on Android; on iOS 1179 × 1998, and 1179 × 2277 once in each arm: the
  page's own height that visit, both arms). *Prediction 2 holds* as far as the readbacks reach: they read the page's
  canvas inside the web view, so they do not see Flutter's compositing of it. On the emulator the worst \|Δ\| is 1 in
  both arms, as in the plain shell's own runs on `claude/page-whole-android` (60 of 60 readbacks at 1): the emulator's
  software GL, not Flutter; the page's own check counts any \|Δ\| above 0 as a difference.
* **The QUIC client ran in the app.** Android: in every return visit the app's uid held one UDP socket and its inode was
  among the app's main process's descriptors (`pid … net.wtpacs.shell_flutter`); the web view's renderer runs under
  an isolated uid of its own (*theory*: Android's WebView renderer is an isolated process; not read in this run). iOS: the only process among the app's and WebKit's holding a UDP socket was the app's (`Runner`, the
  Flutter app's process); no `com.apple.WebKit` process held one. The relay's log, written by the app's own stderr,
  names each session. *Prediction 3 holds.*
* **Two ports.** The Flutter arm listens on two loopback ports beside the page's: the relay and, in a debug build, the
  Dart VM service. Both answered 403 to another process. A release build has no VM service (*theory*, not run here).
* **Mutants.** The cookie never set (Android): the page's load answered 403 and the fill timed out with nothing drawn.
  The key left out (iOS): "the downloader failed to start: the WebSocket dial failed (code 1006)". Both as named.
* **Times are not claimed.** The emulator's asks around the network change took longer in the Flutter arm in both
  rounds (slice 20: 406 and 326 ms against 151 and 153; slice 40: 811 and 493 against 412 and 352), the other visits'
  times mixed. Two rounds, a debug build with Dart compiled just in time and the web view drawn through Flutter's
  texture layer, on an emulator: a sign to look at on a phone in a release build, not a cost (§Measurement rules).

*Prediction 1 holds* on both systems; *prediction 4* on both, the network change on Android only.

## What each part is for, what was worked around, what Flutter's own pieces did

* **Dart**: one widget that fills the screen with the platform view. **Kotlin**: the activity that registers the view's
  factory, and the factory that makes the web view as the plain shell makes it; the plain shell's relay binding, page
  server and lab driver unchanged. **Swift**: the app delegate that registers the factory, and the view that makes the
  WKWebView with the plain shell's scheme and starts the relay on the first path; the plain shell's scheme handler and
  lab driver unchanged. **Build**: the template filled in, the relay's library and three build settings added
  (`android/app/shell.gradle.kts`, `ios/Flutter/Relay.xcconfig`, the bridging header's one include).
* **Worked around**: the plain shells' Swift is one `@main` app, so the run joins this app's Swift, the plain
  `App.swift` without its app, and `Lab.swift` into the Runner's one source file, which the template's Xcode project
  already builds; the plain Kotlin needed nothing (Gradle compiles every file of the folder). The plain shell's
  `Relay` keeps its package name, `net.wtpacs.pagewhole`, because the library's JNI entries are named for it.
* **Flutter's defects met**: none. The platform view, the texture layer on Android and hybrid composition on iOS showed
  the page with no setting. The steps were the page's own events (`drive.js`), not touches: whether Flutter passes a
  finger's touches to the web view as the plain shell's window does is **not run**.
* **Not built**: `webview_flutter`. On iOS it cannot set the app's scheme (§2, its source); on Android it could carry
  the loopback page (§2), not run.

## Verdict, with its scope

**Flutter is viable for route A on both systems, as a frame around the plain shell's web view**: with a platform view
of our own and the relay started from the native side, every visit the plain shell passes, the Flutter app passes, the
same frames exact and the same pixels painted, the QUIC client in the app's process. What decides Flutter is therefore
not the page but what it brings beside it (§5): screens in Dart for both systems, against an engine and a Dart runtime
in the app's process sharing the main thread. Scope: one emulator image and one simulator runtime on CI runners, the
lab's 56-frame series, debug builds, behaviour only; a release build, a phone, memory, size, start time and every time
are not measured.

## Fixtures and limits

The lab's `dbts_a1` (56 HTJ2K frames) from one server on the runner; the page and relay of `claude/page-whole-iphone`
at `956fa267d`; UDP never dropped here (the plain shell's runs cover it, the relay unchanged). No phone; the emulator's
"mobile data" is its emulated radio. iOS's network change is not run (a simulator has one path). Flutter's debug build
only: a simulator runs no other, and the Android arm matched it. The readbacks see the page's canvas, not the screen;
the slider, wheel and asks are events made in the page, so no touch crossed Flutter's platform view.

## In plain words, for the owner

A Flutter app can hold our page and our Rust connection exactly as the plain Android and iPhone apps do. The trick is
not Flutter's own web view package, which on the iPhone cannot serve our page from inside the app the way the plain
app does, but a small piece of Kotlin and Swift that makes the same web view the plain apps make and hands it to
Flutter to show. Flutter's own code is then one line of layout. On the Android emulator and the iPhone simulator,
side by side with the plain apps, every image arrived exact, the screen showed the same pixels, the connection lived in
the app itself, other programs were turned away, and the app came back after a minute away; on Android it also carried
on across a Wi-Fi loss. So Flutter neither helps nor hurts the page: choosing it is about the other screens (sign-in,
lists, settings) written once for both phones, against a heavier app with Flutter's engine inside. Its cost on a real
phone, in a release build, is not measured.
