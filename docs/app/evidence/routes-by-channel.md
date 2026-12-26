# Every app route by every channel, joined, and what it changes in the order

*Written 2026-12-25 by one session. **Read and theory: nothing was built or run for this page.** It joins five pages
and repeats none of their evidence: each cell names the page and section that holds it, and the label there stands.
Short names: *RL* [`routes-without-a-link.md`](routes-without-a-link.md) (its frame, §1–§7), *NC*
[`channels-native-code.md`](channels-native-code.md), *XP* [`channels-cross-platform.md`](channels-cross-platform.md),
*EW* [`engine-without-web-view.md`](engine-without-web-view.md), *WS* [`routes-wide-search.md`](routes-wide-search.md),
*RC* [`routes-compared.md`](routes-compared.md) (the row labels K-a … N-js). Base: `claude/page-native-channels`
`230602b40` with `claude/channels-native-code` `fb983b7d9`, `claude/channels-cross-platform` `8987040a4`,
`claude/channels-engine-without-web` `46b3e9663` and `claude/app-routes-wide-search` `14d9daa4c` merged. Labels:
**source** (a vendor's or project's words, quoted), **read** (code at the path named), **derived** (from those),
**theory**. The sources of the cells that decide something were fetched again for this page (§4).*

**Decides:** which routes carry frames with no copy through a script or a web engine, which need only gestures to
cross, which new route deserves the owner's look, and what changes in *RL* §6's provisional order, where routes with
no link inside the app go first (the owner, 2026-12-25).

**Owed, not joined:** the same question for computers (a row not yet started) and whether a native part reaches our
worker without the page's main thread (a trial on the emulator and the simulators, running). The second changes only
the page-kept rows with frames through the page (K-a to K-d, *RL* §7.3); the first adds columns, not phone rows.

## The table

