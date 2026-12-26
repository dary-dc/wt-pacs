# On computers: every channel in each desktop shell, and which shares one core with the phones

*Written 2026-12-25 by one session. **Read and theory: nothing was built or run for this page.** Computers are second
in order (phones first, the owner 2026-12-24). The shells: Electron, WebView2, WKWebView on macOS, CEF, Tauri on
desktop, Qt (WebEngine, and Qt Quick with no web view), Compose for desktop. Labels: **source** (a vendor's or a
project's words, quoted, D-n below), **read** (our code, at the path named), **theory** (reasoned, not checked); no
figure here is measured. Short names as in [`routes-without-a-link.md`](routes-without-a-link.md) (*RL*): *WA*
[`ways-into-an-app.md`](ways-into-an-app.md), *FR* [`features-by-route.md`](features-by-route.md), *LL*
[`../../native/evidence/local-link-cost.md`](../../native/evidence/local-link-cost.md); the sibling pages, cited and not
repeated: *NC* `channels-native-code.md` (`claude/channels-native-code`), *CP* `channels-cross-platform.md`
(`claude/channels-cross-platform`). The phones' channels are *RL* §7.2's; the browser product on computers is the
fallback by this row's brief, while [`../decision.md`](../decision.md) §5 leaves computers' answer open.*

**Decides:** nothing alone. It fills the computers' cells of the joined channel table: for each shell, how a frame or a
gesture crosses between our core and the page or the screen, at what copies and on which threads, and which shell
lets one core serve phones and computers.

## The answer

1. **Every Chromium shell offers one way a frame reaches the page's script with no copy, and each pays for it with
   something.** CEF: our C code in the renderer process writes a `CefV8BackingStore` "from any thread", then
   `CreateArrayBufferFromBackingStore` is "a zero-copy operation" (D20); new (API 14600), and our network in a renderer
   wants that process's sandbox off (*theory*). Electron: a native addon in the renderer can allocate with
   `napi_create_buffer` and fill it in place (D6), but only with the sandbox disabled (D7), and the page's script holds
   that buffer only with context isolation off as well: with it on, the default, the addon runs where "both your
   `preload` scripts and Electron's internal logic run in a separate context to the website you load" (D37), and the
   page reaches it through `contextBridge`, 1 copy (D9); memory outside V8 "will crash at runtime" (D6). WebView2:
   `PostSharedBufferToScript` hands the main frame "an `ArrayBuffer` object with the backing content from the shared
   buffer" (D10), stable since SDK 1.0.1661.34, main frame and iframes only, not a worker (*not found*). Each is 0–1
   copies against *LL*'s 3–6 for a message or a scheme (*theory*).
2. **Every other desktop channel is a message or a request, at 2 or more copies.** Electron's IPC and its `MessagePort`s
   use the structured clone (D1), and `postMessage` transfers only ports (D2); WebView2's web messages and its worker
   messages are JSON or string (D11, D12); Qt's web channel "takes a stringified JSON message" (D30); CEF's message
   router "places no formatting restrictions" on strings (D22). The scheme handlers (Electron `protocol.handle`,
   WebView2 `WebResourceRequested`, CEF `CefResourceHandler`, Qt `QWebEngineUrlSchemeHandler`, WebKitGTK's) all copy the
   body at least once into the engine (*theory*; Tauri's code shows it, D25, D26).
3. **WKWebView on macOS is iOS's table with macOS's versions**: the reply handler from macOS 11, the scheme handler from
   10.13, named buffers from macOS 27, WebTransport compiled in when the app's minimum is macOS 26 (D15–D18), and no shared memory, as on iOS
   (*RL* §7.2). The same app built for the Mac from the iPhone code follows iOS's versions: WebKit's own guard puts
   `PLATFORM(MACCATALYST)` with `PLATFORM(IOS)` (D18; that this lets one iOS route serve Macs is *theory*).
4. **Only two shells give a GPU handle across the page boundary, and both carry colour, not gray.** Electron's
   `sharedTexture` turns an NT handle, an `IOSurface` or a dmabuf into a `VideoFrame` in the renderer, formats
   `bgra`, `rgba`, `rgbaf16`, `nv12`, `nv16`, `p010le` (D4, D5), *Experimental*, from 40.0.0 (D3). CEF's
   off-screen paint goes the other way (page to app), `RGBA_8888` or `BGRA_8888` (D23). A 12- or 16-bit sample would
   have to be painted to colour by our core first, as *NC* answer 3 has it for phones.
5. **Which one lets one core serve phones and computers** (*theory*, nothing ruled out):
   * **the page in a web view, the same everywhere**: WKWebView (macOS and iOS), Tauri (WebView2, WKWebView,
     WebKitGTK, and on phones *CP* §6), Electron or CEF only on computers. The page is the shared code; the native
     part, if any, is Rust behind each platform's channel.
   * **our Rust core under native screens**: Compose for desktop shares the screens' language and toolkit with Compose
     Multiplatform on phones (*CP* §8), the core behind JNI, JNA or Java's FFM (D35); Qt Quick runs on Android 9 to 17
     (D33) and iOS, its texture item can wrap "an existing native texture" (D31). `client/native` already builds a
     desktop window on winit and wgpu (*read*, `client/native/Cargo.toml`: `winit` with `x11`, `wayland`).
   * The one shell read that shares the page **and** the Rust core with the phones with no second language and one
     bridge is Tauri: tao "as a window handling library on macOS, Windows, Linux, Android and iOS" (D38 l. 16), and
     its §Platforms lists Windows, macOS, Linux, iOS/iPadOS and Android (D38); its cost is *CP* §6's: no no-copy frame into the page on any platform (*read* there; on desktop D24–D26 below).

## 1. Electron (main `54b8578b4`)

Processes: the main process (Node), one renderer per page (Chromium), utility processes (Node, `utilityProcess.fork`).
Columns as *NC* §1: **who, dir** (core → page ↓, page → core ↑); **as**; **wait**; **threads, processes**; **copies** of a
frame from the core's buffer to an `ArrayBuffer` the page's script reads, *theory* unless named; **frame**; **from**;
**state**; **ours** what we write each side.

| channel | who, dir | as | wait | threads, processes | copies | frame | from | state | ours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ipcRenderer.send`/`invoke`, `webContents.send` | either, ↓↑ | binary in cloneables: "uses the HTML standard Structured Clone Algorithm to serialize objects passed between processes" (D1) | event; `invoke` a promise; `sendSync`: "will block the whole renderer process until the reply is received" (D1) | renderer's main thread ↔ main process | ≥ 2: serialised, then rebuilt | yes, at ≥ 2 | not read | stable | an addon in main, a preload and `contextBridge` in the page |
| `MessagePortMain` to the page, or to its worker | main or utility process starts, ↓↑ | as above; "`transfer` MessagePortMain[]" only (D2): an `ArrayBuffer` is cloned | event | "possible to send MessagePorts to other frames, or to Web Workers" (D2): **our worker, the main thread out of the path** | ≥ 2 | yes | not read | stable | a port to `transport/downloader.js`'s worker |
| `utilityProcess` with our core as an addon | main forks, ↓↑ by port | as above | event | "a child process with Node.js and Message ports enabled", launched by "Services API from Chromium" (D8) | ≥ 2 | yes | PR 34980 (D8), version not read | stable | the addon; a port to the page |
| native addon **in the renderer** | the page calls it, ↓↑ | binary | a call | the renderer process; needs "to disable the sandbox for specific processes" (D7), and context isolation off for the page's script to hold the buffer (D37) | **0** with context isolation off: "use V8's memory allocator … will allow you to avoid the copy" (D6); 1 through `contextBridge` with it on (D9, D37); 1 with `napi_create_buffer_copy` | yes | sandbox on by default "from Electron 20" (D7); context isolation "enabled by default since Electron 12" (D37) | stable; external memory "will crash at runtime in Electron 20+" (D6) | an N-API addon; the frame written into a V8 buffer |
| `contextBridge` (preload world ↔ page world) | the page calls, ↓↑ | cloneable types, "Simple" (D9) | a call | the renderer's main thread | +1: "Sending custom classes will copy values" (D9; *theory* for an `ArrayBuffer`) | yes, at +1 | not read | stable | a preload |
| `sharedTexture` | main imports a GPU handle, ↓ | `VideoFrame`; `bgra`, `rgba`, `rgbaf16`, `nv12`, `nv16`, `p010le` (D5) | event: "register a receiver at renderer process … a 1000ms timeout" (D4) | main → renderer, GPU process holds it (D4 README) | 0 on the CPU (*theory*) | **colour only**, painted by us first | **40.0.0-alpha.5** (D3) | *Experimental*: "could be removed in the future" (D4) | our core's colour texture as an NT handle, `IOSurface` or dmabuf |
| `protocol.handle` (our scheme) | the page asks, ↓ | a `Response`, "streaming" with `stream: true` (D29) | a request | main process | ≥ 2 | yes | not read | stable | a handler in main |
| the page's own WebTransport, or a loopback socket | the page dials, ↓↑ | binary | event | Chromium's network service | as the browser product, or *LL*'s 4–6 | yes | Chromium's | stable | nothing (WebTransport); a listener (loopback) |
| phones | — | — | — | — | — | — | **not found**: "lets you write cross-platform desktop applications" (D0) | — | — |

## 2. WebView2 (Windows; SDK pages fetched 2026-12-25)

Processes as Edge's: "A single browser process. One or more renderer processes. Other helper processes, such as the
GPU process" (D13).

| channel | who, dir | as | wait | threads, processes | copies | frame | from | state | ours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `PostSharedBufferToScript` (`CreateSharedBuffer`) | app ↓; script may write unless `ReadOnly` | memory; the event's `getBuffer()` "returns an ArrayBuffer object with the backing content from the shared buffer" (D10) | event `sharedbufferreceived`, then reads | "script of the main frame", or a `CoreWebView2Frame` (D10); a worker **not found** | 0 if the core writes into the mapping, else 1 (*theory*) | **yes** | SDK 1.0.1661.34, first stable listed (D10) | stable; "Each PostSharedBufferToScript will create a separate ArrayBuffer … separately released" (D10) | a C ABI call writes the frame; the page calls `releaseBuffer` |
| `PostWebMessageAsJson`/`AsString`, `WebMessageReceived` | either, ↓↑ | "data types such as JSON or String" (D11) | event | browser ↔ renderer's main thread | base64, ≥ 2 | poorly | not read | stable | gestures |
| worker messages (`CoreWebView2DedicatedWorker.PostWebMessageAsJson`/`AsString`) | either, ↓↑ | JSON or string (D12) | event | our worker | base64, ≥ 2 | poorly | SDK 1.0.4022.49, first stable listed (D12) | stable | gestures to the worker |
| host objects (`AddHostObjectToScript`) | the page calls, ↓↑ | "simple types, IDispatch and array are supported" (D14) | promise; or sync: "synchronously block running script waiting to communicate cross process" (D14) | renderer → browser process | ≥ 2 (*theory*) | yes, at ≥ 2 | 0.9.515-prerelease (D14) | stable | a COM `IDispatch` object |
| `WebResourceRequested` (our scheme) | the page asks, ↓ | a stream | a request | browser process | ≥ 2: wry copies the response into `SHCreateMemStream(Some(content))` (D25) | yes | not read | stable | a handler |
| phones | — | — | — | — | — | — | **not found** | — | — |

## 3. WKWebView on macOS (WebKit main `d8e21fca1`)

The channels and copies are *RL* §7.2's iOS rows; the versions differ:

| channel | macOS from | iOS from | source |
| --- | --- | --- | --- |
| `addScriptMessageHandlerWithReply` (no binary, *RL* §7.2) | 11.0 | 14.0 | D15: `WK_API_AVAILABLE(macos(11.0), ios(14.0))` |
| `WKURLSchemeHandler` | 10.13 | 11.0 | D16: `WK_API_AVAILABLE(macos(10.13), ios(11.0))` |
| named buffers (`addBuffer`) | 27.0 | 27.0 | D15: `WK_API_AVAILABLE(macos(27.0), ios(27.0), visionos(27.0))` |
| proxy configurations | 14.0 | 17.0 | D17: `API_AVAILABLE(macos(14.0), ios(17.0))` |
| the page's own WebTransport (`HAVE_WEBTRANSPORT`) | 26 | 26 | D18: `(PLATFORM(MAC) && __MAC_OS_X_VERSION_MIN_REQUIRED >= 260000) \|\| ((PLATFORM(IOS) \|\| PLATFORM(MACCATALYST)) && __IPHONE_OS_VERSION_MIN_REQUIRED >= 260000)` |
| shared memory between app and page | **not found** | **not found** | *RL* §7.2 |

## 4. CEF (master `0b90c4d83`)

Builds "on Windows, macOS and Linux platforms" (D19); phones **not found**. Our code may run in the browser process or,
through `CefRenderProcessHandler`, in each renderer.

| channel | who, dir | as | wait | threads, processes | copies | frame | from | state | ours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| our code in the renderer, `CefV8BackingStore` then `CreateArrayBufferFromBackingStore` | core ↓ | binary | a call on the V8 thread; "the Data() pointer can be safely read/written from any thread" (D20) | "renderer main thread or WebWorker thread" (D20) | **0** if our core writes into the store, else 1: "This is a zero-copy operation" (D20); the store "must be created on a thread with a valid V8 isolate" (D20) | **yes** | API 14600 (D20) | stable header; new | C++ handler in the renderer; our core linked in |
| `CreateArrayBuffer` over our own memory | core ↓ | binary | a call | as above | 0 | — | old | "Always returns nullptr when V8 sandbox is enabled" (D20) | — |
| `CreateArrayBufferWithCopy` | core ↓ | binary | a call | as above | 1 | yes | API 14600 (D20) | stable | as above |
| `CefProcessMessage` with `CefSharedProcessMessageBuilder` | either, ↓↑ | "a CefProcessMessage containing a shared memory region" (D21) | event | browser ↔ renderer; the builder "may be used exclusively on a different thread" (D21) | 1 into the region (or 0), +1 into an `ArrayBuffer` (*theory*) | yes, at 1–2 | not read | stable | handlers both sides |
| `CefMessageRouter` (`cefQuery`) | the page asks, ↓↑ | strings: "anything from simple formatted strings to serialized XML or JSON" (D22) | a query with callback | renderer → browser | base64, ≥ 2 | poorly | not read | stable (wrapper) | gestures |
| `CefResourceHandler` (our scheme) | the page asks, ↓ | a stream | a request | browser process | ≥ 2 | yes | not read | stable | a handler |
| off-screen `OnAcceleratedPaint` | page → app ↑ | a shared texture, `CEF_COLOR_TYPE_RGBA_8888` or `BGRA_8888` (D23) | event | browser process | 0 (GPU) | the page's picture into ours, not ours into it | not read | stable | an off-screen host |

## 5. Tauri on desktop (wry `135609ef`, as *CP* §6)

Tauri's `invoke`, `Channel`, events and our scheme are *CP* §6's; on computers wry backs them with:

| platform | the page → core | core → the page | copies a frame | source |
| --- | --- | --- | --- | --- |
| Windows (WebView2) | `ipc` as a string: `args.TryGetWebMessageAsString(&mut js)` (D25) | our scheme over `WebResourceRequested`, the body read into `body_sent`, the response into `SHCreateMemStream` (D25) | ≥ 2 (*theory*); `PostSharedBufferToScript` **not used** (grep of D25) | D25 |
| macOS (WKWebView) | as iOS in *CP* §6 | as iOS in *CP* §6 | 3–4 (*LL* §2.2) | *CP* §6 |
| Linux (WebKitGTK) | the request body only with the `linux-body` feature, read 1024 B at a time (D26) | `MemoryInputStream::from_bytes` (D26) | ≥ 2 (*theory*); the page's WebTransport on WebKitGTK **absent**: `NetworkTransportSession::create` returns `nullptr` under `#if !HAVE(WEBTRANSPORT)` (D39 l. 231–234), and `HAVE_WEBTRANSPORT` is defined only for Apple platforms (D18) | D26, D39 |

## 6. Qt (6.12, WebEngine 6.14)

| channel | who, dir | as | wait | threads, processes | copies | frame | from | state | ours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `QWebChannel` over `qt.webChannelTransport` (WebEngine) | either, ↓↑ | "a stringified JSON message" (D30) | event | renderer ↔ the app's thread | base64, ≥ 2 | poorly | not read | stable | a `QObject` in C++ |
| `QWebEngineUrlSchemeHandler` | the page asks, ↓ | a `QIODevice` reply | a request | the app | ≥ 2 (*theory*) | yes | not read | stable | a handler |
| WebEngine on phones | — | — | — | — | — | — | **not found**; Qt WebView "uses native APIs where appropriate", and "On iOS, policies dictate that all web content is displayed using the operating system's web view" (D32) | — | — |
| **Qt Quick, no web view**: `QQuickRhiItem`, `QRhiTexture::createFrom` | core ↓ | a GPU texture | a call per frame | Qt's render thread | 0 if our device is Qt's (*theory*) | yes | "Since: Qt 6.7" (D31) | stable | the screens in QML or C++; our core in C ABI |
| Qt on phones | — | — | — | — | — | — | "Android 9 (API 28) to 17 (API 37)" (D33); "iOS 18 or higher (including iOS 26)" (D33) | stable | — |

## 7. Compose for desktop (Compose Multiplatform on the JVM)

| channel | who, dir | as | wait | threads | copies | frame | from | state | ours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Java's FFM (`java.lang.foreign`) | Kotlin ↓, upcalls ↑ | off-heap memory | a call | the caller's | 0 for a segment the core owns (*theory*) | yes, off-heap | Java 22: "Status Closed / Delivered Release 22" (D35) | stable | bindings, by hand or `jextract` |
| JNI or JNA | as *NC* §1 | as *NC* §1 | | | | | | | |
| into Skia: `Bitmap.installPixels(info, pixels: ByteArray, rowBytes)` | Kotlin ↓ | a `ByteArray` (D36) | a call | the UI thread | ≥ 1 into Skia, +1 to the GPU (*theory*) | yes, colour or `A16_UNORM` ("a little endian uint16_t for alpha", D36) | not read | stable | a frame copied per paint |
| our own window beside Compose (`SwingPanel`) | core paints | — | — | ours | 0 | yes | not read | "will always be layered above the Compose Multiplatform component" (D34) | a heavyweight canvas for wgpu (*theory*) |
| on phones | — | — | — | — | — | — | Compose Multiplatform on Android and iOS (*CP* §8) | — | — |

## Pros, cons and needs, in the frame of the other pages

| shell | the core and phones | the frame to the screen | pros | cons | needs |
| --- | --- | --- | --- | --- | --- |
| Electron | the page shared; the core a Node addon, desktop only | 0 copies with the renderer unsandboxed and context isolation off; 1 by `contextBridge` with it on; else ≥ 2 by port to our worker | Chromium's WebTransport as in the browser; ports to a worker | a second runtime (Node); the 0-copy form gives up the sandbox and context isolation | an N-API addon per OS |
| WebView2 | the page shared; Windows only | 0–1 by shared buffer, main frame only | shared memory stable since 1.0.1661.34 | not to a worker; text to the worker | a C ABI or COM host |
| WKWebView (macOS) | iOS's route itself | as iOS (*RL* §7.2): no shared memory before named buffers (27) | one code with the iPhone | same limits as iOS | Swift host |
| CEF | the page shared; desktop only | 0 by backing store in the renderer if our core writes into it, else 1 | a backing store can be made on "WebWorker thread" too (D20); whether our handler reaches a worker's context: not read | API 14600 is new; our network in a sandboxed renderer (*theory*) | C++ host, one per OS |
| Tauri | the page **and** the Rust core shared with phones | ≥ 2 everywhere (*CP* §6, D25, D26) | one language, one bridge on five systems (D38) | no no-copy frame; three engines' differences on computers | Rust only |
| Qt Quick | the core shared (C ABI); screens in QML on phones and computers | 0 by native texture (*theory*) | a native screen with GPU import | screens written again; Qt's licence (not read) | C++ or QML |
| Compose desktop | the core shared; screens shared with Compose Multiplatform | 0 by FFM and our own window, or ≥ 1 into Skia | the screens' code once for all | the JVM on computers; our window above Compose | FFM or JNI bindings |

## Fixtures and limits

Read only. Vendors' pages and project sources fetched 2026-12-25 UTC at the heads named; nothing run, timed or built.
Copy counts are *theory* from the APIs named; none traced. Versions marked "first stable listed" are the lowest
non-prerelease package on Microsoft's API page, not a changelog. Not read: Electron's versions for `MessagePortMain`
and `utilityProcess`, Qt's licence terms, whether CEF's renderer reaches the network with its sandbox on. Our code read at `claude/page-native-channels` `230602b40`: `client/native/Cargo.toml`, `client/view/view.js`
(*RL* §7.3). No computer ran any shell.

## Sources (fetched 2026-12-25 UTC)

* D0 electron/electron@54b8578b4 `README.md` · D1 `docs/tutorial/ipc.md` §Object serialization, `docs/api/ipc-renderer.md`
* D2 `docs/tutorial/message-ports.md`, `docs/api/message-port-main.md` · D3 https://releases.electronjs.org/pr/47317 (backport 48831, "Released In v 40.0.0-alpha.5")
* D4 `docs/api/shared-texture.md`, `shell/common/api/shared_texture/README.md` · D5 `docs/api/structures/shared-texture-import-texture-info.md`, `shared-texture-handle.md`
* D6 electron/website `blog/v8-memory-cage.md` · electron/electron@54b8578b4: D7 `docs/tutorial/sandbox.md` · D8 `docs/api/utility-process.md` · D9 `docs/api/context-bridge.md` · D29 `docs/api/protocol.md` · D37 `docs/tutorial/context-isolation.md`
* D10 https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2.postsharedbuffertoscript
* D11 https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/communicate-btwn-web-native
* D12 https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2dedicatedworker; `concepts/overview-features-apis` §WebView2 Worker APIs
* D13 https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/process-model · D14 `…corewebview2.addhostobjecttoscript`
* D15 WebKit@d8e21fca1 `Source/WebKit/UIProcess/API/Cocoa/WKUserContentController.h` · D16 `WKWebViewConfiguration.h`, `WKURLSchemeHandler.h` · D17 `WKWebsiteDataStore.h` · D18 `Source/WTF/wtf/PlatformHave.h`
* D19 https://chromiumembedded.github.io/cef/branches_and_building · D20 chromiumembedded/cef@0b90c4d83 `include/cef_v8.h`
* D21 `include/cef_shared_process_message_builder.h`, `cef_process_message.h` · D22 `include/wrapper/cef_message_router.h` · D23 `include/cef_render_handler.h`, `internal/cef_types_color.h`
* D25 tauri-apps/wry@135609ef `src/webview2/mod.rs` · D26 `src/webkitgtk/web_context.rs` · D38 tauri-apps/tauri@3da58562f `README.md` (branch `dev`)
* D39 WebKit@d8e21fca1 `Source/WebKit/NetworkProcess/webtransport/NetworkTransportSession.cpp`
* D30 https://doc.qt.io/qt-6/qtwebchannel-javascript.html · D31 `qquickrhiitem.html` · D32 `qtwebview-index.html` · D33 `supported-platforms.html`
* D34 https://kotlinlang.org/docs/multiplatform/compose-desktop-swing-interoperability.html · D35 https://openjdk.org/jeps/454
* D36 JetBrains/skiko@070702e0 `skiko/src/commonMain/kotlin/org/jetbrains/skia/{Bitmap,ColorType}.kt`

## For the owner, in plain words

You asked the same question for computers: in each way of making a desktop app, how do our pictures and the reader's
gestures pass between our own code and the page, and which way lets one core serve phones and computers. Most ways pass
messages or answer requests, and each of those copies a picture at least twice. Three ways can hand a picture to the
page with no copy when our code writes it straight into the memory the page reads, and each asks something in return:
CEF, by running our code inside the page's own process (a new interface); Electron, the same but with two of that
process's protections switched off (its sandbox, and the wall between the page's script and ours); Windows' WebView2, by
a block of shared memory, but only to the page's main thread, not to the worker where our downloader runs. On a Mac the
web view is the iPhone's, with the same limits and later versions of each piece, so an iPhone app built for the Mac is
the same route. For one core across phones and computers there are two families. Keep the page everywhere: the web view
on each system, with our Rust core behind each system's channel; Tauri, of the tools read, is the one that does it with
no second language and one bridge on all five systems, at the price of copies. Or keep our Rust core and write the
screens natively: Compose (one Kotlin screen code for phones and computers) or Qt, where our core draws straight to the
screen as our desktop window already does. Nothing here was run; which of these deserves a trial follows the phone's
choice, since computers come second.
