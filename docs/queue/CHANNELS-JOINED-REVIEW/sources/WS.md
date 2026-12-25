# WS source check: docs/app/evidence/routes-wide-search.md (commit eaa5ac374)

Fetched 2026-12-25 with curl and stripped to text. Raw copies are in `rev/src/`. One source, Servo #43779, could only
be read through WebFetch, which returns a model's extract (curl and api.github.com both got 403).

## A. Absence and "only" claims

| # | claim (WS:line) | source | verdict | verbatim |
|---|---|---|---|---|
| 1 | Servo has no WebTransport, "Implement WebTransport" open (92, 231, 272) | https://github.com/servo/servo/issues/43779 | SAYS IT (WebFetch extract only. curl: 403 "GitHub access to this repository is not enabled for this session") | title "Implement WebTransport", state Open, "I don't think this is a straightforward task and requires deep knowledge of HTTP 3 to make it work?" (WS drops the "to make it work?" tail) |
| 2 | Embedded Chromium on Android: none maintained, WebLayer (81) | chromium.googlesource.com …114.0.5735.346/weblayer/README.md | SAYS IT | "Note: The WebLayer API is deprecated as of M108, and WebLayer is being merged" |
| 3 | Crosswalk not developed (83) | raw.githubusercontent.com/crosswalk-project/crosswalk/master/README.md | SAYS IT | "As of February 2017, Crosswalk is not being developed anymore." |
| 4 | CEF only on "Linux, macOS, and Windows" (84) | en.wikipedia.org/wiki/Chromium_Embedded_Framework | SAYS IT in the prose. The infobox also lists OpenHarmony, Oniro and HarmonyOS. None is Android, so the claim stands | "CEF runs on Linux , macOS , and Windows ." / infobox "Windows Linux macOS OpenHarmony Oniro HarmonyOS" |
| 5 | **Valdi's native-view handover not found** (205–206, 256–257, 281) | https://raw.githubusercontent.com/Snapchat/Valdi/main/docs/docs/native-customviews.md (linked from the README WS cites) | **FOUND: CONTRADICTS WS.** The handover is documented: any `UIView` or Android `View`, given through a `ViewFactory` or a class name. Only a GPU or 16-bit view in particular goes unmentioned | l.5 "Valdi supports injecting native views inside of an existing valdi feature through the `<custom-view>` element in TSX. This works on all four platforms: iOS (`UIView`), Android (`View`), macOS (`NSView`), and web (DOM elements)." l.35 `runtime.createViewFactory(MyCustomView::class.java, …)`, l.52 `[runtime makeViewFactoryWithBlock:^UIView *{…`, l.97 `class MyCustomView(context: Context) : FrameLayout(context) {}` |
| 6 | **Skip: a Compose view holding our wgpu surface not found** (192, 242, 281) | https://skip.dev/docs/modules/skip-ui/ (ComposeView section), https://skip.dev/docs/platformcustomization/ | **FOUND (the mechanism): CONTRADICTS "not found how".** Skip documents `ComposeView`, which puts arbitrary Compose content into the SwiftUI tree on Android, Skip Fuse included. A wgpu surface in particular is not shown | "ComposeView to render the ContentComposer in the SwiftUI view tree." / "To embed Google Maps, it utilizes Skip's Android-only ComposeView, which is a native SwiftUI wrapper around a transpiled ContentComposer" |
| 7 | **Godot embedding in a native app not found** (167) | https://godotengine.org/releases/4.6/ | **FOUND: CONTRADICTS WS as worded.** Godot 4.6 ships LibGodot, but for desktop only. On phones the claim still holds | "Godot as a library! … Introducing LibGodot … With the new LibGodot, you can now embed the engine directly into your own applications." / "The initial release supports Linux, Windows, and macOS, and lays the foundation for deeper integrations and expanded platform support in future releases." |
| 8 | Godot `R16` "converted to FORMAT_RF" on mobile (164–165, 238, 276) | docs.godotengine.org …class_image.html | SAYS IT, but conditionally. §3 quotes it right. **§5's table (238) and §6 (276) harden "may" into a fact** | "Due to limited hardware support, it is mainly recommended to be used on desktop or console devices. It may be unsupported on mobile or web, and will consequently be converted to FORMAT_RF ." |
| 9 | **Skia's 16-bit single channel is alpha only** (143–144, 236 "16-bit only as alpha") | https://rust-skia.github.io/doc/skia_safe/enum.ColorType.html | **DOES NOT SAY IT: CONTRADICTED.** The same enum has `R16UNorm` and `R16Float` | "A16UNorm = 23 Single channel data (16 bits) interpreted as alpha. RGB are 0." … "R16Float = 21 Single channel data (16 bits half-float) interpreted as red." … "R16UNorm = 24" |
| 10 | Unity "supports only full-screen rendering"; 80–180 MB (172–173) | docs.unity.com …/unityasa-library | SAYS IT (under "Android and iOS") | "Android and iOS Unity supports only full-screen rendering." / "it retains memory (between 80 and 180 MB) to instantly switch back and run again in the same process" |
| 11 | iOS: no other engine for an app like ours, EU (105–108) | developer.apple.com/support/alternative-browser-engines/ | SAYS IT | "Be distributed solely on iOS and/or iPadOS in the European Union;" / "This doesn't include content embedded within or only obtainable via the app." / "The primary focus of your app while providing in-app browsing must be to provide web browsing functionality." |
| 12 | Same, Japan (109–112) | developer.apple.com/support/alternative-browser-engines-jp | SAYS IT. The quote stops before a parenthetical | "In iOS 26.2 and later…" / "Be distributed solely on iOS in Japan (except for any other jurisdiction … expressly permitted by Apple …)" / "To qualify for the entitlement, your organization must be a browser engine steward. A browser engine steward is an entity with the primary responsibility for operating a distinct web browser engine." |
| 13 | GeckoView: one channel, JSON; no binary channel found (66–70) | source.firefox.dev …/web-extensions.html | SAYS IT in part. The quotes are verbatim, but the page also allows primitive types and limits the APIs to privileged extensions | "The type of message will be JSONObject when the extension sends a javascript object, but could also be a primitive type" / "these APIs are only available when the geckoViewAddons permission is present" / "These permissions are not documented on MDN, and are only available to privileged extensions" |
| 14 | TWA: host has no direct access; channel strings only (116–121) | developer.android.com …trusted-web-activities; developer.chrome.com/docs/android/post-message-twa | SAYS IT | "The host app doesn't have direct access to web content in a Trusted Web Activity or any other kind of web state, like cookies and localStorage" / `onPostMessage ( @NonNull String message , @Nullable Bundle extras )` / "From Chrome 115 Trusted Web Activities (TWA) can send messages using postMessage." |
| 15 | Home Screen web app: no native code, channel "none" (133, 235) | (no source cited. It follows from the definition) | not source-checkable. Theory by construction; WS should label it so | — |
| 16 | Qt licence on iOS not found as current (161) | my own search, doc.qt.io/qt-6/ios.html | Still not found. The page carries no licence text for iOS. A guessed Qt FAQ URL returned 404 | — |
| 17 | WPE: only `evaluateJavascript` found (99) | raw README Igalia/wpe-android | The README has no channel API at all: 0 hits for postMessage, evaluateJavascript, MessageHandler, addJavascriptInterface. So "found: evaluateJavascript" does not come from the README | "The scripts and build have only been tested in Linux." / "`org.wpewebkit.wpeview.WebView` wraps the WPE WebKit browser engine in a reusable…" (both verbatim) |
| 18 | Lynx native modules "can only be used in Background Thread Scripting" (194) | lynxjs.org/guide/use-native-modules.html | SAYS IT | "Currently, native modules can only be used in Background Thread Scripting ." / type table "ArrayBuffer NSData byte[]" |

