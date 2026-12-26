# Can memory our Rust fills in the app reach our page's script and WebAssembly on iOS, with no copy or one?

*Written 2026-12-25 by one session. Labels: **source** (an official page or WebKit's source at the tag named, quoted),
**derived** (read in that source, holds at that tag), **theory**, **measured** (the iOS simulators on GitHub's runners:
behaviour, and times only between arms interleaved in one app on one runner, never a phone's). WebKit read at tag
**`WebKit-7626.1.17.10.8`** (`W:path:line`); JavaScriptCore at the same tag (`J:path:line`).* It follows
[`link-share-or-pass.md`](link-share-or-pass.md) (*LSP*, the copies counted from source) and
[`leanest-link-on-the-iphone.md`](leanest-link-on-the-iphone.md) (*LL*, every way to our worker held by the page's main
thread) and does not repeat them.

## The decision

| outcome | leads to |
| --- | --- |
| a public door shares or passes, exact, from a worker, or on the main thread at a price stated | an arm beside the scheme and the local socket; its kit goes to the total-cost trial's form |
| none | the table of doors below, each with the line or the run that closes it, and the leanest that stands |

## Predictions (*theory*, written before the first counted run)

* **P1.** iOS 27's named buffer over a page-aligned read-only mapping is **live**: a write through the app's writable
  mapping of the same file shows in a string read before it and in one read after (`MAP_MEM_VM_SHARE`, *LSP* §2.2).
  Over an unaligned span it is a **snapshot** (`mach_vm_remap` with copy). Refuted by: the aligned one unchanged.
* **P2.** The buffer is not reachable from a worker (`window.webkit`, *LSP*): `typeof self.webkit` is `undefined` there.
* **P3.** Turning the buffer's string into bytes: the plain loop is exact; `TextEncoder.encodeInto` is **not** (UTF-8
  makes units above 0x7F two or three bytes, and lone surrogates U+FFFD); WebAssembly's string builtins, where
  JavaScriptCore offers them, are exact and write into the decoder's own memory, so that pass is the decoder's input
  copy itself. Each costs several times a plain 1 MiB copy (a call or a load a 16-bit unit); refuted by any exact arm
  within 2× of the copy.
* **P4.** A file the app hands to an `<input type=file>` through `runOpenPanelWithParameters` (iOS 18.4) is read exact
  in the page and in our worker; the worker's read waits for the page's main thread, as the scheme's `fetch` does
  (*LL* S2: a worker's loads go through the document's main thread). A rewrite in place is either seen or an error; the
  grown file is an error (a `File` is a snapshot by the File API).
* **P5.** JavaScriptCore in the app's process wraps our memory with no copy, live both ways
  (`JSObjectMakeArrayBufferWithBytesNoCopy`), and offers no `Worker`, `fetch` or `document`: our page cannot run there.

## Protocol

`lab/devices/memory-doors/`: one app (`Doors.swift`) with a `WKWebView` on its own scheme and the page
(`page/doors.js`, `page/doors-worker.js`). It runs once on each of the oldest and newest iOS 26 and iOS 27 simulator
runtimes of two runners (`macos-26`; `xcode-27`, the label GitHub gives macOS 27 with Xcode 27), on an iPhone 17, by
`.github/workflows/iphone-memory-doors.yml`:

1. JavaScriptCore in the app: our 1 MiB as an `ArrayBuffer` without a copy; read, written by the app, written by
   script; what the context offers; the copier module compiled and run there.
2. Named buffers (only where `addBuffer:name:contentWorld:` answers): `live` (a page-aligned read-only mapping of a
   file the app also maps writable), `liveOff` (the same, 16 bytes in), `heap` (ordinary memory). Read, the app writes
   the other pattern through its writable mapping, read the held string and a fresh one.
3. Strings into bytes, 1 MiB each, five rounds in a seeded order after one warm-up of each arm: the plain copy of an
   `ArrayBuffer` (the yardstick), and for each source (a string the page makes, 16-bit and 8-bit; the buffer's
   `asUTF16String` and `asLatin1String` where offered) each converter (`loop16`, `encodeInto`, WebAssembly with the
   string builtins, WebAssembly with `charCodeAt` imported from script; `latin1` for 8-bit). Each row exact or not.
4. Our worker: whether it sees `webkit`; a 1 MiB string posted to it and converted there.
5. The file door: the app clicks the page's file input by `evaluateJavaScript` (which WebKit runs with a user gesture,
   `W:Source/WebKit/UIProcess/API/Cocoa/WKWebView.mm:1281`) and answers the open panel with a 1 MiB file it wrote. Read
   on the main thread and in the worker (`FileReaderSync`, `arrayBuffer`); then, five rounds in a seeded order, the
   page holds its main thread 500 ms while the worker answers a `ping` (control: the worker runs), reads the file, or
   `fetch`es 1 MiB from the app's scheme (control: held, *LL*); then the app rewrites the file in place, and grows it.
