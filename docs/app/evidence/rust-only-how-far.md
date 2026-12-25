# Can the app be Rust completely: which lines must be Kotlin or Swift, by route and phone

*Written 2026-12-25 by one session. **Read and theory: nothing was built or run for this page.** The routes are the
three where our Rust holds the connection (the owner, 2026-12-25): **A** the page draws and frames cross a link; **B**
the page keeps its controls, the app holds network, decoding and paint; **C** no web page. Labels: **source** (a
platform's or a project's words, quoted, S-n below), **read** (code at the path or package named, fetched for this
page), **derived** (from those), **theory**, **estimate** (a line count not taken from code). Short names: *WA*
[`ways-into-an-app.md`](ways-into-an-app.md), *NC* [`channels-native-code.md`](channels-native-code.md).*

**Decides:** whether "two languages new to us" is a cost of an app, of some routes, or of a few dozen lines.

## The answer

1. **On the iPhone no line must be Swift or Objective-C, on any route** (*derived*). Every call the app needs is an
   Objective-C class or a C function, and Rust declares Objective-C classes itself: objc2's `define_class!` "Create a
   new Objective-C class … You can specify protocols that the class should implement" (S10). The web view is the one
   place the bindings fall short: `objc2-web-kit` 0.3.2 binds `WKWebView` for macOS only (`#[cfg(target_os =
   "macos")]`, *read*), so wry carries its own iOS binding, 625 lines of Rust "imported from `objc2-web-kit` and
   modified to match iOS", and a scheme handler defined in Rust (*read*, wry 0.58.2, S12). What is not Rust there is
   files a tool writes: `Info.plist`, entitlements, the launch screen, the Xcode project, signing (§1.2).