## B. Other quotes opened (all verbatim and supporting unless noted)

| # | claim (WS:line) | source | verdict |
|---|---|---|---|
| 19 | Valdi README quotes (201–205) | raw Snapchat/Valdi README.md | SAYS IT: "compiles directly to native views on iOS, Android, and macOS—no web views, no JavaScript bridges"; "Write performance-critical code in C++, Swift, Kotlin, or Objective-C with type-safe bindings to TypeScript"; "Use platform-specific views within Valdi layouts via `<custom-view>`"; "1.0 is the first stable release"; "widely used in Snap's production apps for the last 8 years". Unquoted by WS: "The web target remains in beta." |
| 20 | Skip modes (188–191) | skip.dev/docs/modes/ | SAYS IT: "Your Swift is compiled natively for Android using the official Swift SDK for Android"; "it is the mode we recommend for most apps"; "Native Swift on Android has direct access to C and C++ libraries through Swift's built-in interop"; "adds approximately 60 megabytes to your final Android app bundle size" |
| 21 | QRhiTexture R16, createFrom (156–158) | doc.qt.io/qt-6/qrhitexture.html | SAYS IT: "R16 … One component, unsigned normalized 16-bit." / "This allows importing an existing native texture object (which must belong to the same device or sharing context…)" |
| 22 | QQuickRhiItem no guarantees (158–159) | doc.qt.io/qt-6/qquickrhiitem.html | SAYS IT: "There are no source or binary compatibility guarantees for these classes" |
| 23 | Servo WebView API, platforms (87–88) | servo.org | SAYS IT: "Servo provides a WebView API so other applications can use it to embed web content." / "including Windows, macOS, Linux, Android, and OpenHarmony" |
| 24 | Servo 0.9.0 embedding API; WebGL (89, 231) | servo.org/blog/2026/12/11/servo-0.9.0-release/ | SAYS IT: "These are the most important changes in the Servo embedding API in this release" / "WebGL 2 : 3D scenes … render much closer to other browsers". No mention of WebTransport |
| 25 | wgpu 16-bit norm "native only" (149) | docs.rs/wgpu Features | SAYS IT: "TEXTURE_FORMAT_16BIT_NORM … Enables normalized 16-bit texture formats … This is a native only feature." |
| 26 | Slint gray8, wgpu import feature (152–153) | docs.rs/slint Image | SAYS IT: "a single grayscale luminance value encoded as u8"; "may be removed or changed in future minor releases". Fragment check only; the whole quote was not checked |
| 27 | Safari 26.4 WebTransport (130–131) | webkit.org/blog/17862 | SAYS IT: "Safari 26.4 adds support for WebTransport" … "It runs over HTTP/3 and QUIC, providing multiple streams" |