6. Mutants on the first runtime, one round each: `native` (the app spoils byte 1000 of every fill) and `page` (the
   page's `loop16` swaps each unit's bytes). Every exact check they touch must fail.

The bytes: byte *i* of pattern A is (31·*i* + 7) mod 256, of B one more. A run is counted when every runtime reaches
`done`; earlier runs are setup runs, listed with their commits.

## Results (*measured*, behaviour; times only between arms of one app on one runner)

**Runs.** Setup runs, each listed with its rows under [`iphone-memory-doors/runs/`](iphone-memory-doors/runs/):
51849326285 at `4e17596db` (iOS 26 only: the iOS 27 job hung to its limit and left no log), 51856917321 at `861414b91`
(iOS 26; iOS 27 hung again), 51862470730 at `82c11a2bb` and the iOS 27 job of 51865418978 at `76922e98e` (iOS 27
boots, then the app writes no row). **Counted, iOS 26:** run **51865418978** at **`76922e98e`**, the protocol at
`12d9d110f`: iOS 26.2 and 26.5 simulators, iPhone 17, Xcode 26.6, macOS 26 runner. *Amended 2026-12-26 00:40, after
the iOS 26 rows were seen:* a runner's job is counted on its own when every runtime of its major reaches `done`, since
the two runners fail apart; the protocol said the run as a whole.