Three crossings, the frame of *RL* §7: **language ↔ core** (the screens' language and our Rust), **page ↔ native**
(a web view and the app), **core → screen** (our decoded sample to the glass). **Frame** says what of a decoded frame
crosses the first two: *none* (only indexes, gestures and states), or the copies. **Link** is a second process or a
serialising bridge inside the app on a frame's or a gesture's path.

| route | language ↔ core | page ↔ native | core → screen | frame through a script or web engine | link inside the app | from |
| --- | --- | --- | --- | --- | --- | --- |
| **K-a–K-d** the page kept, frames through it | — | Android's message port, scheme, loopback, shared memory (alpha); iOS's scheme, loopback; 3–6 copies a frame (*theory*), the UI thread on the port's path | the page's WebGL2 `R16UI` | **yes**, 3–6 copies | **yes** | *RL* §2, §7.2–7.3 |
| **K-h** messages only, the app paints under the page | the platform's: one JNI or C call a step | ~11 bytes a step (*measured*, iOS simulators, behaviour); iOS's message handler carries no binary | our wgpu painter on a native layer under a transparent page | **none** | **yes**, gestures only | *RL* §7.4 |
| **K-e, K-f1** the page's own HTTP/3 `fetch` or WebTransport | — | none | the page's WebGL2 | through the web engine as in the browser, no carrier of ours (3–4 copies, *theory*) | **no** | *RL* §1, §7.3 |
| **K-f2**, the Home Screen web app | — | Chrome's `postMessage`, strings; none on iOS | Chrome's, WebKit's | as K-f1 | **no**; no native part at all | *WS* §2, §5 |
| **Capacitor, Cordova** | — | JSON text, bytes as base64, both ways (*read*) | the page's | **yes**, base64 | **yes**, forced | *XP* §4–5 |
| **Tauri 2** | none: our Rust is the command | iOS binary over `ipc://`; Android `invoke` JSON text (*read*) | the page's | **yes** | **yes**, forced | *XP* §6 |
| **N-pl** Kotlin + Compose on Android, Swift on iOS | JNI or UniFFI over JNA's direct mapping (Android); Swift's C import, 0 copies, stable (iOS) | none | `ANativeWindow` in a `SurfaceView`; `CAMetalLayer` | **none** | **no** | *NC* §1–2, §4 |
| **N-co** Compose Multiplatform | as Android's N-pl; on iOS cinterop (**Beta**) or Kotlin → Swift → UniFFI, a Kotlin interface the Swift side implements (the trial, *read*; *XP* §8 gave cinterop only, corrected 2026-12-25): two bindings | none | as N-pl; on iOS a second compositor above our layer | **none** | **no** | *NC* §1, *XP* §8 |
| **N-fl** Flutter | `dart:ffi`, a typed list over our memory; our thread posts | none | a `Texture`: on iOS BGRA8 or 8-bit YUV only (*read*) | **none** | **no**; the root isolate on the main thread | *XP* §2 |
| **N-rn** React Native | JSI `ArrayBuffer` over our buffer; our thread only by posting to the JS thread | none | a native view our painter draws | **none** | **no**; the JS thread a hop | *XP* §1, *RC* N-rn |
| **N-ma** .NET MAUI | P/Invoke, `Span<T>` over our memory | none | our own layer in a handler (*theory*) | **none** | **no** | *XP* §3 |
| **NativeScript** | an `ArrayBuffer` over `NSData` or a direct `ByteBuffer` (*read*) | none | a native view | **none** | **no**; JavaScript on the UI thread | *XP* §7 |
| **N-ru** full Rust (Slint, egui; Skia, SDL3 below wgpu: no gain over it, though Skia has a 16-bit red format) | none | none | wgpu on winit's window | **none** | **no** | *NC* §4, *WS* §3 |
| **N-js in one process** (JavaScriptCore on iOS; Hermes, V8, QuickJS on both) | the engine's C or C++ API, no-copy `ArrayBuffer`s; interpreted on iOS | none | as N-pl | **none**; only indexes and gestures enter the engine | **no** | *EW* §1–2 |
| **N-js on Android's JavaScriptEngine** | Kotlin ports to a sandbox process, ≥ 2 copies for bytes | none | as N-pl | **none** | **yes**, every call a message | *EW* §1–2 |
| **Valdi** | C++, Swift or Kotlin bindings | none | our view as a `<custom-view>`, which takes a `UIView` or `View` (*source*); a GPU surface in it read, not run (*WS* §7) | **none** (*theory*) | **no** | *WS* §3, §6 |
| **Skip**, SwiftUI on both | Swift's C import | none | on Android our view in a `ComposeView` (*source*); there Compose's own `AndroidView` (*WS* §7) | **none** (*theory*) | **no**; +60 MB on Android | *WS* §3, §6 |
| **Lynx** | native modules, `ArrayBuffer` → `byte[]` (copies, *theory*) | none | a custom element | **none** | **no** | *WS* §5 |
| **Qt Quick, Godot** | C ABI, GDExtension | none | `R16` with native import; Godot's `R16` "may be unsupported on mobile", then converted to float | **none** | **no** | *WS* §5 |

**Fall, each by a fact quoted in its page:** another engine on iOS (BrowserEngineKit's terms), an embedded Chromium
on Android (none maintained), Unity as a library (full screen only, 80–180 MB retained), Servo with our page (no
WebTransport), drawing on the server (frames not exact) (*WS* §6). GeckoView and WPE stand with no gain over K-f
(*WS* §6).

## 1. Which routes carry frames with no copy through a script or a web engine

Every route with no web view (*derived* from the table): N-pl, N-co, N-fl, N-rn, N-ma, NativeScript, N-ru, N-js in
either form, and the new ones, Valdi, Skip, Lynx, Qt, Godot. Our Rust holds the frame from the socket to the GPU and
only an index, a JSON state or a gesture crosses into the screens' language (*NC* answer 1, *read* in the trial's
`lib.rs`). Of the page-kept routes, only **K-h**: the page holds no frame. K-e and K-f carry the frame through the web
engine as the browser does, with no carrier of ours; the link routes and the three web shells copy it across.

**The screen never takes gray, and that costs nothing here** (*derived*, *NC* §2): every phone surface takes only
colour, so a 16-bit sample is an `R16Uint` texture our shader turns into `Rgba8Unorm` or `Bgra8Unorm`
(`client/native/src/paint.rs:193`, `window.rs:370`, *read*). Flutter's iOS `Texture`, BGRA8 or 8-bit YUV only (*XP*
§2), is therefore no loss of bit depth: it receives what our painter already outputs, into a `CVPixelBuffer` instead
of a layer (*theory*).

