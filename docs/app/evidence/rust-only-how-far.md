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
5. **The screens are the larger question, and that is the toolkit's, not the language's** (§4): none of the Rust toolkits is past "work in progress" or
   "experimental" on phones by its own words; Slint is the one with a phone guide for both, the soft keyboard and the
   safe areas documented (S15), and on Android it does that with 1 190 lines of its own Java compiled into a `.dex` its
   library loads at run time (*read*, S16): the pattern §Answer 2 predicts. A screen reader on Android comes through
   AccessKit, whose winit adapter "currently only works with GameActivity" (S17). No store app was found for any.
6. **Tauri holds our page in Rust on both phones; route B's layer under the page is not in its public interface**
   (§3): a plugin "is defined as a Kotlin class" on Android and "a
   Swift class" on iOS (S18), and nothing documents a native layer beside the web view; route B on Tauri means re-parenting
   wry's web view ourselves, through the handles `with_webview` gives (the JNI environment, activity and `WebView`; the
   `WKWebView` and its `UIViewController`, S19), *theory*.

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
| A | 3 287 kept, the link's end 100 to 300 (*estimate*) | 11 with Tauri (its `MainActivity.kt`, *read*), or 100 to 300 without (*estimate*) | wry's 1 445 Kotlin, Tauri's 2 279-line Kotlin library, 170 lines of Kotlin build code (*read*, S19) | 3 287 kept, the link's end 100 to 300 (*estimate*) | 0 (Tauri's iOS template has no Swift; its 831-line Swift package serves plugins, *read*) | `main.mm` 6 lines, XcodeGen's `project.yml` 175 (*read*, S19) |
| B | 3 287 kept, the paint's place under the page and the controls' messages 200 to 500 (*estimate*) | 14 to 80: the surface callback (14 in the trial, *read*) and moving the web view into a layout (*estimate*); 0 if both go through JNI calls and a prebuilt proxy (*theory*) | as A | 3 287 kept, the layer and messages 200 to 500 (*estimate*) | 0 (*derived*, §1.2) | as A |
| C | 3 287 kept, the screens 500 to 1 500 and the platform's edges 100 to 200 (*estimate*) | 0 to 40: the network's word (9 in the trial, *read*) or none (§Answer 4) | the manifest, Gradle's build for the bundle (S11), the toolkit's own Java (Slint: 1 190, *read*) or `GameActivity` | the same Rust (*estimate*) | 0 (*derived*) | `Info.plist`, the project (Slint's comes from XcodeGen, S15) |

## 3. Tauri as the holder of our page

*Source and read* (S18, S19, `wc -l` on the `dev` branches and on wry 0.58.2). Tauri states phones as "iOS/iPadOS | 9 and
above" and "Android | 7 and above (currently 8 and above)"; licence "MIT or MIT/Apache 2.0 where applicable";
maintained by "The Tauri Programme within The Commons Conservancy". "The tauri android init and tauri ios init
commands create the Android and iOS projects in gen/android/ and gen/apple/" (S18).

* **Form A** fits its public interface: the page in the system web view, our Rust in the same process, a custom
  protocol or its messages as the link (*derived*). What runs on Android that is not Rust is Kotlin Tauri writes and
  keeps (the table above).
* **Form B** does not: "Plugins can run native mobile code written in Kotlin (or Java) and Swift" (S18); a plugin is
  given the `Activity` and the `WebView` on Android and the `WKWebView` on iOS. wry puts the web view in place by
  `setContentView(webview)` on Android and `addSubview` on iOS, and a transparent background is supported (*read*). A
  layer under the page therefore means taking the web view out and putting it back over our surface, through
  `with_webview` (S19): possible by the handles, documented nowhere (*theory*). The window handle tao gives on Android
  is the activity's window manager, "`ndk_glue::activity_window_manager`", not an `ANativeWindow` (*read*), so our
  painter's surface is ours to make there.
* **Its screens** are the page's: touch, the slider, lists, the keyboard and the screen reader are the web view's own
  (*derived*). No store app was found named by the project.

## 4. The Rust toolkits for the screens

Each from its own page and repository (S15–S17, S20–S26). "Status" quotes the project; coverage is from its documentation
or source; **not found** means not stated there. Under all but Slint's Android and Makepad sits winit, whose Android
start is android-activity: `NativeActivity` "possible to use without compiling any Java or Kotlin code", `GameActivity`
"Requires a build system that can compile Java or Kotlin" (S20); on Android winit only shows and hides the keyboard
and reports insets of zero (*read*, `winit-android/src/event_loop.rs`, S20).

| toolkit | phones, its words | slider, lists, touch | text entry | screen reader | safe areas | licence | maintainer | store app |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Slint 1.19.1 | "GUI for Mobile … WORK IN PROGRESS"; "Slint supports Rust and C++ for Android and iOS development" (S15) | `Slider`, `ListView`, `TouchArea`, `Flickable` | "Slint calls on the operating system to open and hide the virtual keyboard" (S15); on Android by its own Java (S16) | iOS through `accesskit_winit` (*read*, S15); Android: no AccessKit in its Android backend (*read*) | "exposed with the Window.safe-area-insets property"; 1.18: "the safe-area insets now include the display cutout" | "GPL-3.0-only OR LicenseRef-Slint-Royalty-free-2.0 OR LicenseRef-Slint-Software-4.0"; royalty-free "Permits use in proprietary desktop, mobile, and web applications at no cost" | a company (its README's "About us") | none found (madewithslint.com lists Android apps, no store link) |
| egui / eframe 0.38.1 | "supports writing apps for Web, Linux, Mac, Windows, and Android" (S21); iOS not listed, built in its CI | `Slider`, `ScrollArea`, touches | on `NativeActivity`, none (S3); "Fix text input on Android" in its changelog | "Disallow `accesskit` on Android NativeActivity" (its changelog) | iOS yes (changelog); Android zero from winit (*read*) | "MIT OR Apache-2.0" | "sponsored by Rerun, a startup" | none found |
| Dioxus, web view | "First-class Android and iOS support" (S22) | the web view's | the web view's | the web view's | not stated | "MIT license or the Apache-2 License" | "a small team of fulltime engineers" | none found |
| Dioxus Native (Blitz) | "currently in a **beta** state … still many bugs and missing features" (S22) | HTML form controls (a goal) | not stated | "Accessibility using AccessKit" (a goal) | not stated | Apache 2.0 and MIT | DioxusLabs | none found |
| Makepad | "For non-standard targets (iOS, tvOS, Android, wasm), install the Makepad build tool" (S23); its own platform layer, no winit | not checked (paths 404); an app on it, Robrix, installs "on macOS, iOS, Android, Linux, and Windows" | not checked | its own tree (`makepad-a11y`), not AccessKit; phone adapters not found | not found | `MIT` in `LICENSE`, `MIT OR Apache-2.0` in crates: they disagree | a company (its copyright line) | none found (Robrix ships from its releases) |
| Xilem / Masonry | "an experimental high-level architecture"; Android view "not yet generally usable" (S24) | `slider`, `virtual_scroll`, `portal` | none on `NativeActivity` (S3) | AccessKit; on Android needs `GameActivity`, its examples use `NativeActivity` (*derived*) | not found | Apache-2.0 | Linebender | none found |
| Bevy UI 0.20-dev | "still in the early stages of development"; Android "uses `GameActivity`" (S25) | headless "buttons, checkboxes, and sliders" | "Text input widgets" | AccessKit, `GameActivity` on Android (*derived*) | not found | MIT or Apache-2.0 | donations | none found |
| Freya 0.6-alpha | "Android support is highly experimental. Soft keyboard and IME support are not yet implemented" (S26) | — | none on Android | not found | not found | MIT | volunteers | none found |
| GPUI | "iOS support is experimental"; no Android (S26) | — | not found | AccessKit, phones not stated | not found | Apache-2.0 | a company | none found |

Iced, Floem and Kas state no phone target (S26). **Size** of a minimal phone app: stated by none. AccessKit itself has
both phone adapters: "Android adapter … implements the Java-based Android accessibility API"; "iOS adapter …
implements the UIAccessibility protocols in the UIKit framework" (S17).

*Derived:* on Android a Rust toolkit that types text or speaks to a screen reader carries Java, its own (Slint, behind a
`.dex`) or the AndroidX `GameActivity` (winit's toolkits with AccessKit). Either is written by others, not by us; it
is still Java in our package, built by Gradle or by the toolkit's own `build.rs` with `javac` (*read*, S16).

## Fixtures and limits

* Nothing was built or run. Every line count marked *read* is `wc -l` on the file named, at the version named; every
  other count is an *estimate*.
* The phones' API levels and iOS versions are those the sources state; no device or emulator was used.
* A **R** cell means a binding or a C interface exists and was read or quoted; it does not mean we have called it.
  Each one becomes measured only in a trial (the all-Rust trial takes route C).

## Sources (fetched 2026-12-25 UTC)

* S1 Android, `NativeActivity`: https://developer.android.com/reference/android/app/NativeActivity — "Convenience for implementing an activity that will be implemented purely in native code … There is no need to derive from this class; you can simply declare it in your manifest, and use the NDK APIs from there."
* S2 NDK, Native Activity: https://developer.android.com/ndk/reference/group/native-activity — `ANativeActivity_setWindowFlags`, `ANativeActivity_showSoftInput` ("Calls InputMethodManager.showSoftInput()"), `ANativeActivityCallbacks` ("the callbacks the framework makes into a native application").
* S3 android-activity README: https://github.com/rust-mobile/android-activity — "It's not possible to subclass an Activity from Rust / JNI code alone."; "`NativeActivity` is technically the only way to build a native Android application purely in Rust without any Java or Kotlin code at all."; "it doesn't have built-in support for input methods (such as onscreen keyboards)"; "`GameActivity` has built in support for input methods via the `GameTextInput` library".
* S4 Android, `ConnectivityManager.NetworkCallback`: https://developer.android.com/reference/android/net/ConnectivityManager.NetworkCallback — "public static class … Base class for `NetworkRequest` callbacks … Should be extended by applications wanting notifications." S4b `ConnectivityManager`: https://developer.android.com/reference/android/net/ConnectivityManager — `CONNECTIVITY_ACTION` "deprecated in API level 28 … apps should use the more versatile `requestNetwork(NetworkRequest, PendingIntent)`, `registerNetworkCallback(NetworkRequest, PendingIntent)` or `registerDefaultNetworkCallback(ConnectivityManager.NetworkCallback)`".
* S5 NDK, Networking: https://developer.android.com/ndk/reference/group/networking — `android_setsocknetwork`, `android_setprocnetwork`, `net_handle_t`; no callback in the group (*derived*: none listed).
* S6 Android, identifiers: https://developer.android.com/training/articles/user-data-ids — for apps targeting Android 11: "Apps cannot use the `bind()` function on `NETLINK_ROUTE` sockets."; "most developers should use the higher-level APIs of `ConnectivityManager`".
* S7 Java, `Proxy`: https://developer.android.com/reference/java/lang/reflect/Proxy — "A *dynamic proxy class* … is a class that implements a list of interfaces"; `InMemoryDexClassLoader`: https://developer.android.com/reference/dalvik/system/InMemoryDexClassLoader — "loads classes from a buffer containing a DEX file", API 26.
* S8 `jni-min-helper` 0.4.7 (crates.io, read): "Minimal helper for `jni-rs`, supporting dynamic proxies, Android dex embedding, runtime permission request and broadcast receiver"; its prebuilt Java is 156 lines (`java/*.java`); "MIT OR Apache-2.0".
* S9 Android: `WebViewClient` (https://developer.android.com/reference/android/webkit/WebViewClient, "public class"), `WebMessagePort.WebMessageCallback` ("public static abstract"), `SurfaceHolder.Callback` ("public static interface"), `WebView.addJavascriptInterface` ("annotated with `JavascriptInterface` can be accessed from JavaScript").
* S10 objc2 0.6.5 `define_class!`: https://docs.rs/objc2/latest/objc2/macro.define_class.html — "Create a new Objective-C class … You can specify protocols that the class should implement, along with any required/optional methods for said protocols." S10b `objc2-ui-kit` 0.3.2 and `objc2-web-kit` 0.3.2 (docs.rs and the crate's source, read): `UIApplicationMain`, `UITextInput`, `UIAccessibilityElement`, `UIDocumentPickerViewController` bound; `WKWebView` under `#[cfg(target_os = "macos")]`.
* S11 Android App Bundle: https://developer.android.com/guide/app-bundle — "From August 2021, new apps are required to publish with the Android App Bundle on Google Play."
* S12 wry 0.58.2 (crates.io, read): `src/wkwebview/ios/WKWebView.rs` ("imported from `objc2-web-kit` and modified to match iOS", 625 lines), `src/wkwebview/class/url_scheme_handler.rs` (379), `src/android/kotlin/*.kt` (1 445).
* S13 cargo-apk README: https://github.com/rust-mobile/cargo-apk — "Tool for creating Android packages from native Rust crates … Ideal for apps that provide a `NativeActivity`".
* S14 xbuild: https://github.com/rust-mobile/xbuild — "Cross compile rust to any platform (unmaintained)"; "Without an apple developer account there is no cross platform way of generating mobile provisioning profiles."
* S15 Slint: https://slint.dev/mobile, https://docs.slint.dev/latest/docs/slint/guide/platforms/mobile/ (the fetched pages carry "unreleased documentation for the next version"), https://github.com/slint-ui/slint (README, changelog, `LICENSE.md`); Android: "The app's activity must be `android.app.NativeActivity`, or a subclass of it"; iOS: "implemented through the Winit backend and the Skia Renderer".
* S16 Slint's Android backend (read, `master`): `internal/backends/android-activity/java/SlintAndroidJavaHelper.java` (1 190 lines: `SlintInputConnection extends BaseInputConnection`, `WindowInsets`), `build.rs` (82, `javac` and a dexer), `javahelper.rs` (`include_bytes!(… "/classes.dex")`, `InMemoryDexClassLoader::new`).
* S17 AccessKit: https://github.com/AccessKit/accesskit (README: the Android and iOS adapters; "They don't yet support rich text or hypertext"); its winit adapter's README: "The Android implementation of this adapter currently only works with GameActivity".
* S18 Tauri: https://github.com/tauri-apps/tauri (README), https://v2.tauri.app/develop/plugins/develop-mobile/ ("Plugins can run native mobile code written in Kotlin (or Java) and Swift"; "A Tauri plugin for Android is defined as a Kotlin class …"; "A Tauri plugin for iOS is defined as a Swift class …"; "While Tauri doesn't directly provide a mechanism to call Rust from your plugin code, using JNI on Android and FFI on iOS allows plugins to call shared code"), https://v2.tauri.app/start/project-structure/.
* S19 Tauri and wry source (read, `dev`): `crates/tauri-cli/templates/mobile` (`MainActivity.kt` 11, build Kotlin 170, `main.mm` 6, `project.yml` 175), `crates/tauri/mobile/android` (2 279 Kotlin), `ios-api/Sources` (831 Swift); wry `src/android/mod.rs` (`jni_handle`: "the jni evironment, Android activity and WebView"), `src/android/main_pipe.rs` (`setContentView`), tao `platform_impl/ios/window.rs` and its Android window handle.
* S20 winit: https://github.com/rust-windowing/winit (`FEATURES.md`: "Mobile – iOS – Android"; "Platform features are not" taken care of by the core maintainers; `winit-android/src/lib.rs` on `NativeActivity` and `GameActivity`).
* S21 egui: https://github.com/emilk/egui (README, eframe's README and changelog).
* S22 Dioxus: https://github.com/DioxusLabs/dioxus, https://dioxuslabs.com/learn/0.7/guides/platforms/mobile ("rendered with either the platform's WebView or experimentally with WGPU"), https://github.com/DioxusLabs/blitz.
* S23 Makepad: https://github.com/makepad/makepad (README, `LICENSE`, `libs/a11y`); https://github.com/project-robius/robrix.
* S24 Xilem: https://github.com/linebender/xilem (README, Masonry's README); https://github.com/rust-mobile/android-view ("WIP: Implement an Android view in Rust").
* S25 Bevy: https://github.com/bevyengine/bevy (README, `examples/README.md`).
* S26 Freya https://github.com/freya-rs/freya (`examples/android/README.md`); GPUI https://github.com/zed-industries/gpui; Iced, Floem, Kas: their READMEs.

## For the owner, in plain words

Can the phone app be written only in Rust? On the iPhone, yes: everything the app needs from the system can be
called from Rust, including the web view, and a widely used library already does it that way. The only things in
other forms are configuration files Apple's tools need.

On Android, nearly: the system tells an app about a network change only by calling a Java class the app supplies,
and Rust cannot make a Java class. That costs us nine lines of Kotlin (what our trial wrote), or none if we use a small
library that ships the Java ready-made, or none if we ask the system every so often instead of being told. Keeping our
web page (routes A and B) costs more Java on Android, because the web view only talks to Java classes: either a
hundred or so lines of our own, or about 1 450 lines that Tauri writes and keeps for us.

So "two new languages" is not the cost of an app. It is a few dozen lines on Android, nothing on the iPhone, and a
larger but tool-written amount if we keep the page on Android. The real cost of an all-Rust app is elsewhere: every
screen written again in a Rust toolkit, and none of those toolkits says it is finished on phones. Slint comes
closest; on Android it does its typing and its screen-edge handling with its own Java, and no toolkit names an app in
a store. Whether one of them is good enough is what the all-Rust trial on the emulator and simulator should show.

Nothing here was built or run; the line counts not taken from code are estimates.