| door | iOS 26.2 | iOS 26.5 | mutants (26.2, one round) |
| --- | --- | --- | --- |
| JavaScriptCore in the app: our 1 MiB without a copy | exact; the app's later write seen by script, and script's by the app | same | `native`: not exact |
| JavaScriptCore: what it offers | `WebAssembly` and `Atomics`; no `Worker`, `fetch`, `document`, `setTimeout`, `queueMicrotask`, `TextEncoder`, `TextDecoder`, `crypto`, `SharedArrayBuffer`, `OffscreenCanvas`, `createImageBitmap`, `VideoDecoder`; the copier module runs exact (a simulator: its JIT is the Mac's, see limits) | same | — |
| named buffer | not offered (`addBuffer:name:contentWorld:` does not answer) | same | — |
| our worker sees `webkit` | no (`undefined`) | no | — |
| a 1 MiB string posted to our worker, converted there | exact | exact | — |
| file door: the app opens the panel and answers it | the panel asked, the file handed (1 MiB) | same | — |
| file: read on the main thread, in the worker (`FileReaderSync`, `arrayBuffer`) | exact, exact, exact | same | `native`: none exact |
| file: after the app rewrites it in place; after it grows it | the old bytes (A) both times, main thread and worker | same | — |
| **held main thread, 500 ms: worker `ping` (control)** | answered at the hold's start, 5 of 5 (499–501 ms before its end) | 5 of 5 (500 ms) | — |
| **held: worker reads the file** | after the hold, 5 of 5 (37–42 ms after its end), exact | 5 of 5 (27–41 ms after), exact | `native`: not exact |
| **held: worker `fetch`es 1 MiB from the app's scheme (control)** | after the hold, 5 of 5 (9–33 ms after), exact | 5 of 5 (5–33 ms after), exact | `native`: not exact |
| **held: 1 MiB over a data channel, both ends in our worker** | **during the hold, 5 of 5** (267–417 ms before its end), exact | **during the hold, 5 of 5** (394–436 ms before), exact | `page`: not exact |

**Strings into bytes**, ms a MiB, median of five rounds of 16 MiB each (runner times, arms interleaved; the yardstick is
the plain copy of an `ArrayBuffer`):

| source → converter | exact | iOS 26.2 | iOS 26.5 |
| --- | --- | --- | --- |
| `ArrayBuffer` → copy (yardstick) | yes | 0.25 | 0.12 |
| page's 16-bit string → `loop16` | yes | 0.63 | 1.00 |
| page's 16-bit string → WebAssembly, string builtins | yes | 2.19 | 2.44 |
| page's 16-bit string → WebAssembly, `charCodeAt` imported | yes | 2.31 | 2.31 |
| page's 16-bit string → `TextEncoder.encodeInto` | **no** (1 556 480 bytes for 1 048 576) | 5.50 | 5.31 |
| page's 8-bit string → `latin1` loop | yes | 1.62 | 1.13 |

JavaScriptCore on iOS 26 offers WebAssembly's string builtins: a module compiled with `{builtins: ["js-string"]}`
instantiates with no import given (`converters` in every page row). The `page` mutant's `loop16` is not exact.

**iOS 27.** *Pending.*

## Doors read in source and in official pages

Each door a native part could use to put bytes before our page's script, in the order the brief gives. **Public**: in
the SDK for any app. **Private**: WebKit SPI, refused at App Review (*theory*: Apple's review guideline on non-public
API, not fetched here). **Not offered**: no such door exists.

| door | standing | what closes it or what it costs (labelled) |
| --- | --- | --- |
| **named buffer** (`addBuffer:name:contentWorld:`) | public, iOS 27 | `WK_API_AVAILABLE(macos(27.0), ios(27.0), visionos(27.0))` (`W:Source/WebKit/UIProcess/API/Cocoa/WKUserContentController.h:152`); a page-aligned span in a region that is readable and not writable is wrapped, not copied: `if (isInReadOnlyRegion(dataSpan)) sharedMemory = WebCore::SharedMemory::wrapMapWithZeroedEdges(dataSpan);`, else `SharedMemory::copyBuffer` (`WKUserContentController.mm:262-271`, derived); the page gets a string over the mapping, `ExternalStringImpl::create(spanReinterpretCast<const char16_t>(m_sharedMemory->span()), …)` (`W:Source/WebKit/WebProcess/UserContent/SharedMemoryJSBuffer.cpp:49`), no copy. Live or not, and the pass into bytes: §Results. |
| **WebGPU or WebGL texture, a video frame, from an `IOSurface`** | not offered | WebGPU's external texture takes `required (HTMLVideoElement or WebCodecsVideoFrame) source;` (`W:Source/WebCore/Modules/WebGPU/GPUExternalTextureDescriptor.idl:33`); a `VideoFrame` is made from a `CanvasImageSource`, another frame, or `[AllowShared] (ArrayBufferView or ArrayBuffer) data` (`W:Source/WebCore/Modules/webcodecs/WebCodecsVideoFrame.idl:48-50`): every source is already the page's. No public WebKit API takes an `IOSurface` from the app (not found in `WKWebView.h`, `WKUserContentController.h`, `WKURLSchemeHandler.h`). A video the app serves would pass a lossy codec: not exact (*theory*). |
| **WebCodecs, `ImageBitmap`, a media source** | not a door | each takes bytes the page already holds (*derived* from their constructors, as above); they come after a door, not instead of one |
| **a file handed by the app**: `<input type=file>` answered by `runOpenPanelWithParameters` | **public, iOS 18.4**; works (§Results) | `WK_API_AVAILABLE(macos(10.12), ios(18.4), visionos(2.4))` (`W:Source/WebKit/UIProcess/API/Cocoa/WKUIDelegate.h:295`); the app can open the panel itself, since `evaluateJavaScript` runs with `forceUserGesture:YES` (`W:Source/WebKit/UIProcess/API/Cocoa/WKWebView.mm:1281`). On iOS WebKit **copies each file** the app names: `[WKFileUploadPanel _moveToNewTemporaryDirectory:url … asCopy:YES]` (`W:Source/WebKit/UIProcess/Cocoa/UIDelegate.mm:920`, under `#if PLATFORM(IOS)`), so the page reads a snapshot, one whole-file copy a pick. A worker's read is a `ThreadableLoader` (`W:Source/WebCore/fileapi/FileReaderLoader.cpp:124,129`), so it goes through the page's main thread (*LL* S2). |
| **drag and drop** | not a door | needs a person's touch on the web view (*theory*: no API makes a drop session without one) |
| **`loadFileRequest:allowingReadAccessToURL:`** | out: the origin | the page's origin becomes `file:` (*LSP* §3) |
| **a website data store the app fills** (origin private file system, Cache, IndexedDB) | not offered | `WKWebsiteDataStore` fetches and removes records, and from iOS 26 `fetchDataOfTypes:` and `restoreData:` a "serialized blob" (`W:Source/WebKit/UIProcess/API/Cocoa/WKWebsiteDataStore.h:96,102`), but only of local storage: `if ([dataType isEqualToString:WKWebsiteDataTypeLocalStorage])`, anything else `"This API does not support fetching: "` (`WKWebsiteDataStore.mm:605-611`). Strings, a private format, the whole store at once: no frame route. The files on disk are WebKit's private layout (*LSP* §3). |
| **a WebRTC data channel on the loopback**, its ends in our worker | public (`RTCPeerConnection`, `Exposed=(Window,Worker)` channels, `W:Source/WebCore/Modules/mediastream/RTCDataChannel.idl:32`); **the one door found that skips the page's main thread** (*derived*, tried in §Results) | packets reach the web process off the main thread: `void LibWebRTCNetwork::signalReadPacket(…)` `ASSERT(!WTF::isMainRunLoop());` (`W:Source/WebKit/WebProcess/Network/webrtc/LibWebRTCNetwork.cpp:134-136`); a channel whose end lives in a worker is handed each message by `ScriptExecutionContext::postTaskTo(*m_contextIdentifier, …)`, and only a channel with no context goes by `callOnMainThread` (`W:Source/WebCore/Modules/mediastream/libwebrtc/LibWebRTCDataChannelHandler.cpp:228-236`); a channel moved to a worker in the same process keeps that handler (`RTCDataChannel.cpp:367-368`). Costs (*theory*): the app must speak ICE, DTLS and SCTP (no Apple framework does; a Rust stack would); DTLS and SCTP in both processes; the packets cross WebKit's network process as the WebSocket's do; whether WebKit accepts a candidate on 127.0.0.1 from the app is not read. |
| **`WKWebExtension` native messages** | public, but text | `webExtensionController:sendMessage:(id)message toApplicationWithIdentifier:…` (`W:Source/WebKit/UIProcess/API/Cocoa/WKWebExtensionControllerDelegate.h:188`): a JSON-like `id`, as the script messages (*LSP*); our page would also have to be an extension's |
| **the inspector, injected bundles, remote object registries** | private | `_WKRemoteObjectRegistry`, `WKWebProcessPlugIn` and the inspector's channel are SPI (underscore-prefixed or not in the iOS SDK's headers, *derived* from the public headers' absence); refused at App Review (*theory*) |
| **JavaScriptCore in the app's own process** | public, but not our page | `JSObjectMakeArrayBufferWithBytesNoCopy … JSC_API_AVAILABLE(macos(10.12), ios(10.0))`, "A JSObjectRef Array Buffer whose backing store is the same as the one pointed to by bytes" (`J:Source/JavaScriptCore/API/JSTypedArray.h:151,154`); no `document`, `Worker`, `fetch` or timers (§Results); and on an iPhone no JIT unless the process holds `dynamic-codesigning` or `com.apple.developer.cs.allow-jit` (`J:Source/JavaScriptCore/jit/ExecutableAllocator.cpp:136`), which an App Store app does not (*theory*). So our decoders could run there only as WebAssembly without a JIT, and the painter not at all; the bytes would still have to reach the web view by one of the doors above. |
| **BrowserEngineKit** | public, but not for us | "Create a browser that renders content using an alternative browser engine." (O1); "In apps that aren't browsers, you can embed only an alternative browser engine of which you have ownership" (O1); "Support for alternative browser engines varies by geographic region: To request the entitlements in the EU … To request the entitlements in Japan" (O1); iOS 17.4 (O1's platforms). It replaces WebKit rather than opening it: no door into a `WKWebView`. |

## Sources (fetched 2026-12-25 UTC)

* **O1** BrowserEngineKit, <https://developer.apple.com/documentation/browserenginekit> (its JSON form), quoted above.
* **O2** GitHub's runner images, `images/macos/xcode-27-arm64-Readme.md` (image `20261216.0451.1`): "macOS 27.0.1",
  Xcode 27.0 to 27.3, "Simulator - iOS 27.0" to "Simulator - iOS 27.3"; the runner label `xcode-27` (the images'
  `README.md`).
* WebKit and JavaScriptCore at `WebKit-7626.1.17.10.8`, at the lines cited.

## Fixtures and limits

Simulators on GitHub's runners: the simulator runs as a macOS process, so what an iPhone's sandbox and code signing
forbid (JIT in an app's own process, `J:Source/JavaScriptCore/jit/ExecutableAllocator.cpp:136`) may be allowed here;
behaviour that depends on them is labelled. No iPhone, no phone time. One tag of WebKit; what an iOS build ships is
closed.