## 2. Which only need gestures to cross

Across a **process** or a **serialising bridge**, gestures only: **K-h** (the page and the app, ~11 bytes a step) and
**N-js on Android's JavaScriptEngine** (the planner in a sandbox process). Both keep a link; its load is the smallest
there is, but the link is there, with its own thread and failure cases (*RL* §3).

Across a **call in one process**, gestures only: every no-web-view route above. That crossing is not a link in the
sense the owner's rule avoids (*RL* answer 3): one address space, no second process to die alone. Its cost is a
binding to keep and the framework's own thread, which differs by route (*XP* answer): none of its own in N-pl's Swift
and N-ru; on Android UniFFI's JNA, which uses direct mapping since 0.30 (*NC* §1): "JNA direct mapping can provide
performance near that of custom JNI" (§4; no figure for it, not ours to measure yet; *corrected 2026-12-25*: this
quoted interface mapping's "~10X", which UniFFI no longer uses); React Native's one JS thread; Flutter's and
NativeScript's main thread.

## 3. What changes in the order (*theory*, provisional)

*RL* §6's order: on Android K-e against K-f, then no web view (Compose) against the page kept with its link, K-h
beside them; on iOS the page kept first on an iPhone, no web view if refuted, K-h the page-kept form left if the page
fails on its paint or its decoded window (*RL* §7.5).