## C. routes-by-channel.md (RBC) cells citing *WS*

| RBC line | cell | WS says? | mismatch |
|---|---|---|---|
| 34 | row label "**K-f2**, the Home Screen web app" | WS:114 "Trusted Web Activity (Android; K-f2 in *RC*)". The Home Screen web app (WS:125) has no K label | **MISLABEL**: K-f2 is the TWA. The row merges TWA and the iOS Home Screen web app under one name |
| 34 | "Chrome's `postMessage`, strings; none on iOS" | §2 l.120–121 (TWA, `onPostMessage(@NonNull String…)`); §5 l.235 Home Screen "none" | true of TWA (Android) and of the Home Screen app (iOS), but the label names only the Home Screen app |
| 34 | "Chrome's, WebKit's"; "no; no native part at all" | §5 l.234–235 | supported |
| 43 | "Skia, SDL3 below wgpu" | §3 l.145 "Not better than wgpu", l.179 "as Skia, below wgpu for us" | supported by WS, but WS's Skia basis (alpha-only 16-bit) is wrong at the source (#9) |
| 46 | Valdi "C++, Swift or Kotlin bindings"; `<custom-view>` (theory, handover **not found**) | §3 l.202–206, §6 l.256–257 | matches WS; **the source contradicts "handover not found"** (#5) |
| 46 | frame through a script: "none (theory)" | not stated for Valdi in §3 or §5 | derived, not in the cited section |
| 47 | Skip "Swift's C import"; wgpu view **not found** how; +60 MB | §3 l.190–192 ("C interop"), §5 l.242 | matches WS; **the source contradicts "not found"** (#6, ComposeView) |
| 48 | Lynx "`ArrayBuffer` → `byte[]` (copies, *theory*)" | §5 l.243 "`ArrayBuffer` → `byte[]`"; §3 l.195 "maps to `NSData` or `byte[]`… a copy (*theory*)" | the copy is theory in §3, but RBC cites only §5; the iOS mapping (`NSData`) is dropped |
| 48 | "a custom element" | §5 l.243 "our view as a custom element (*theory*)" | **RBC drops the *theory* label** |
| 48 | frame through: "none" | §3 l.197 "The frames need not enter its JavaScript … (*theory*)" | the *theory* label is dropped, and §3 is not cited |
| 49 | Qt/Godot "C ABI, GDExtension" | §3 l.162 "Our Rust through a C ABI (*theory*)"; l.165 GDExtension (source) | the Qt half's *theory* label is dropped |
| 49 | "`R16` with native import" | §5 l.237 (Qt) | supported, Qt only |
| 49 | "Godot converts it to float on mobile" | §5 l.238 "`R16` converted to float on mobile" | matches §5, but **§5 overstates the source**: Godot says it "may be unsupported on mobile … and will consequently be converted" (#8) |
| 49 | link inside the app "no" (Godot) | — | Godot embedding: LibGodot exists, desktop only (#7). Godot can only be the whole app on a phone |
| 51–54 | Fall paragraph | §6 l.262–273, l.275 | all five falls match WS §6 (BrowserEngineKit, Chromium "none maintained", Unity "full screen only, 80–180 MB", Servo, server); "GeckoView and WPE … no gain" matches l.275 |
| 114–118 | §3 Valdi/Skip paragraph | §6 l.254–260 | Valdi's "no link" = WS "no bridge", supported. "native-view handover … **not found**" matches WS, **but the source has it** (#5): RBC's "reading Valdi's custom-view page for a GPU surface is the step before any trial" is half done, since the page exists and documents UIView/View injection. "Skip matters only if one SwiftUI code for both phones is wanted" ≠ WS l.259 "It matters if iOS is the first platform": a paraphrase that changes the condition |

## Most valuable results
1. Valdi's custom-view handover IS documented (`docs/docs/native-customviews.md`: UIView / Android View via ViewFactory).
2. Skip IS documented to embed arbitrary Compose in SwiftUI (`ComposeView`), Fuse mode included.
3. Godot as a library exists (LibGodot, 4.6), desktop only.
4. Skia has `R16UNorm` and `R16Float` (red), so "16-bit only as alpha" is wrong.
5. Godot's R16→RF on mobile is "may", not "does" (WS §5/§6, RBC l.49).
6. RBC l.34 labels K-f2 as the Home Screen web app; in WS, K-f2 is the TWA.
