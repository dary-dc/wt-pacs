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