**Changed at the front** (*corrected 2026-12-25*, the owner's 14:50 and 16:45 words, [`../README.md`](../README.md)):
this said K-e and K-f, and K-f with no link on iOS, stay first. Our own transport is the point of an app, so a page that
dials for itself is the baseline every route is measured against, not a route; the route wanted first is the page kept
whole over our transport, its link weighed by its total ([`page-kept-whole.md`](page-kept-whole.md),
[`link-share-or-pass.md`](link-share-or-pass.md)); no web view and K-h follow, in the order below.

**Changed, three things, each a recommendation:**

1. **Under the owner's 12-25 rule, no web view goes ahead of K-h on iOS** where *RL* §7.5 put K-h first among what
   is left. K-h is a link carrying only gestures; no web view carries the same gestures by a call. If the iPhone cell
   refutes the page on its paint or its decoded window, both are left, and the rule ranks the one with no link first.
   **What turns it:** that cell refuting the page on its paint only, and the cost of writing every screen again
   (*RL* §3) weighed above the link's, which is the owner's to weigh, not a measurement's.
2. **"No web view" on iOS reads as Swift over our core (N-pl's iOS half) before Compose Multiplatform.** Swift's
   channel is the plainest of all: the C ABI, zero copies, stable, no framework thread (*NC* §1); Compose
   Multiplatform's is cinterop, "Beta", with `staticLibraries` "Experimental" (*NC* C32), or two bindings, and a
   second compositor above our layer (*XP* §8). On Android, Kotlin with Compose stays the form: it is N-pl's Android
   half too. The cost is the screens in two languages. **What turns it:** one shared screen code valued above a Beta
   binding (then Compose Multiplatform, or Valdi or Skip once read), or a trial of cinterop and its compositor on a
   simulator showing neither costs a step.
3. **Out of the front of the order:** the three web shells (each forces the web view and a serialisation, and adds no
   channel *RL* §7.2 lacks, *XP* answer) and N-js on Android's JavaScriptEngine (a link where in-process engines have
   none, *EW* answer). They stay valid; the rule places them behind every route that does the same with no link.

**The planner is a choice inside every no-web-view route, not a route** (*derived*, *EW* §4): kept in JavaScript on an
in-process engine (QuickJS or Hermes, interpreted on iOS, its time **not timed**) or written once in Rust
(`client/native/src/view.rs`, parity with the browser's open). It moves nothing in the order; *EW*'s owed trial, the
planner on one engine on an emulator and a simulator, behaviour only, decides it.

**The new route for the owner's look: Valdi** (*WS* §6). It is the one route the search found where the screens are
written once, in TypeScript, with no web view and no link, and our painter could sit in a `<custom-view>`. Its
native-view handover is documented: a `<custom-view>` injects a `UIView` or `View` (§4; *corrected 2026-12-25*, this
said **not found**). Whether a Metal or Surface view in it works was unread; read at its source, nothing stops it, and a
trial of behaviour is next (*WS* §7, *corrected 2026-12-25*). Skip matters if iOS is the first platform (*RL*, not confirmed): one SwiftUI code would serve both
phones (+60 MB on Android); on Android Compose sits in its tree by `ComposeView` (§4), Compose's own `AndroidView` there (*WS* §7). N-pl,
which *WS* ranks first, is not new: it is the form item 2 above already recommends.

## 4. The deciding cells, opened again (fetched 2026-12-25 UTC)

| cell | source | quoted |
| --- | --- | --- |
| frames through the page are copied (K-a–K-d, Android) | developer.android.com `…/webapps/native-api-access-jsbridge` | "Even with byte arrays, the system copies data across the inter-process communication (IPC) boundary between the app and the isolated process that WebView uses to render the web content." |
| iOS's page ↔ app messages carry no binary (K-h, iOS) | developer.apple.com `…/webkit/wkscriptmessage/body` | "Allowed types are" `NSNumber`, `NSString`, `NSDate`, `NSArray`, `NSDictionary`, "and" `NSNull` |
| Android's JavaScriptEngine is a link | developer.android.com `…/androidx/javascriptengine/JavaScriptSandbox` | "represents a connection to an isolated process" |
| no engine compiles on iOS | Apple's `com.apple.security.cs.allow-jit` (its JSON): platforms `macOS` only; v8.dev/blog/jitless | "Some platforms (e.g. iOS, smart TVs, game consoles) prohibit write access to executable memory for non-privileged applications" |
| JNA's interface mapping (not UniFFI's) | java-native-access/jna `www/FrequentlyAskedQuestions.md` (master) | "an order of magnitude (~10X) greater time than equivalent custom JNI (whether it actually does in the context of your application is a different question)" |
| JNA's direct mapping (UniFFI's on Android) | same file, l.190 and l.194; mozilla/uniffi-rs `CHANGELOG.md` (main) l.300, under v0.30.0 | "JNA direct mapping can provide performance near that of custom JNI"; "a speedup of about an order of magnitude moving to JNA direct mapping, and a factor of two or three moving from there to custom JNI"; "Switch to JNA direct mapping" |
| Valdi's native view | Snapchat/Valdi `docs/docs/native-customviews.md` (main) l.5 | "This works on all four platforms: iOS (`UIView`), Android (`View`), macOS (`NSView`), and web (DOM elements)." |
| Skip's Compose in SwiftUI | skip.dev/docs/modules/skip-ui | "ComposeView is an Android-only SwiftUI view that you can use to embed Compose directly into your SwiftUI view tree." |
| UniFFI copies a vector | mozilla/uniffi-rs@`3c41e07` `uniffi_core/src/ffi_converter_impls.rs:330` | "Vectors are currently always passed by serializing to a buffer." |
| the screen takes no gray | developer.apple.com `…/cametallayer/pixelformat` (its JSON); gfx-rs/wgpu trunk `wgpu-hal/src/vulkan/conv.rs` `map_vk_surface_formats` | "You must use one of the following formats:" `bgra8Unorm`, `bgra8Unorm_srgb`, `rgba16Float`, `rgb10a2Unorm`, …; wgpu's Vulkan surface map: `Bgra8Unorm(Srgb)`, `Rgba8(Unorm, UnormSrgb, Snorm)`, `Rgb10a2Unorm`, `Rgba16(Float, Unorm, Snorm)`, no single channel (*read*) |
| Flutter's iOS texture is 8-bit | flutter/flutter@`bc1f407e` `engine/src/flutter/shell/platform/darwin/graphics/FlutterDarwinExternalTextureMetal.mm:136–142` | `kCVPixelFormatType_420YpCbCr8BiPlanar…` or `kCVPixelFormatType_32BGRA`, else "Unsupported pixel format: " (*read*) |
| React Native's runtime is one thread's | facebook/react-native@`4c9d398a` `ReactCommon/jsi/jsi/jsi.h:688–689` | "this object may not be thread-aware, but cannot be used safely from multiple threads at once" |
| Capacitor's bridge is JSON | ionic-team/capacitor@`3172354a` `core/native-bridge.ts:915` | `win.androidBridge.postMessage(JSON.stringify(data));` (*read*) |
| Tauri's Android `invoke` is text | tauri-apps/tauri@`3da58562` `crates/tauri/scripts/ipc-protocol.js:19` | "on Android we never use it because Android does not have support to reading the request body" |
| another engine on iOS falls | developer.apple.com/support/alternative-browser-engines | "content embedded within or only obtainable via the app"; "The primary focus of your app while providing in-app browsing must be to provide web browsing functionality" |
| Unity falls | docs.unity3d.com `Manual/UnityasaLibrary.html` | "Unity supports only full-screen rendering."; "retains memory (between 80 and 180 MB)" |
| Valdi | Snapchat/Valdi `README.md` (main) | "1.0 is the first stable release"; "Use platform-specific views within Valdi layouts via `<custom-view>`" |
| Skip | skip.dev/docs/modes | "adds approximately 60 megabytes to your final Android app bundle size" |