2. **On Android every Java callback needs Java bytecode, and Rust cannot make a class.** "It's not possible to
   subclass an Activity from Rust / JNI code alone" (S3); `NetworkCallback` is a "public static class … Should be
   extended by applications wanting notifications" (S4); a dynamic proxy "implements a list of interfaces" (S7), so not
   an abstract class. What Rust reaches without our Java is what the NDK gives (`NativeActivity`: "There is no need to
   derive from this class", S1; window, input, configuration, window flags, the socket's network, S2, S5) and every plain
   call to a Java object over JNI.
3. **So on Android the count by route is** (*derived*, lines *estimate* unless marked): **C** about 10 to 40 lines of
   Java or Kotlin we write, or none if we take a crate's prebuilt bytecode (§2); **A and B** a web view needs its client
   classes, about 100 to 300 lines of Kotlin, or 1 445 lines a tool writes for us (Tauri's wry, *read*, §3).
4. **The system's word on a network change is the one need with no C route on Android** (S5: no callback in the NDK's
   networking group; S6: apps targeting API 30 "cannot use the `bind()` function on `NETLINK_ROUTE` sockets"). Three
   ways in: 9 lines of Kotlin (the Compose trial's `watchNetwork`, *read*); a prebuilt receiver from
   `jni-min-helper` (S8) fed by `registerNetworkCallback(NetworkRequest, PendingIntent)` (S4b), no Java of ours
   (*theory*, not run); or polling `getActiveNetwork` over JNI, no Java, at the poll's delay (*theory*).
5. **The screens are the larger question, and that is the toolkit's, not the language's** (§4): TOOLKITS-ANSWER
6. **Tauri holds our page in Rust on both phones; route B's layer under the page is not in its public interface**
   TAURI-ANSWER

"Two languages new to us" is therefore **a cost of routes A and B on Android** (a web view's client classes), a few
dozen lines on route C on Android, and nothing on the iPhone; on every route the larger new code is the screens, in
whichever language draws them (*derived*).

## 1. What the app needs, need by need

Cells: **R** Rust reaches it (C interface, NDK, objc2, or a plain JNI call; no class of ours in another language);
**J** must be Java or Kotlin (a class to extend or an interface to implement); **T** a tool or a library writes it;
**—** not needed on that route. A cell's *read* or *source* is in the line below the table.

### 1.1 Android

| need | A | B | C | how, labelled |
| --- | --- | --- | --- | --- |
| start, lifecycle | R or T | R or T | R | `NativeActivity` "can simply declare it in your manifest, and use the NDK APIs from there" (S1); android-activity: "the only way to build a native Android application purely in Rust without any Java or Kotlin code at all" (S3); a web view needs an `Activity` that hosts views: T (wry's `WryActivity.kt`, 204 lines, *read*) or J |
| a web view | J or T | J or T | — | `WebView` is a Java class; created by JNI calls (R), but serving our page needs `WebViewClient`, a "public class" to extend for `shouldInterceptRequest` (S9); wry: `RustWebViewClient.kt` 314 lines (*read*) |
| link page ↔ Rust | J, T or R | J, T or R | — | a `@JavascriptInterface` object or `WebMessagePort.WebMessageCallback` (a "public static abstract" class, S9): J or T; a loopback WebSocket served by Rust needs neither (R, *theory*; *WA* §5.1) |
| a layer under the page | — | J or R | — | `SurfaceHolder.Callback` is a "public static interface" (S9), so a dynamic proxy can implement it (R through S8's prebuilt handler, *theory*); the trial's callback is 14 lines of Kotlin (*read*) |
| the surface for our painter | R | R | R | `ANativeWindow` from the NDK (S2); from a Java `Surface` by `ANativeWindow_fromSurface` (*read*, `lab/compose-app/core/src/android.rs`) |
| touch | — (the page's) | — (the page's) | R | `AInputQueue` through android-activity (S3) |
| the slider and lists | — (the page's) | — (the page's) | R | drawn by the Rust toolkit (§4) |
| text entry | — (the page's) | — (the page's) | T or J | `NativeActivity` "doesn't have built-in support for input methods (such as onscreen keyboards)" (S3); `ANativeActivity_showSoftInput` shows the keyboard (S2) but the text needs an `InputConnection` (a Java class, *theory*); `GameActivity` "has built in support for input methods via the `GameTextInput` library" (S3): T (an AndroidX library) |
| screen reader | — (the web view's) | — (the web view's) | T | Android's accessibility tree is Java (`AccessibilityNodeProvider`, *theory*); AccessKit's Android adapter (§4) |
| safe areas | — (the page's CSS) | — (the page's CSS) | R | `onContentRectChanged` in `ANativeActivityCallbacks` (S2); the window's insets by plain JNI calls (*theory*) |
| rotation | R | R | R | `onConfigurationChanged` and `AConfiguration` (S2) |
| network change | J, T or R | J, T or R | J, T or R | §Answer 4 |
| choosing a network | R | R | R | `android_setsocknetwork` "Set the network to be used by the given socket file descriptor … Available since API level 23"; "The Java signed long value can be safely cast to a net_handle_t" (S5) |
| keeping the screen on | R | R | R | `ANativeActivity_setWindowFlags`: "Calls getWindow().setFlags() of the given activity … can be called from *any* thread" (S2) |
| links that open the app | T, R | T, R | T, R | the intent filter is manifest XML (T); the opening `Intent` read by JNI calls (R); `onNewIntent` is not among `NativeActivity`'s callbacks (S1), so a link to an open app relaunches it or needs J (*theory*) |
| files | R | R | R | the app's own directory is a path (POSIX); picking a reader's file needs `onActivityResult`, not forwarded by `NativeActivity` (S1): J if ever wanted (*theory*); the viewer reads from the server |
| packaging, signing | T | T | T | "new apps are required to publish with the Android App Bundle" (S11); cargo-apk makes APKs (S13); xbuild is "unmaintained" (S14); so Gradle and its build script (Kotlin or Groovy, T) or `bundletool` |

### 1.2 iPhone

| need | A | B | C | how, labelled |
| --- | --- | --- | --- | --- |
| start, lifecycle | R | R | R | `UIApplicationMain` bound in `objc2-ui-kit` 0.3.2 (*read*, S10b); the delegate a Rust class (S10); winit does this (§4) |
| a web view | R | R | — | wry's own iOS `WKWebView` binding, 625 lines of Rust (*read*, S12) |
| link page ↔ Rust | R | R | — | `WKURLSchemeHandler` as a Rust class: wry's `url_scheme_handler.rs`, 379 lines (*read*, S12); script messages the same way (*theory*) |
| a layer under the page | — | R | — | a `CAMetalLayer` view behind a transparent `WKWebView`, both `UIView`s (*theory*; the Compose trial's `FrameView` is 100 lines of Swift for its whole iOS host, *read*) |
| the surface for our painter | R | R | R | wgpu on Metal takes the view's layer (*NC* §2) |
| touch, slider, lists | — | — | R | the toolkit's (§4) |
| text entry | — | — | R | `UITextInput` bound in `objc2-ui-kit` 0.3.2 (*read*); a toolkit must implement it (§4) |
| screen reader | — | — | R | `UIAccessibilityElement` bound (*read*); a toolkit must expose it (§4) |
| safe areas, rotation | — / R | — / R | R | `UIView`'s `safeAreaInsets` and `viewWillTransitionToSize:` are Objective-C (*theory*: names not each read in the binding) |
| network change | R | R | R | `nw_path_monitor_create`, C, iOS 12 (*WA* O101) |
| choosing a network | R | R | R | `nw_parameters` with a required interface, C (*WA* §5.15; *theory* for quinn's own socket) |
| keeping the screen on | R | R | R | `UIApplication`'s `idleTimerDisabled`, Objective-C (bound, *read*) |
| links that open the app | T, R | T, R | T, R | associated domains in the entitlements (T); the delegate's `continueUserActivity` in Rust (R, *theory*) |
| files | R | R | R | the app's container is a path; `UIDocumentPickerViewController` bound (*read*) |
| packaging, signing | T | T | T | `Info.plist`, entitlements, launch screen, an Xcode project or generator; signing and upload by Apple's tools; xbuild: "Without an apple developer account there is no cross platform way of generating mobile provisioning profiles" (S14) |

## 2. Lines by language, by route

*Ours to write and keep.* Rust we already have: `client/native` 3 287 lines (*read*, `wc -l client/native/src/*.rs`).

| route | Android: Rust | Android: Java or Kotlin ours | Android: written by a tool | iPhone: Rust | iPhone: Swift or Objective-C | iPhone: written by a tool |
| --- | --- | --- | --- | --- | --- | --- |
| A | ROUTE-A-ROW |
| B | ROUTE-B-ROW |
| C | ROUTE-C-ROW |

## 3. Tauri as the holder of our page

TAURI-SECTION

## 4. The Rust toolkits for the screens

TOOLKITS-SECTION

## Fixtures and limits

* Nothing was built or run. Every line count marked *read* is `wc -l` on the file named, at the version named; every
  other count is an *estimate*.
* The phones' API levels and iOS versions are those the sources state; no device or emulator was used.
* A **R** cell means a binding or a C interface exists and was read or quoted; it does not mean we have called it.
  Each one becomes measured only in a trial (the all-Rust trial takes route C).

## Sources (fetched 2026-12-25 UTC)

SOURCES

## For the owner, in plain words

PLAIN
