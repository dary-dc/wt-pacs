# RUST-ONLY-HOW-FAR-REVIEW: findings (2026-12-25)

Blind review of PR 889, `claude/rust-only-how-far` `cb3ade4a2` into `claude/channels-joined` (a fast-forward of it),
`docs/app/evidence/rust-only-how-far.md`, the README's item 6 line and `docs/lines/app.md`. Reading only, like the row.
Read for this review: the crates wry 0.58.2, objc2-web-kit 0.3.2, objc2-ui-kit 0.3.2, jni-min-helper 0.4.7,
netwatcher 0.8.0, accesskit_winit 0.34.3, tauri and tauri-cli 3.0.0-alpha.7 (crates.io tarballs); android-activity's
and Slint's sources on their default branches; Android's reference pages for `NativeActivity`, `NetworkCallback`,
`WebViewClient`, `WebView`, `WebMessagePort.WebMessageCallback`, `SurfaceHolder.Callback` (fetched 12-25).

## Confirmed (opened at the source)

* `NetworkCallback`: "Base class for NetworkRequest callbacks … Should be extended by applications wanting notifications." A class: a dynamic proxy cannot implement it. The "must be Java bytecode" holds.
* "It's not possible to subclass an Activity from Rust / JNI code alone." and "`NativeActivity` is technically the only way to build a native Android application purely in Rust without any Java or Kotlin code at all." (android-activity README; the second wraps across two lines there.)
* `WebMessagePort.WebMessageCallback` "public static abstract class"; `SurfaceHolder.Callback` "public static interface"; `WebViewClient` "public class".
* objc2-web-kit 0.3.2 `WKWebView` under `#[cfg(target_os = "macos")]`; wry 0.58.2 `src/wkwebview/ios/WKWebView.rs` 625 lines, first line "imported from `objc2-web-kit` and modified to match iOS"; `url_scheme_handler.rs` 379; `src/android/kotlin/*.kt` 1 445.
* objc2-ui-kit 0.3.2 binds `UIApplicationMain`, `UITextInput`, `UIAccessibilityElement`, `UIDocumentPickerViewController`, `setIdleTimerDisabled`, and also `safeAreaInsets` (`UIView.rs`), `viewWillTransitionToSize` (`UIViewController.rs`), `continueUserActivity` (`UIApplication.rs`): every iPhone "R" holds; no "must be Swift" survives.
* jni-min-helper 0.4.7: 156 lines of Java, a prebuilt `classes.dex`, "MIT OR Apache-2.0". Slint `SlintAndroidJavaHelper.java` 1 190 lines. accesskit_winit 0.34.3: "currently only works with GameActivity".
* The trial's Kotlin: `watchNetwork` 9 lines, the `SurfaceHolder.Callback` 14 (`lab/compose-app/.../MainActivity.kt`); `client/native/src/*.rs` 3 287; the Compose iOS host 100 lines of Swift.
* Link check: the same 3 unresolved links before and after (none from this PR); line docs within 12 288 bytes; comment budget ok. CI did not run (reading only).

## B1 (blocker): "a web view needs its client classes" is not a must, and the headline rests on it

The page's Answer 3, its closing sentence ("**a cost of routes A and B on Android** (a web view's client classes)"),
§1.1's "a web view | J or T", the table's "100 to 300" for A, the plain words ("the web view only talks to Java
classes") and the README's item 6 line all rest on `WebViewClient` being needed to serve our page. Android's own page
says otherwise for the one load we make: `shouldOverrideUrlLoading` "is not called for navigations which the app
initiated with loadUrl()" (*source*), and with no client a page-initiated navigation goes to "Activity Manager", which
a one-page viewer does not make. So a bare `WebView`, made and loaded by plain JNI calls, can show our page served by
our Rust on loopback, the link a loopback WebSocket the page already marks **R** in its own next row (*theory*, not
run). What is left is not ours to write: an `Activity` that hosts views (AndroidX `GameActivity`, an
`AppCompatActivity`, T; whether `NativeActivity`'s taken surface lets a view draw is not read), the UI thread reached
by `runOnUiThread(Runnable)`, an interface a prebuilt proxy implements (jni-min-helper, *read*), and cleartext to
`127.0.0.1` allowed in the manifest or its network-security file (T, *theory*). The page's own route B row already
says "0 if both go through JNI calls and a prebuilt proxy (*theory*)", so Answer 3 and the table disagree.
*Fix:* correct in place: on Android every route can be no Java or Kotlin of ours (*theory*), Java a library or
toolkit ships (GameActivity, a crate's dex, Tauri's wry); the web view's client classes are the simplest way, not the
only one; label what is theory, and carry it to the closing sentence, the plain words and the README line.

## M1 (major): a crate already covers the network's word on Android

netwatcher 0.8.0 (MIT, updated 2026-08-17) lists Android "Watch ✅ … requires extra setup": its 81-line
`NetwatcherSupportAndroid.java` extends `NetworkCallback` (`onAvailable`, `onLost`, `onCapabilitiesChanged`,
`onLinkPropertiesChanged`), its `build.rs` compiles it to dex and `watch_android.rs` loads it with `DexClassLoader`
from the app's cache directory; the context comes from `ndk-context` (*read*). It also watches on iOS. So "none if we
take a crate's prebuilt bytecode" is not only the PendingIntent route through jni-min-helper (*theory*): a crate does
exactly this need. Scope: it reports interface and address changes over all networks, not the default network's
change our core re-dials on; a trial says whether that is enough. *Fix:* name it in Answer 4, §1.1 and §2.

## Minors

* m1: Tauri's counts are of `dev`, which is 3.0 (crates 3.0.0-alpha.7; stable 2.13.1), while the page quotes v2's
  docs: say which. Recounted from the 3.0.0-alpha.7 crates: `MainActivity.kt` 11, `main.mm` 6, `project.yml` 175,
  `ios-api/Sources` Swift 831 (all equal); `mobile/android` Kotlin 2 345 without tests (the page: 2 279) and the
  template's Kotlin and `.kts` 297 with `buildSrc` (the page: 170): name what each count includes.
* m2: §1.2's "safe areas, rotation" row can drop its *theory*: `safeAreaInsets` and `viewWillTransitionToSize:` are bound in objc2-ui-kit 0.3.2 (*read* above).

Not merged (the row's table line). The fix row and its review are appended to `docs/queue-measure-2026-12-22.md`.