**Not opened again:** Servo's issue #43779 (WebTransport), which this session's GitHub access refused; *WS* §2's
reading of it stands, unchecked here. The trial's own reads (*RL* §7.4, *NC* answer 1) are our code, read at the base.

## Fixtures and limits

Read and theory throughout; no channel, framework or engine was run for this page. Its measured inputs are the other
pages': one S23 (the link's time, *RL* §2), two iOS simulators for K-h (behaviour only), the emulator trials of the
native routes (*RC*). No iPhone ran anything; no call cost across a binding is measured; a GPU surface inside Valdi's
and Skip's documented native-view slots is read at their source, not run (*WS* §7); the planner's time on an interpreter is not timed. A source re-fetched is as of 2026-12-25 and a
vendor's page can change. Computers are owed (above).

## For the owner, in plain words

You asked for one table: every way of building the app against every place where something has to cross from one part
to another. It says three things. First, every way that drops the web page keeps the pictures inside our own code from
the network to the screen; only small things, which slice, a tap, cross into the language the screens are written in,
and that crossing is a plain function call inside one program, not the in-app talk you want to avoid. With the page
kept, only one form keeps the pictures out of it: the app draws them under a see-through page, and the page sends a
few bytes a tap. Second, the ways where only taps cross and still a real link sits in between are that one and running
our JavaScript in Android's separate sandbox; every other gesture-only way has no link at all. Third, what changes in
the order to try things: nothing at the front (the page reaching the server by itself still goes first on both phones);
on the iPhone, if the page fails there, dropping the page now comes before the draw-under-the-page form, because your
rule puts the way with no link first; and "dropping the page" on the iPhone should mean screens in Swift over our core,
the plainest channel there is, rather than the shared Kotlin toolkit, whose iPhone binding is either marked beta or a second one to keep. The
price is writing the screens twice. The one new way worth your look is Valdi: screens written once in TypeScript, no web
page, no link; it can hold a native view of ours, but whether that view can be our GPU drawing view is not yet read. The web-page shells (Capacitor, Cordova, Tauri)
and Android's sandboxed JavaScript fall behind, since each forces a link others avoid.

**Owner's decisions:** whether no web view goes ahead of messages only (K-h) on the iPhone, as the no-link rule
suggests; whether the iPhone's no-web-view form is Swift screens (two screen languages) or a shared toolkit; whether
a Metal or Surface view in a Valdi `<custom-view>` is read next.
