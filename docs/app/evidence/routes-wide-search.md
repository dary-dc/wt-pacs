# The app routes nobody here had listed, searched wide

*Written 2026-12-25 by one session at the owner's word: "we might even need to consider or search for other app
routes". **Reading only: nothing was built or run for this page.** Labels: **source** (a vendor's or project's own page,
quoted, fetched 2026-12-25 unless dated otherwise), **read** (our code, `claude/page-native-channels` `230602b40`),
**theory** (reasoned, not checked), **not found** (searched, no source says it). It repeats nothing that
[`routes-without-a-link.md`](routes-without-a-link.md) (*RL*), [`features-by-route.md`](features-by-route.md) (*FR*),
[`ways-into-an-app.md`](ways-into-an-app.md) (*WA*) or [`routes-compared.md`](routes-compared.md) (*RC*) hold; the
present routes keep their *RC* §1 labels (K-a … K-i, N-rn, N-fl, N-co, N-ma, N-ru, N-pl, N-js). Every quote was
re-read against its page by a second fetch; the fetch tool returns a model's extract of the page, so a quote is as
exact as that extract.*

**Decides:** which routes outside *RC*'s list deserve the owner's look beside the present ones, and which fall.

## What our code needs of a route (read)

The page paints a 16-bit gray frame as a WebGL2 `R16UI` texture with `RED_INTEGER` (`client/paint/paint-worker.js`);
the Rust painter does the same with `wgpu::TextureFormat::R16Uint`, `R8Uint` for 8-bit
(`client/native/src/paint.rs:193`). So a drawing layer must take an unsigned 16-bit single-channel texture of our own,
or a float one, with our own shader. Our own QUIC with migration means quinn (or the system's QUIC) in the app's
process with a UDP socket; it is available to any route whose native code is ours (*theory*, *WA* §5.7–5.11), and
to no route where only the page talks to the network. The page is 5 829 lines and the Rust session, decoders and
painter 3 287 (`client/native/src`, *read*; *RC* row K-a for the page's count).

## 1. First, what medical viewers and picture-heavy apps took, by their own word

**No open-source medical viewer ships a phone app on a framework by its own word; all of them run in the phone's
browser.** DWV: "can be run on any platform that provides a modern browser (laptop, tablet, phone and even modern
TVs)" ([README](https://github.com/ivmartel/dwv)). VolView: "designed to run on any web browser: from the one on your
phone to the one running on your most powerful workstations" ([README](https://github.com/kitware/volview)). OHIF's
developers point a mobile app at web views: "try to load OHIF viewer through webviews"
([forum, 2022-09](https://community.ohif.org/t/ohif-on-mobile-app/478)), and the web view's memory is a known wall on
iOS: "Now my webpage with more than 300 dicom image files would refresh constantly because of exceeding the memory
limit of iOS", answered by an OHIF developer "This is a known issue"
([forum, 2023-10](https://community.ohif.org/t/ios-memory-limit-problem/1086)). Orthanc's Stone says its library "can
be embedded into traditional native or mobile applications" ([page](https://orthanc-server.com/static.php?page=stone))
and lists a "viewer for mobile devices" as a future plan
([book](https://orthanc.uclouvain.be/book/plugins/stone-webviewer.html)). 3D Slicer has none: "compiling it for a
mobile OS is a totally different league"; "Slicer can be run and accessed from the cloud or from a remote desktop
solution" ([forum, 2025-05](https://discourse.slicer.org/t/using-customized-3d-slicer-on-mobile-devices-app-or-web-hosting/42772)).
Weasis, MicroDicom, Ginkgo CADx: **not found** on phones. The App Store DICOM viewers (OsiriX HD, Horos Mobile, IDV,
mRay) are iOS apps that name no stack; OsiriX HD's manual: "OsiriX HD is an application written for iOS devices",
"OsiriX HD cannot display images greater than 1800 x 1800 pixels" ([manual](https://www.osirix-viewer.com/Manual)).

**Picture-heavy apps have moved to native screens, often over a shared core.** Discord (2026-11): "Discord's mobile app
rewrite drops React Native, instead directly leveraging native iOS and Android views and reusing a common Rust core"
([InfoQ](https://infoq.com/news/2026/11/discord-rust-rewrite-gpui-zed)). Shopify (2026-09): "We are going to migrate
all our mobile apps to Swift and Kotlin using AI throughout the process", "because agents have reduced the advantages
of sharing implementation" ([blog](https://shopify.engineering/back-to-native)). Dropbox (2019) dropped its shared C++:
"We have now completely backed off from this strategy in favor of using each platforms' native languages"
([blog](https://dropbox.tech/mobile/the-not-so-hidden-cost-of-sharing-code-between-ios-and-android)). Snapchat: Valdi
(§3). Canva, the other way: "much of Canva's mobile product runs as a web application inside a native app shell",
"moving towards a hybrid architecture built around React and React Native" (a job posting on an aggregator, 2026, not Canva's own page). Procreate: "Built
entirely with Metal" ([2017](https://procreate.com/insight/2017/meet-procreate-4)). Photoshop on iPad "shares the same
code base as its desktop counterpart" ([2018](https://blog.adobe.com/en/publish/2018/10/15/adobe-photoshop-aero-gemini-dimension-photoshop-cc)).
Lightroom, Pinterest, Google Photos' Android: **not found**.

So the field's routes are the present ones: the page in a browser or web view (K-f, K-e), and native screens over a
shared core (N-pl, Discord's form). The search adds two not in *RC*: **Valdi**, and **drawing on a server and
streaming the picture** (Slicer's answer, §4).

## 2. An engine other than the system's, and the installed web app

**GeckoView (Android).** Mozilla's engine as a library, a WebView-like API (`GeckoRuntime`, `GeckoSession`): "GeckoRuntime
can only be initialized once per process" ([quick start](https://source.firefox.dev/docs/mobile/android/geckoview/consumer/geckoview-quick-start.html)).
Its one page-to-app channel is a web extension's port, JSON: "`connectNative` returns a runtime.Port that can be used
to send messages to the app", "The type of message will be JSONObject when the extension sends a javascript object",
and "Content scripts can access these messaging APIs if the nativeMessagingFromContent permission is present"
([web extensions](https://source.firefox.dev/docs/mobile/android/geckoview/consumer/web-extensions.html)): no binary
channel **found**. Network: Firefox's WebTransport ("[Affects Firefox for Android]: yes",
[bug 1818754](https://bugzilla.mozilla.org/show_bug.cgi?id=1818754)), but "WebTransport connection rejected using
self-signed certificates" is reopened ([meta bug 1709355](https://bugzilla.mozilla.org/show_bug.cgi?id=1709355));
migration in it **not found**. WebGL2 `R16UI` as in Firefox (*theory*); WebGPU on Android "in progress"
([web.dev](https://web.dev/blog/webgpu-supported-major-browsers)). Its size in an app: **not found**. Mozilla, three
channels. Ours kept: the whole page; it adds a second engine to test beside the system WebView, and iOS has no such
route (below).

**An embedded Chromium (Android).** **None maintained as a library for one app.** Chromium's WebView build installs as
the device's provider ("load a WebView implementation from this APK",
[build docs](https://chromium.googlesource.com/chromium/src/+/HEAD/android_webview/docs/build-instructions.md)); "The
WebLayer API is deprecated as of M108" ([README](https://chromium.googlesource.com/chromium/src/+show/refs/tags/114.0.5735.346/weblayer/README.md));
Crosswalk: "As of February 2017, Crosswalk is not being developed anymore"
([repo](https://github.com/crosswalk-project/crosswalk)); CEF runs on "Linux, macOS, and Windows"
([Wikipedia](https://en.wikipedia.org/wiki/Chromium_Embedded_Framework), not CEF's own page). The system WebView is
already Chromium, updated by the store (*FR*), so nothing is lost by its absence.

**Servo (Android).** "Servo provides a WebView API so other applications can use it to embed web content", on
"Windows, macOS, Linux, Android, and OpenHarmony" ([servo.org](https://servo.org/)); 0.9.0, 2026-12-11, still lists
"the most important changes in the Servo embedding API in this release"
([blog](https://servo.org/blog/2026/12/11/servo-0.9.0-release/)): its API moves each release. WebTransport: "Implement
WebTransport", open, "I don't think this is a straightforward task and requires deep knowledge of HTTP 3"
([#43779](https://github.com/servo/servo/issues/43779)); our page's transport does not run in it. It is Rust, so our
core could link beside it (*theory*). Linux Foundation Europe.

**WPE WebKit on Android (the search brought it up).** Igalia's "WPE WebKit port for Android",
`org.wpewebkit.wpeview.WebView` "wraps the WPE WebKit browser engine in a reusable Android library"; arm64 and x86_64,
LGPL-2.1; "The scripts and build have only been tested in Linux" ([repo](https://github.com/Igalia/wpe-android)). A
prototype aiming at API 30 in 2024 ([blog](https://blogs.igalia.com/jani/bringing-webkit-back-to-android-progress-and-perspectives/));
page-to-app channel found: `evaluateJavascript` only. Its one interest: the same engine family as iOS on both
platforms (*theory*); not a product's yet.

**BrowserEngineKit and other engines on iOS.** Apple's rule: "Apps that browse the web must use the appropriate WebKit
framework and WebKit JavaScript. You may apply for an entitlement to use an alternative web browser engine in your app.
Learn more about these entitlements for the EU and Japan" ([2.5.6](https://developer.apple.com/app-store/review/guidelines/)).
EU: the app must "Be distributed solely on iOS and/or iPadOS in the European Union"; "In-app browsing is the display of
content dynamically from the web that would be accessible and work within a web browser app. This doesn't include
content embedded within or only obtainable via the app"; "The primary focus of your app while providing in-app browsing
must be to provide web browsing functionality" ([EU page](https://developer.apple.com/support/alternative-browser-engines/)).
Japan (*WA* had not read it), "In iOS 26.2 and later": the same two forms, "Be distributed solely on iOS in Japan", and
"To qualify for the entitlement, your organization must be a browser engine steward. A browser engine steward is an
entity with the primary responsibility for operating a distinct web browser engine"
([Japan page](https://developer.apple.com/support/alternative-browser-engines-jp)). **Falls** (§6).

**Trusted Web Activity (Android; K-f2 in *RC*).** What it changes in network and memory: content is "rendered by the
user's browser, in exactly the same way as a user would see it in their browser except they are run fullscreen";
"Browsers are also updated independent of Android and your app. That saves on APK size"; "The host app doesn't have
direct access to web content… or any other kind of web state, like cookies and localStorage"
([developer.android.com](https://developer.android.com/develop/ui/views/layout/webapps/trusted-web-activities)). So
the network is Chrome's (its WebTransport; migration as in Chrome, *RL* §4), and the engine's memory is the browser's
process, not the app's (*theory*: the page names no process; **not found**). The one channel is strings:
`onPostMessage(@NonNull String message, …)`, Chrome 115+ ([Chrome docs](https://developer.chrome.com/docs/android/post-message-twa)).
A TWA is the browser product in an icon: no native part to hold a connection; the app adds a store listing, nothing
the reader's wait gains (*theory*).

**Home Screen web app (iOS).** Same WebKit as Safari, storage as Safari's: "the same origin quota and overall quota as
when it is opened in a browser app", and `persist()` "grants a request based on heuristics like whether the website is
opened as a Home Screen Web App" ([WebKit](https://webkit.org/blog/14403/updates-to-storage-policy/)); "Web
applications added to the home screen are not part of Safari and thus have their own counter of days of use"
([WebKit](https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/)); push since iOS 16.4
([WebKit](https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/)). Network: "Safari 26.4 adds support
for WebTransport… It runs over HTTP/3 and QUIC" ([WebKit](https://webkit.org/blog/17862/webkit-features-for-safari-26-4/)),
so our transport runs there as in Safari, re-dialling at a change (*theory*, *RL* §4). Memory: the page's own, under the
limit OHIF meets (§1); a limit for Home Screen apps apart from Safari's: **not found**. No native code at all. It is
the browser product, installed; it keeps every line of the page and adds none.

## 3. A drawing layer, or a language, under our Rust core

Each of these keeps the Rust session, decoders and network (so our QUIC with migration runs, *theory*) and replaces
the page's screens and, for some, its paint.

**Skia, called directly** (rust-skia, MIT): "Cross compilation to Android is supported for targeting 64 bit ARM and
Intel x86 architectures"; iOS "targeting the iOS simulator" and arm64 devices ([repo](https://github.com/rust-skia/rust-skia)).
Its 16-bit single channels include red, not only alpha: rust-skia's `ColorType` lists `A16UNorm`, `R16UNorm` and
`R16Float`, "Single channel data (16 bits half-float) interpreted as red" ([docs](https://rust-skia.github.io/doc/skia_safe/enum.ColorType.html)),
and Skia's `kR16_unorm_SkColorType` is "Single channel data (16 bits) interpreted as red. G and B are forced to 0,
alpha is forced to opaque" (google/skia `include/core/SkColorType.h`, main, fetched 2026-12-25). *Corrected
2026-12-25:* this said alpha only. Our gray frame would still need its own shader for the window (*theory*). A drawing
library, no widgets, no accessibility: every screen ours. Not better than wgpu, which N-ru already paints with.

**wgpu** (already N-ru's and K-h's painter; the facts that bound it): Vulkan on Android, Metal on iOS
([repo](https://github.com/gfx-rs/wgpu)); our `R16Uint` is a core format (*read*, `paint.rs:193`); filterable 16-bit
norm is "a native only feature" behind `TEXTURE_FORMAT_16BIT_NORM` ([docs](https://docs.rs/wgpu/latest/wgpu/struct.Features.html)).

**Slint** (N-ru's screens in *RC*): iOS "the iOS tech-preview" in 1.12 ([2025-06](https://slint.dev/blog/slint-1.12-released));
its images are 8-bit (`from_gray8`, "a single grayscale luminance value encoded as u8"), and a `wgpu::Texture` import
sits behind features that "may change in future minor releases" ([docs](https://docs.rs/slint/latest/slint/struct.Image.html)):
our 16-bit frame stays in our own wgpu texture.

**Qt (Qt Quick, C++).** Its render layer takes our format: `R16` "One component, unsigned normalized 16-bit", `R16F`,
`R32F`, and `createFrom()` "allows importing an existing native texture object"
([QRhiTexture](https://doc.qt.io/qt-6/qrhitexture.html)); but "There are no source or binary compatibility guarantees
for these classes" ([QQuickRhiItem](https://doc.qt.io/qt-6/qquickrhiitem.html)). Android's package "is the largest in
size" of Qt's platforms ([Qt blog, 2025-06](https://www.qt.io/blog/reducing-binary-size-of-qt-applications-part-3-more-platforms)).
Licence on iOS: only a page the Qt wiki itself calls "really really old" found: **not found** as current. Our Rust
through a C ABI (*theory*). Screens in QML, a second UI language.

**Godot.** A game engine; `FORMAT_R16` "may be unsupported on mobile or web, and will consequently be converted to
FORMAT_RF" ([Image](https://docs.godotengine.org/en/stable/classes/class_image.html)); Rust through GDExtension
on iOS ([godot-rust](https://godot-rust.github.io/book/toolchain/export-mac-and-ios.html)). Screens in its own editor's
scenes; text input and accessibility as a game's (**not found**). Embedding it in a native app: LibGodot does it, "you
can now embed the engine directly into your own applications", but "The initial release supports Linux, Windows, and
macOS" ([4.6](https://godotengine.org/releases/4.6/), fetched 2026-12-25): not on a phone. *Corrected 2026-12-25:*
this said **not found**.

**Unity.** `R16` "Single channel (R) texture format, 16-bits unsigned integer"
([TextureFormat](https://docs.unity.com/en-us/engine/current/script-reference/unityengine/textureformat)); our Metal
or Vulkan texture by `CreateExternalTexture` ([docs](https://docs.unity.com/en-us/engine/current/script-reference/unityengine/texture2d/createexternaltexture)).
As a part of an app: "Unity supports only full-screen rendering", and after unloading "it retains memory (between 80
and 180 MB)" ([Unity as a Library](https://docs.unity.com/en-us/engine/current/manual/platform-specific/cross-platform-features/unityasa-library)).
**Falls** for a part (§6); a whole app in Unity is a game engine's UI for a medical viewer, licence and size **not
checked**.

**SDL3's GPU layer (the search brought it up).** Has `R16_UNORM`, `R16_FLOAT`, `R32_FLOAT`, but "Texture format
support varies depending on driver, hardware, and usage flags" ([wiki](https://wiki.libsdl.org/SDL3/SDL_GPUTextureFormat)).
No widgets: as Skia, below wgpu for us.

**Swift on Android.** Swift 6.3 (2026-03) is "the first official release of the Swift SDK for Android", with Swift
Java "to integrate Swift code into existing Android applications written in Kotlin/Java"
([swift.org](https://swift.org/blog/swift-6.3-released/)). No UI: Android's screens stay Kotlin. What it changes: an
iOS app's Swift logic (a Network.framework part excepted) could run on Android too; our core is Rust already, so
it adds a second shared language (*theory*).

**Skip (Swift and SwiftUI on Android).** "Skip is now completely free and open source" ([2026-01](https://skip.dev/blog/skip-is-free/));
its native mode: "Your Swift is compiled natively for Android using the official Swift SDK for Android", "the mode we
recommend for most apps", "Native Swift on Android has direct access to C and C++ libraries through Swift's built-in
interop", and it "adds approximately 60 megabytes to your final Android app bundle size"
([modes](https://skip.dev/docs/modes/)). One SwiftUI screen code for both, our Rust under it through C. Compose code
sits in its SwiftUI tree: "ComposeView is an Android-only SwiftUI view that you can use to embed Compose directly into
your SwiftUI view tree" ([skip-ui](https://skip.dev/docs/modules/skip-ui/), fetched 2026-12-25), so a Compose view
holding our `SurfaceView` would sit there (*theory*); a wgpu surface in it is not shown. *Corrected 2026-12-25:* this
said the handover was **not found**; the page above documents it.

**Lynx (ByteDance).** JavaScript screens on native views; "native modules can only be used in Background Thread
Scripting", and an `ArrayBuffer` maps to `NSData` or `byte[]` ([modules](https://lynxjs.org/guide/use-native-modules.html)),
a copy (*theory*); a native view by a custom element that "needs to inherit from LynxUI"
([custom element](https://lynxjs.org/guide/custom-native-component.html)). The frames need not enter its JavaScript:
our wgpu view as that element (*theory*). Its "custom renderer" "yet to come" ([2025-03](https://lynxjs.org/blog/lynx-unlock-native-for-more.html)).
Our page's code does not run in it (it is not a browser).

**Valdi (Snap, MIT; the search's find).** "compiles directly to native views on iOS, Android, and macOS—no web views,
no JavaScript bridges"; "Write performance-critical code in C++, Swift, Kotlin, or Objective-C with type-safe bindings
to TypeScript"; "Use platform-specific views within Valdi layouts via `<custom-view>`"; "1.0 is the first stable
release"; "Valdi has been widely used in Snap's production apps for the last 8 years"
([repo](https://github.com/Snapchat/Valdi)). Screens in TypeScript, our language, but written again against its
components, not the DOM; our core through C++ bindings; our wgpu view as a `<custom-view>`, which takes a native view:
"Valdi supports injecting native views inside of an existing valdi feature through the `<custom-view>` element in TSX.
This works on all four platforms: iOS (`UIView`), Android (`View`), macOS (`NSView`), and web (DOM elements)."
([custom views](https://github.com/Snapchat/Valdi/blob/main/docs/docs/native-customviews.md), fetched 2026-12-25). A
GPU surface in it (a `CAMetalLayer`-backed `UIView`, a `SurfaceView`) is not shown: that it works is *theory*. One
maintainer company, open since 2025-11.

**Kotlin/Native** (N-co's iOS half in *RC*): "The C libraries import is in Beta"; objects "could be pinned... pointers
to such objects' inner data could be passed to C functions" ([cinterop](https://kotlinlang.org/docs/native-c-interop.html));
Swift export "is currently in Beta" ([docs](https://kotlinlang.org/docs/native-swift-export.html)). Nothing past N-co.

**Others the search brought up, not new routes for us:** Makepad and Blitz (Dioxus; "currently in a beta state", iOS
not listed, [repo](https://github.com/DioxusLabs/blitz)) are N-ru's form with another toolkit; Bevy, a game engine as
Godot; Xamarin: "Xamarin support ended on May 1, 2024" ([policy](https://dotnet.microsoft.com/en-us/platform/support/policy/xamarin)), so N-ma is MAUI only.

## 4. Drawing on the server and streaming the picture (the search's other find)

Slicer's answer for phones: render remotely, stream the picture (§1; Kitware's trame). The phone runs a video or image
stream, no decoder of ours, no 16-bit texture: the reader sees the server's 8-bit render (*theory*). It reverses this
product's design (exact frames to the reader's GPU, the server a store), costs the server a GPU per reader, and
needs the network for every gesture: **not a route for this product** by its goal (*README* §The goal: "its frames are
exact as today"), named here so it is not searched again.

## 5. One line a route

| route | how | page ↔ native channel | our QUIC with migration | decode, paint, bit depth | state, maintainer | our code kept |
| --- | --- | --- | --- | --- | --- | --- |
| GeckoView, Android | Gecko as a library | a web extension's port, JSON | the page's WebTransport (self-signed refused, bug reopened); our part could link (*theory*) | the page's WASM and WebGL2 `R16UI` (*theory*) | stable, Mozilla | all the page; a second engine on Android only |
| embedded Chromium, Android | — | — | — | — | **none maintained** | — |
| Servo, Android | Rust engine as a library | embedder API, changes each release | no WebTransport (#43779 open); our Rust beside it (*theory*) | WebGL "much closer to other browsers" (0.9.0) | 0.9, Linux Foundation Europe | the page, if it runs; not shown |
| WPE WebKit, Android | WebKit as a library | `evaluateJavascript` found | **not found** | **not found** | prototype, Igalia | the page |
| BrowserEngineKit, iOS | another engine | — | — | — | **falls** (§6) | — |
| Trusted Web Activity (K-f2) | the page in Chrome | `postMessage`, strings | Chrome's WebTransport, re-dials | Chrome's | stable, Google | all; no native part |
| Home Screen web app, iOS | the page in WebKit, installed | none | Safari's WebTransport (26.4), re-dials | WebKit's | stable, Apple | all; no native part |
| Skia + our core | Rust draws with Skia | none (one language) | yes (*theory*) | our decoder; 16-bit red (`R16UNorm`, `R16Float`) | stable, Google | the core; every screen |
| Qt Quick + our core | QML screens, C ABI | none | yes (*theory*) | our decoder; `R16`, native texture import | stable; RHI items unguaranteed | the core; screens in QML |
| Godot + our core | game engine, GDExtension | none | yes (*theory*) | `R16` "may be unsupported on mobile", then converted to float | stable, Godot Foundation | the core; screens as scenes |
| Unity + our core | game engine | none | yes (*theory*) | `R16`, external Metal/Vulkan texture | stable; full-screen only as a library | the core; screens in C# |
| SDL3 GPU + our core | GPU layer, no widgets | none | yes (*theory*) | `R16_UNORM` not universal | stable, SDL | the core; every screen |
| Swift on Android | Swift beside Kotlin | Swift Java | yes, our Rust (*theory*) | as N-co | official since Swift 6.3 | the core; Kotlin screens |
| Skip (Fuse) | SwiftUI on both | Swift's C interop | yes (*theory*) | our wgpu view in a `ComposeView` on Android (*source*); there it is Compose's own `AndroidView` (§7) | open source, Skip | the core; SwiftUI screens; +60 MB on Android |
| Lynx | JS screens, native views | native modules, `ArrayBuffer` → `byte[]` | yes, in a native module (*theory*) | our view as a custom element (*theory*) | production, ByteDance | the core; screens again in its JS |
| Valdi | TypeScript compiled to native views | C++/Swift/Kotlin bindings | yes (*theory*) | our view as `<custom-view>`, a `UIView` or `View` (*source*); a GPU surface in it read, not run (§7) | 1.0 stable, Snap | the core; screens again in TypeScript |
| server renders, streams | video to the phone | none | — | the server's 8-bit render | Kitware's trame | none of the client: **out by goal** |

## 6. What the owner should look at, and what falls

**Three beside the present ones** (*theory*, ranked by what of today's design survives, phones first; nothing measured):

1. **Native screens per platform over our Rust core, the form the field converged on** (Discord's words, §1). It is
   *RC*'s N-pl; the search gives it a production precedent with a Rust core in 2026, and two more large apps moving to
   Swift and Kotlin. It is not new; what is new is that it is now the field's answer, not an outlier.
2. **Valdi.** The one new route with screens in TypeScript, no web view and no bridge, a stable 1.0 from a company that
   ran it eight years in production, and a native-view slot for our wgpu painter. It would let the screens be one code
   in our language without a web engine's memory; it does not run the page's DOM code. Its native-view handover is
   documented, a `UIView` or `View` in a `<custom-view>` (§3; *corrected 2026-12-25*, this said **not found**); whether
   a Metal or Surface view in it works was unread; read at its source (§7), nothing stops it, a trial of behaviour is next.
3. **Skip with Swift on Android.** One SwiftUI screen code, native on Android since Swift 6.3, C interop for our core,
   at +60 MB on Android. It matters if iOS is the first platform (*RL*, not confirmed): the iPhone app's screens would
   serve Android too.

**Fall by a hard fact:**

* **BrowserEngineKit and any other engine on iOS**: a viewer whose pictures are "content embedded within or only
  obtainable via the app" is not "in-app browsing"; the app's "primary focus" must be "web browsing functionality";
  the app must "Be distributed solely" in the EU or in Japan; in Japan the maker "must be a browser engine steward"
  (Apple, §2).
* **An embedded Chromium on Android**: none is maintained; "The WebLayer API is deprecated as of M108"; "Crosswalk is
  not being developed anymore" (§2).
* **Unity as a part of an app**: "Unity supports only full-screen rendering", and it "retains memory (between 80 and
  180 MB)" once unloaded (§3).
* **Servo with our page**: our transport is WebTransport, and "Implement WebTransport" is open (§2).
* **Drawing on the server**: frames not exact, against the goal (§4).

Not falling, but no gain found over a present route: GeckoView (Android only, JSON channel, self-signed WebTransport
refused), WPE (a prototype), Skia and SDL3 (below wgpu), Slint (8-bit images), Godot (`R16` may be converted to float on mobile; no embedding on phones), Qt
(unguaranteed render items, a second UI language), Lynx (copies its buffers, *theory*; Valdi does the same job with stable
bindings), Kotlin/Native (N-co). TWA and the Home Screen web app are the browser product installed: they add nothing
to the reader's wait and keep the browser's re-dial.

**Not found, to read next:** GeckoView's size and process; a Home Screen web app's memory limit; Qt's current iOS licence;
Valdi's open issues on custom views (§7: its tracker not read).

## 7. Valdi's `<custom-view>` and Skip's `ComposeView`, read at their source

*Added 2026-12-25 by one session (the app-routes questions). Source read in a clone, not fetched: Snapchat/Valdi at
`2b02652b8` (main, 2026-12-25; tag `1.0.0` is 2026-11-30) and skiptools/skip-ui at `ff3af4936` (main, 2026-12-24).
Labels as above; **source** here means a file and line at those commits. Nothing was built or run.*

**Decides:** whether Valdi goes to a trial or falls. **Verdict: it stands, to a trial of behaviour** (*derived*, below);
no cell read makes it fall. What would have made it fall, each checked: a native view Valdi recycles with no hook (it
does not, item 1), a tree that never hands a touch to a native view (it does, through one interface, item 2), no way
from its screens to a Rust library (there is one, item 3).

1. **Life of a `<custom-view>`.** A `ViewFactory` creates it from our block or constructor
   (`Valdi/docs/docs/native-customviews.md`, "a `viewFactory` … **or** platform class names"). Layout is the platform's:
   on iOS Valdi sets `center` and `bounds` (`valdi/src/valdi/ios/CPPBindings/SCValdiViewTransaction.mm:212–213`), on
   Android `measure` then `layout` only "if (animating || view.parent == null)", else `view.requestLayout()` and the
   parent `ViewGroup` lays it out (`valdi/src/java/com/snap/valdi/ViewRef.kt:98–109`), so a size change reaches
   `layoutSubviews` or `surfaceChanged` as anywhere (*theory*). **Reuse is opt-in on both phones**: iOS recycles only
   a view that answers `willEnqueueIntoValdiPool` with yes (`SCValdiViewTransaction.mm:264`, "allowRecycling = NO"
   otherwise), Android only a `ValdiRecyclableView` (`ViewRef.kt:202`, `isRecyclable() … is ValdiRecyclableView`).
   Our painter's view, not opting in, is destroyed when its element leaves the tree, and its surface with it.
   **Scrolling:** `limitToViewport` is "set to `true` by default" and an element off screen is not inflated
   (`Valdi/docs/docs/performance-view-recycling.md:24–26`): a painter view scrolled out is destroyed and made again
   (*derived*). The viewer's one full-screen view never scrolls; a list of GPU thumbnails would pay a surface per
   entry (*theory*). **A GPU surface in the tree exists in Valdi's own code:** on Android, Valdi's `AnimatedImageView`
   is a recyclable view holding a `TextureView` (default) or `SurfaceView` that Skia draws into
   (`views/AnimatedImageView.kt:21–25`, `snapdrawing/SnapDrawingOptions.kt`, `renderMode … = TEXTURE_VIEW`), drawn
   "on a background thread" (`snap_drawing/src/snap_drawing/cpp/Drawing/DrawLooper.hpp:32`). Its pool works around one
   `TextureView` defect: "Texture can fail to render properly if their size doesn't change when removing them from the
   view hierarchy and adding them back later" (`snapdrawing/SurfacePresenterFactory.kt:119–121`), which a view we do
   not recycle never meets (*theory*). **On iOS too** a `CAMetalLayer` view sits in Valdi's own tree (*source*;
   *corrected 2026-12-25*: this said none did, refuted by these lines): `SCValdiMetalSurfaceView`'s `+layerClass` returns
   "[CAMetalLayer class]" (`valdi/src/valdi/ios/SnapDrawing/SCValdiSurfacePresenterView.m:12–24`), and `<animatedimage>`
   holds an `SCSnapDrawingAnimatedImageView` (`valdi/src/valdi/ios/Views/SCValdiAnimatedContentView.mm:35`), an
   `SCSnapDrawingUIView` (`SnapDrawing/AnimatedImage/SCSnapDrawingAnimatedImageView.h:11`) presenting through that
   surface (`SnapDrawing/SCSnapDrawingUIView.mm:18–28, 59`). **`SurfaceView` against `TextureView`:** Valdi
   chooses neither for us; both are ordinary children of its `ViewGroup` (*read*: nothing in the Android backend
   special-cases either); its own default is `TextureView`. All of this is Valdi's default Android backend:
   `shouldUseSnapDrawingRenderBackend` is false unless SnapDrawing is requested or set as default
   (`ValdiViewLoaderManager.kt:463–477`), and with SnapDrawing touches go to `snapDrawingContainerView`
   (`views/ValdiRootView.kt:362–371`). *Refuted if* the trial's surface is lost on a re-layout or
   draws black after a rotation.
2. **Who draws, and the gestures.** Valdi's view work runs on the main thread; its TypeScript runs on one JavaScript
   thread ("All TypeScript function calls are dispatched to the JavaScript thread", `Valdi/docs/docs/native-bindings.md:539`).
   Valdi never draws into our view: our render thread presents to the surface as today (*theory*, the platforms'
   rule). **iOS:** Valdi uses UIKit's own recognisers (`Valdi/docs/docs/core-touches.md:6`). *Corrected 2026-12-25*: this
   said its tree overrides no `hitTest:` but in two text views; `git grep -ln "hitTest:(CGPoint)"` finds ten implementation
   files, Valdi's base view among them. The default is still UIKit's: `SCValdiView` calls `[super hitTest:point
   withEvent:event]` unless `self.valdiHitTest != nil` (`valdi_core/src/valdi_core/ios/valdi_core/SCValdiView.m:40–45`), so a touch
   reaches our `UIView` by UIKit's hit test, no hop into script. An ancestor given a custom hit test is the exception:
   it calls `SCValdiCallHitTestActionWithUIEventAndView(customHitTest, …)` (`UIView+ValdiBase.m:117–127`), a call into
   script on every touch (*source*). **Android:** Valdi's root takes every touch into its own dispatcher and does not call `super`
   (`views/ValdiRootView.kt:356–389`, the default backend); a native view gets the `MotionEvent` only if it implements `ValdiTouchTarget`,
   whose contract reads "This method should call "this.dispatchTouchEvent()" on the underlying view"
   (`views/ValdiTouchTarget.kt`; picked in `touches/TouchDispatcherImpl.kt:152–160`). So: our Kotlin view
   implements one method and receives the event on the main thread, then one hop to our render thread, none through
   script (*derived*). Valdi's own `onDrag`/`onPinch` on the element would instead cost the JavaScript thread and a
   call back to native: two thread hops a move (*derived*). *Refuted if* a pinch on the trial's view reaches Valdi's
   recognisers or a parent scroll first.
3. **Rust.** Valdi generates Rust bindings itself: "Declare the module with `valdi_rust_module` to generate a safe
   Rust API" (`Valdi/docs/docs/native-polyglot.md:267`); bytes cross with no copy: "`Uint8Array` uses `BytesView` …
   retaining, cloning, and returning it do not copy the byte buffer" (same page, l.333); "Rust mode is supported on
   Android, iOS, macOS, and Linux/desktop" (l.335); "Rust 1.87 with edition 2024". Calls from TypeScript run on the
   JavaScript thread, or a worker with `@WorkerThread` (`Valdi/docs/docs/native-annotations.md:262–276`). The binding is
   **Bazel's** (`rules_rust`); our crate builds with Cargo. Two ways round it (*theory*): our Cargo library linked
   into the app beside Valdi's exported framework (`Valdi/docs/docs/workflow-external-build-system.md`, "build Valdi
   modules into a shared iOS and Android framework"), the screens then reaching it through a Kotlin and a Swift
   module; or the crate under `rules_rust`. Pixels never cross to the screens on either (*derived*, as every no-web-view
   route, §1 of *routes-by-channel.md*).
4. **The engine.** "QuickJS on Android/Desktop, JavaScriptCore on iOS" (`Valdi/docs/docs/internals-runtime.md:7`), Hermes
   selectable at build (`bzl/valdi/BUILD.bazel:251–286`, `js_engine`). TypeScript is compiled ahead to bytecode by
   default, and "JS source and bytecode gets interpreted by a JS engine at runtime" (`Valdi/docs/docs/faq.md:85`):
   interpreted on the iPhone (*source*, and no JIT for an App Store app, *EW* S16). A third mode, "TS code compiled to
   C, then compiled to native with clang" (`faq.md:83`, `compilation_mode = native`), "integrates within the QuickJS
   engine": the planner native on the iPhone is plausible, not read for iOS. **Our planner's `.js` files load as
   JavaScript once their module syntax is CommonJS and their syntax is lowered to ES2019** (*corrected 2026-12-25*:
   this said they become TypeScript first, from `"allowJs": false` at `bzl/valdi/tsconfig.json:7`, which governs only
   `tsc`. *Corrected 2026-12-27, refuted by the trial*: this said "once their module syntax is CommonJS"; in run
   52011607670 Valdi's minifier refused `client/view/store.js` made CommonJS, "Unexpected character '#'" and then
   "Unexpected token: punc (.)", and the store loaded on both phones once lowered to ES2019,
   [`valdi-trial.md`](valdi-trial.md) §The planner's check). Valdi's rules take `.js` sources,
   "allow_files = [".js", ".ts", ".tsx", ".json", ".bin"]" (`bzl/valdi/valdi_compiled.bzl:244`; `IdentifyItemsProcessor.swift:57–58`),
   and its own `valdi_core` globs `"src/**/*.js"` (`valdi_core/BUILD.bazel:32`) and loads the CommonJS `Long.js` at start,
   "instance.load('valdi_core/src/Long', true)" (`valdi_core/src/Init.js:44`). The loader wraps each module in
   "(function(require, module, exports) { " (`valdi/src/valdi/runtime/JavaScript/JavaScriptUtils.cpp:808`), where
   `controller.js`'s ES `import` and `export` are not valid (*theory*: ECMAScript's grammar); turning them into
   `require` and `module.exports` is a mechanical transform. The two dynamic `import()` of page modules
   (`client/view/controller.js:518`, `:532`) go, as on every no-web-view route (*read*). Whether a TypeScript screen
   imports them without a `.d.ts` is not read. *Refuted if* the trial's converted module fails to load on either phone. `setTimeout` and
   `performance.now()` exist (`Valdi/docs/docs/stdlib-http.md:183`; `valdi_core/src/utils/Stopwatch.ts:62`).
5. **Size and memory, where its pages say it.** Release `helloworld`: "8.3 MB `.ipa`, 23 MB main binary" on iOS,
   "11.4 MB `.apk` (arm64 only)" on Android, one JS engine (`Valdi/docs/docs/build-and-size.md:13`). A first build "about
   6 GB" of disk on iOS and "about 15 GB" on Android (l.10). **Memory: not stated** on any page of `docs/docs`.
6. **Its state.** MIT (`LICENSE`, "Copyright (c) 2025 Snap Inc."). Public history from 2025-11-06; `1.0.0` on
   2026-11-30 after seven betas, the first `beta-0.0.1` on 2025-11-08, five of them from 2026-02-17 (`git tag`). In the 90 days to 2026-12-25, 361 commits from 58 author
   addresses, at least 309 of them from the company's domains (*read*, `git log`). **Open defects about custom views and surfaces: not
   read**: GitHub's API answered 403 to this session, and its issue tracker was not opened another way.
7. **Skip's `ComposeView`.** It is a SwiftUI view that runs a `@Composable` block and nothing else
   (`Sources/SkipUI/SkipUI/Compose/ComposeView.swift:12–33`): on Android our painter is then Compose's own
   `AndroidView` around a `SurfaceView` or `TextureView`, and Skip uses `AndroidView` itself
   (`Compose/AndroidCompositionBoundary.swift:89`), disposing it "when this boundary actually leaves the Compose tree"
   (l.80). Its life, reuse and gestures are therefore Compose's, already *RC*'s N-pl Android half (*derived*); on iOS
   Skip is SwiftUI, and our view sits in a `UIViewRepresentable` as in N-pl (*theory*). Licence Apache 2.0
   (`LICENSE.txt`). Nothing Skip-specific stands between our surface and the screen; its cost stays the +60 MB (§3).

**The trial, its smallest form** (*specified here; run 2026-12-26, [`valdi-trial.md`](valdi-trial.md), on Valdi main
at `2b02652b8`, not `1.0.0`, which lacks `valdi_rust_module`*; behaviour only, no time quoted): Valdi `1.0.0`'s `helloworld`
with one `<custom-view>` filling the screen, its iOS class a `UIView` with a `CAMetalLayer` and its Android class a
`SurfaceView` (then a `TextureView`) implementing `ValdiTouchTarget` under the default Android backend, no custom hit test on any element above it, each clearing to a colour from a thread of its
own and showing a 16-bit `R16Uint` ramp through our shader; a TypeScript button above it toggling the element out and
in, and a rotation. Shown on an iPhone simulator and an Android emulator: the surface draws, survives re-layout and
rotation, is destroyed on removal, a pinch reaches our view and not Valdi's recognisers, and a call from TypeScript
reaches a Rust function (`valdi_rust_module`), and one planner module converted to CommonJS loads on both. CI runners as this file's rules allow.

**Fixtures and limits.** Two source trees at named commits, read with `git grep` and by eye; no build, no device,
no simulator. "Works" anywhere above is the code's reading, not a run. Our own Metal layer in a `<custom-view>`, both
phones' surface behaviour after reuse, and the converted planner's load were *theory* here; the trial has since run them
on one emulator and one simulator, behaviour only ([`valdi-trial.md`](valdi-trial.md)). The issue tracker was not read.

## For the owner, in plain words

We looked for every way to build the phone app that our pages had not listed, and first at what others did. The open
medical viewers have no phone app of their own: they run in the phone's browser, and on one of the best known a reader
reported the iPhone's memory limit reloading the page past about 300 pictures, which its developers call a known issue. Big picture-heavy apps went the other way this year:
Discord replaced its cross-platform app with each phone's own screens over a shared Rust core, and Shopify is
rewriting in Swift and Kotlin. That is our "native screens over the Rust" route, and it now has company.

Of the new routes, three are worth your look: native screens per platform over our core (not new, but now what the
field does); Valdi, Snapchat's tool that turns TypeScript screens into real native screens with no web view, where our
painter could sit inside; and Skip, which lets one set of iPhone screens in Swift also run on Android. Several routes
are closed by hard facts: on the iPhone no other web engine is allowed for an app like ours, anywhere; no embedded
Chrome exists on Android; Unity can only fill the whole screen when placed inside an app; Servo has no WebTransport;
and drawing on the server would send the reader approximate pictures, not exact ones. The installed web app, on either
phone, is our browser product with an icon: it changes nothing in the wait. Nothing here was built or run.

Then we read Valdi's own code, and Skip's, to see whether our painter can sit inside their screens. Valdi passes:
it never reuses our view behind our back, it lets our view take its own touches on Android through one small hook
(on the iPhone they come by themselves), it reaches Rust directly, and Snapchat's own code already puts a GPU
drawing surface inside its screens on both phones. Two costs are plain: Valdi builds with Bazel rather than our
Rust tools, and our planner's files need their import and export lines turned into the older form Valdi loads, a
mechanical change, not a rewrite (we first said a rewrite into TypeScript; Valdi's own code loads plain JavaScript). On the iPhone its
script is interpreted, as every route's is. Skip adds nothing in the way: on Android its screen hands our view to
Compose as a plain Android app would. Next is a small trial on a simulator and an emulator that only shows the
behaviour; nothing was built for this reading.
