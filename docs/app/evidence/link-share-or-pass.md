# Can a frame go from the app's Rust to our decoder with no more copies than the page's own WebTransport makes?

*Written 2026-12-25 by one session. **Read only: nothing was built or run for this page.** Engine source read at
**Chromium `162.0.8239.0`** (GitHub mirror of `chromium/src`; `C:path:line`), its QUIC stack **quiche
`625458a86211cf41a3d1a0a23889093aeb082f74`** (the tag's `DEPS`; `Q:path:line`), **WebKit `WebKit-7626.1.17.10.8`**
(`W:path:line`), and the app side's QUIC, **quinn-proto 0.11.19** and **quinn 0.11.11** from crates.io, the versions
`patched/` builds (`R:path:line`). Platform pages fetched 2026-12-25, quoted in §Sources (P-n). Labels: **source** (the
engine's or a vendor's words, quoted), **derived** (read in source at the tag named, holds at that tag), **theory**
(reasoned, not read or run), **not found**, **measured** (only where an earlier page measured it, cited). Which Android
WebView or iOS release carries each tag is **not found**. Short names: *LL* [`local-link-cost.md`](../../native/evidence/local-link-cost.md),
*VS* [`viewer-without-socket.md`](../../native/evidence/viewer-without-socket.md), *RL* [`routes-without-a-link.md`](routes-without-a-link.md),
*WA* [`ways-into-an-app.md`](ways-into-an-app.md), *PW* [`port-to-worker.md`](port-to-worker.md), *CD* `channels-desktop.md`
(`claude/channels-desktop`, `f424c0e11`).*

## The decision

| outcome | leads to |
| --- | --- |
| on a phone, a way brings a coded frame from the app's Rust to our decoder with no more copies than the page's own WebTransport makes | on that phone the native transport costs no more than the browser's own: the page kept whole with only the transport native meets its bar |
| none does | the least extra, named and counted |

**How a copy is counted.** From the decrypted QUIC payload in user memory to the decoder's input in its WebAssembly
memory. The kernel's copy out of the socket and the decryption pass are paid once by every QUIC stack and listed apart;
the decoder's own input copy is paid by every way and shown as **+D**. A copy inside a closed system library
(Network.framework, CFNetwork, `NSURLSession`) is **not read** and left out of both sides, so iOS's page-side counts are
a floor.

## The answer

1. **Android: yes, and one way does better (derived).** The page's own WebTransport makes **3 + D** past decryption:
   quiche's reassembly, the read into a 256 KiB shared-memory pipe to the renderer, and the `Uint8Array` the stream
   hands out. The app's port carrying a `byte[]` makes **3 + D** for a message above 64 KiB, a tie, and **4 + D** at or
   below it, the bytes serialised into the message and copied out (a floor: how that message crosses is not read). The
   app's `SharedArrayBuffer` makes
   **1 + D**: quinn's chunk written into memory the page sees, then the decoder's input taken from it. In a WebView the
   network service runs **in the app's own process** (WebView forces it, `C:android_webview/lib/aw_main_delegate.cc:255-257`;
   WebView's README: "Android WebView aims to run with the Network Service in-process"), so the page's own WebTransport
   already crosses from the app's process to the renderer once, through shared memory: a native part crosses the same
   boundary, and nothing of that hop is extra.
2. **iOS: a tie at best, and the page's main thread is in the path of the page's own WebTransport too (derived).**
   WKWebView's WebTransport makes **4 + D** from our worker (3 + D on the page's main thread): a copy WebKit itself
   marks "unnecessary" out of Network.framework's buffer, the IPC message, a copy to post to the worker, the
   `ArrayBuffer`; read into a BYOB view (the client's `readMin`), one more: **5 + D** and 4 + D. Every byte lands on the web process's **main thread** first (`ASSERT(RunLoop::isMain())`) and is
   posted to the worker from there. The app's scheme, read by our worker, makes **3–5 + D** and passes the same main
   thread, and **the app's main thread as well, its caller waiting**. iOS 27's named buffers make **0–1** copies into the
   web process and none into a string, then **one pass in script** on the page's main thread turns the string into the
   decoder's input: fewer copies than the page's WebTransport, but slower copies (theory) and one-way, one buffer at a time.
3. **Shared memory, from source.** Android's is real and promised: an `android.os.SharedMemory` mapped by the renderer
   as a JavaScript `SharedArrayBuffer` with no copy, sent once with ports, isolation required, in an androidx **alpha**.
   iOS shares only one way: a named buffer is a virtual-memory share of app memory **only when it lies page-aligned in
   a read-only region**, otherwise a copy or a copy-on-write snapshot. *Corrected 2026-12-27, twice:* first to "at the train
   the iOS 27.2 simulator runs (`WebKit-7625.2.8.10.7`) any span of a read-only region is shared"; now: the rule is a
   read-only mapping whose start and length are multiples of `vm_page_size`, live at `WebKit-7625.2.8.10.7` (*measured*,
   run 52155015626) and the only span `wrapMapWithZeroedEdges` shares at the tag read here (*derived*); an unaligned span
   is live on the 625 train (*measured*, 16 bytes in) and a snapshot from the 626 train by source
   ([`iphone-memory-doors.md`](iphone-memory-doors.md) §Doors). No other share is offered (a file, WebAssembly
   memory, a GPU surface: §3).
4. **Pass, from source.** A large `ArrayBuffer` on Android's port **does** travel in shared memory above **64 KiB**
   (`mojo_base::BigBuffer`), but it is copied in and copied out: a carrier, not a share; at or below, its bytes go
   inside the message, one copy more. WebKit encodes a `SharedBuffer`
   of 4 096 B or more by **copying it into new shared memory**, which the web process maps and then **copies again**
   into a `SharedBuffer` of its own (the open item of *LL* §Fixtures, closed here).
5. **Verdict (derived for the counts, theory for what follows; scope §Fixtures).** Android: the page kept whole with a
   native transport costs no more copies than the browser's own WebTransport by the port for messages above 64 KiB and
   one more at or below it (4 + D, a floor), and two fewer by shared memory, the main thread out of the path in both (the port's arrivals in our worker: *PW*, measured on an emulator).
   iOS: the scheme ties the page's own WebTransport in copies within one, and both wait for the page's main thread; the
   least extra is **the app's main-thread hop**, with the caller waiting, on every `didReceive` (§2.2). Whether a
   freer path exists on iOS is LINK-IPHONE-LEAN's to try; how lean Android's ring can be is LINK-RING-LEAN's.

## 1. The control: the page's own transports, socket to `ArrayBuffer`

### 1.1 Android WebView (Chromium `162.0.8239.0`)

**Where the network code runs (derived).** `IsInProcessNetworkServiceImpl` returns true on Android for a device of 1 077
MiB or less (`C:content/browser/network/network_service_util_internal.cc:55-61`) and otherwise follows
`kNetworkServiceInProcess` (`:64`), which is `FEATURE_ENABLED_BY_DEFAULT` under `BUILDFLAG(IS_ANDROID)`
(`C:content/public/common/content_features.cc:722-725`). WebView's own README: "Android WebView aims to run with the
Network Service in-process (`features::kNetworkServiceInProcess`) … This feature is enabled by default"
(`C:android_webview/browser/network_service/README.md:13-17`). WebView forces it whatever the memory rule and the
feature: "Have the network service in the browser process even if we have separate renderer processes." then
`content::ForceInProcessNetworkService();` (`C:android_webview/lib/aw_main_delegate.cc:255-257`, derived; *corrected
2026-12-25*, it was theory). WebView's browser process is the app's process (theory, from WebView's design), so **the QUIC stack of the page's own WebTransport runs in the app's process**,
and the renderer is the one other process a frame enters.

| step | WebTransport stream (`services/network/web_transport.cc`) | `fetch` body over HTTP/3 | WebSocket to the server |
| --- | --- | --- | --- |
| socket to user memory | 1 (kernel) | 1 | 1 |
| decryption | into a separate aligned buffer: `ABSL_CACHELINE_ALIGNED char buffer[kMaxIncomingPacketSize]` (`Q:quiche/quic/core/quic_framer.cc:1571`) | the same | TLS (not read) |
| reassembly | `memcpy(dest, source, bytes_to_copy)` into the stream's blocks (`Q:quiche/quic/core/quic_stream_sequencer_buffer.cc:242`): **1** | the same: **1** | — |
| into the pipe to the renderer | `writable_->BeginWriteData` then `incoming_->Read(absl::MakeSpan(chars))` straight into the pipe's memory (`C:services/network/web_transport.cc:381-403`; the sequencer's `memcpy`, `Q:…/quic_stream_sequencer_buffer.cc:279`): **1**; the pipe is 256 KiB (`web_transport.cc:1443`, `1, 256 * 1024`) | `NetToMojoPendingBuffer::BeginWrite`, the read made into the pipe (`C:services/network/url_loader.cc:1523,1582`): **1** | the read buffer into the pipe (`C:services/network/websocket.cc:865`, *LL* §2.1): **1** |
| into script | `DOMUint8Array::Create(source)`, or `view.copy_prefix_from` into a BYOB view (`C:third_party/blink/renderer/modules/webtransport/incoming_stream.cc:288,293`): **1** | `DOMUint8Array::CreateOrNull`, or `copy_prefix_from` into a BYOB view (`C:third_party/blink/renderer/core/fetch/body_stream_buffer.cc:609,615`): **1**; the client's join 0–1 | a message's earlier parts 0–1, `DOMArrayBuffer::Create(data)` (`C:third_party/blink/renderer/modules/websockets/dom_websocket.cc:681`): **1** |
| **copies past decryption** | **3 + D** | **3–4 + D** | **2–3 + D** past TLS |
| processes, threads | the app's process (network service thread) → the renderer, by shared memory; then the stream's own thread, our worker when the session lives there (theory: the pipe is read on its context's thread) | the same | the same |

### 1.2 WKWebView (WebKit `WebKit-7626.1.17.10.8`)

| step | WebTransport stream | `fetch` body | WebSocket |
| --- | --- | --- | --- |
| inside the system library | Network.framework: kernel, decryption, reassembly **not read** | CFNetwork **not read** | `NSURLSessionWebSocketTask` **not read** |
| out of the library | `vectorFromData`: `request.append(buffer)` over `dispatch_data_apply_span`, under WebKit's own "FIXME: Not only is this an unnecessary string copy" (`W:Source/WebKit/NetworkProcess/webtransport/cocoa/NetworkTransportStreamCocoa.mm:261-275`): **1** | — | `span(message.data)` (`W:Source/WebKit/NetworkProcess/cocoa/WebSocketTaskCocoa.mm:113`): 0 |
| network process → web process | `Messages::WebTransportSession::StreamReceiveBytes(identifier, bytes, …)` (`W:Source/WebKit/NetworkProcess/webtransport/NetworkTransportSession.cpp:79`): the span encoded into the message, **1**; a body over `inlineMessageMaxSize = 4096` goes out of line with `MACH_MSG_VIRTUAL_COPY` (`W:Source/WebKit/Platform/IPC/cocoa/ConnectionCocoa.mm:59,336,371`; a virtual copy, theory) | `IPC::SharedBufferReference { buffer }` (`W:Source/WebKit/NetworkProcess/NetworkResourceLoader.cpp:2916`), serialised by `SharedMemory::copyBuffer` unless already shared memory (`W:Source/WebKit/Platform/IPC/SharedBufferReference.cpp:68`): **1**; mapped read-only on the other side (`:54`), 0 | `DidReceiveBinaryData(std::span<const uint8_t> data)` (`W:Source/WebKit/WebProcess/Network/WebSocketChannel.messages.in:31`): **1**; then `client->didReceiveBinaryData({ data })` into a `Vector` (`W:Source/WebKit/WebProcess/Network/WebSocketChannel.cpp:325`): **1** |
| the web process's main thread | the message is dispatched there (`W:Source/WebKit/WebProcess/Network/NetworkProcessConnection.cpp:132-135`) | the loader runs there | there |
| to our worker | `ASSERT(RunLoop::isMain()); ScriptExecutionContext::postTaskTo(m_contextID, [identifier, data = Vector<uint8_t> { data }, …` (`W:Source/WebCore/Modules/webtransport/WorkerWebTransportSession.cpp:118-119`): **1** | `WorkerThreadableLoader::MainThreadBridge::didReceiveData` posts `buffer = Ref { data }` (`W:Source/WebCore/loader/WorkerThreadableLoader.cpp:267-271`): 0 | `WorkerThreadableWebSocketChannel::Peer::didReceiveBinaryData`, `ASSERT(isMainThread())`, the vector moved (`W:Source/WebCore/Modules/websockets/WorkerThreadableWebSocketChannel.cpp:269-279`): 0 |
| into script | `ArrayBuffer::tryCreateUninitialized` then `memcpySpan` (`W:Source/WebCore/Modules/webtransport/WebTransportReceiveStreamByteSource.cpp:140-142`): **1**; the default reader takes that buffer by `transferArrayBuffer`, 0 (`W:Source/WebCore/Modules/streams/ReadableByteStreamController.cpp:364`), a BYOB view (the client's `readMin`, `client/transport/ts/frame-session.ts:19-21,202-208`) one more, `memcpySpan(currentView->mutableSpan()…` (`:324`): **+1** | `buffer.tryCreateArrayBuffer()` (`W:Source/WebCore/Modules/fetch/FetchResponse.cpp:447`), which allocates and `copyTo` (`W:Source/WebCore/platform/SharedBuffer.cpp:237-242`): **1** | the `ArrayBuffer`: **1** (theory) |
| **copies past the library** | **3 + D** on the main thread, **4 + D** in a worker; by BYOB 4 + D and **5 + D** | **2 + D**, the client's join 0–1 | **3 + D** |
| main thread in the path from a worker | **yes** | **yes** (*PW* measured the same for a scheme load, I2) | **yes** (*PW*, I2, now read at a line) |

**What of a native link is extra to the engine's own.** On Android the cross-process hop and its shared-memory pipe are
the engine's own (§1.1). On iOS the network process → web process hop and the web process's main thread are the
engine's own (§1.2): a native part's link adds only what lies on the app's side of the web process.

## 2. Share and pass, each way against its control

### 2.1 Android

The app's QUIC is quinn: it decrypts in place (`decrypt_in_place(packet, header, payload.as_mut())`,
`R:quinn-proto-0.11.19/src/crypto/rustls.rs:630`), keeps the payload's `Bytes` without copying (the assembler's comment:
"we use reference-counted buffers in order to prevent copying", `R:quinn-proto-0.11.19/src/connection/assembler.rs:208-209`;
a rare defragmenting copy past a threshold, `:213-215`), and `read_chunk` hands those `Bytes` out
(`R:quinn-0.11.11/src/recv_stream.rs:172`), while `read(&mut buf)` copies them once (`put_slice`, `:149`).

| way | copies past decryption | how (derived unless marked) | threads | needs | in the trials, lines (non-blank, non-comment, at `63d2333c8`) |
| --- | --- | --- | --- | --- | --- |
| **page's own WebTransport** (control) | **3 + D** | §1.1 | network service → our worker | WebTransport in WebView | 0 added |
| **port, `byte[]`** (`WebMessageCompat(byte[])`) | **3 + D** above 64 KiB, **4 + D** at or below (a floor): Rust into a Java `byte[]` 1 (JNI, theory); `mojo_base::BigBuffer big_buffer(array_buffer->GetLength()); array_buffer->CopyInto(…)` (`C:third_party/blink/common/messaging/string_message_codec.cc:220-221`), the Java array read by `JavaByteArrayToByteSpan` (`C:content/browser/android/message_payload.cc:56-59`) 1; at or below 64 KiB the `BigBuffer` is inline (`bytes_ = base::HeapArray<uint8_t>::Uninit(size)`, `C:mojo/public/cpp/base/big_buffer.cc:87-92`) and mojo serialises its bytes into the message (`return buffer.byte_span();`, `C:mojo/public/cpp/base/big_buffer_mojom_traits.cc:56-59`; `memcpy(data, input->storage(), input->size() * sizeof(DataElement))`, `C:mojo/public/cpp/bindings/lib/array_serialization.h:144`) **+1**, the inline message's crossing (ipcz) not read; the renderer reads a `BigBufferView` over the message (`blink_transferable_message_mojom_traits.cc:172-178`) and copies out, `array_buffer_contents.ByteSpan().copy_from(contents_data)` (`C:third_party/blink/renderer/core/messaging/blink_transferable_message_mojom_traits.cc:183`) 1 | the app's thread → our worker when the page hands the port on (*PW* A1, measured on an emulator) | `WEB_MESSAGE_ARRAY_BUFFER` (*VS*) | `Carrier.kt` 120 (both Android forms), `app-session.ts` 176 |
| **shared memory** (`androidx.webkit.SharedArrayBuffer`) | **1 + D**: quinn's chunk written into the mapping (1; the address from the direct `ByteBuffer` that `mapAndCreateByteBuffer` returns, `C:content/public/android/java/src/org/chromium/content_public/browser/SharedArrayBuffer.java`, by JNI's `GetDirectBufferAddress`, theory), then the decoder's input read from a view of it | the main thread **once**: the buffer goes only "over its own frame interface" to the window (`C:third_party/blink/common/messaging/string_message_codec.cc:230-238`; `AwContents::PostSharedArrayBufferMessageToMainFrame`, which carries `embedder_message->ports` with it, `C:android_webview/browser/aw_contents.cc:675-715`); the page posts buffer and port to our worker, then each arrival is a short text on the port (theory) | isolation (§2.1.1), the androidx alpha, `WEB_MESSAGE_SHARED_ARRAY_BUFFER` (`C:android_webview/support_library/boundary_interfaces/src/org/chromium/support_lib_boundary/util/Features.java:547`, offered at this tag, `SupportLibWebViewChromiumFactory.java:167`) | as the port; *VS* ran it with 3 copies (into the ring, `ring.slice`, the decoder's input): `ring.slice` is the one LINK-RING-LEAN removes |
| **the app's scheme** (`shouldInterceptRequest`) | 4–5 + D (*LL* §2.1, not redone) | a pool thread and back per 64 KiB (*LL*) | none | — |
| **loopback WebSocket** | 4–6 + D (*LL* §2.1) | as the page's WebSocket | cleartext to loopback | `ws-session.ts` unchanged |

**Does a large `ArrayBuffer` on the port travel as shared memory? Yes, above 64 KiB, and it is still two copies.**
`static constexpr size_t kMaxInlineBytes = 64 * 1024;` (`C:mojo/public/cpp/base/big_buffer.h:85`); `if (size >
BigBuffer::kMaxInlineBytes)` it allocates `base::UnsafeSharedMemoryRegion::Create(size)` (`C:mojo/public/cpp/base/big_buffer.cc:53-63`).
The header's words: "it may serialize as either an inlined array of bytes or as a shared buffer handle with the payload
copied into the corresponding shared memory region" (`big_buffer.h:63-66`). The copy in and the renderer's copy out
(above) stay, and above 64 KiB nothing else is copied. *Corrected 2026-12-25:* this paragraph said "only the message's
size limit goes", which holds only above 64 KiB; at or below, the bytes are copied into the message as well (the row
above), so the port is 4 + D there, a floor.

**What the renderer does with the shared buffer (derived).** It wraps the mapping with no copy:
`ArrayBufferContents contents(…std::move(region)), /*offset=*/0, size, ArrayBufferContents::kShared)`
(`C:third_party/blink/renderer/core/frame/web_local_frame_impl.cc:940-948`), backed by the app's
`SharedMemory.create(name, size)` (`SharedArrayBuffer.java`, `allocate`).

#### 2.1.1 Android's `SharedArrayBuffer`: its state today

* **The release.** androidx's release notes list it under **1.19.0-alpha03** (December 02, 2026): "Adds
  SharedArrayBuffer which supplies a ByteBuffer for the shared memory, this can be used in WebMessageCompat for
  WebViewCompat#postWebMessage and JavaScriptReplyProxy#postMessage" (P1); the class's reference page says "Added in
  1.19.0-alpha04" (P2). The latest stable is 1.18.0, the latest alpha 1.19.0-alpha04 of December 16, 2026 (P1).
  **What keeps it alpha: not found**: neither page names a reason; the class carries no `@Experimental` mark on its page
  (P2), only the alpha line.
* **From which WebView.** The feature is offered at Chromium `162.0.8239.0` (above); its first WebView, 159, is as
  *LL* §2.1 and *VS* give it, not re-read here.
* **Isolation.** `JsReplyProxy` throws "Cannot send SharedArrayBuffer to a frame that is not cross-origin isolated. If
  this was intended, consider allowing your origin with `Profile#setCrossOriginIsolatedAllowlist()`, and add the
  Document-Isolation-Policy header the page's response." (`C:android_webview/java/src/org/chromium/android_webview/JsReplyProxy.java:54-70`).
  The allowlist is in **stable** 1.18.0: "origins on the allowlist will be permitted to use these APIs despite not being
  fully cross-origin isolated" (P1).
* **A worker takes it**: a `SharedArrayBuffer` posted to a dedicated worker of the same agent cluster is shared, not
  copied (HTML's structured serialisation, theory here: not re-read); Blink counts the case
  (`kMessageEventSharedArrayBufferSameAgentCluster`, `C:third_party/blink/renderer/core/messaging/message_port.cc:486`).
* **No notification, and untrusted.** P2: "Shared memory provides no notification when its contents change. An
  application that needs to observe writes made by web content has to read the buffer again, or has to be told by web
  content through a separate message." and "Any web content that holds this buffer can write arbitrary data into it at
  any time. Treat the contents as untrusted input." A write by native code wakes no `Atomics.wait` or `waitAsync`
  (theory: only a script agent's `Atomics.notify` wakes a waiter), so arrivals come by a message on the port or by
  polling; the ring's order across Rust's and script's memory models is LINK-RING-LEAN's to show.

### 2.2 iOS

| way | copies past quinn's chunk | how (derived unless marked) | threads | needs |
| --- | --- | --- | --- | --- |
| **page's own WebTransport** (control) | **4 + D** in our worker, 3 + D on the main thread, past Network.framework; one more each by BYOB (§1.2) | §1.2 | the network process → the web process's main thread → our worker | WebTransport on in the web view (*WA* a24: not known by default) |
| **the app's scheme**, a streamed response read by our worker (*WA* a1) | **3–5 + D**: Rust into `Data` 0–1 (0 with a no-copy `Data`, theory); `WebCore::SharedBuffer::create(data.get())` wraps the `NSData` (`W:Source/WebKit/UIProcess/API/Cocoa/WKURLSchemeTask.mm:127`), 0; `Messages::WebPage::URLSchemeTaskDidReceiveData(…, WTF::move(buffer))` (`W:Source/WebKit/UIProcess/WebURLSchemeTask.cpp:198`), the buffer serialised by `toIPCData`: under `minimumPageSize = 4096` as spans, else `SharedMemory::copyBuffer(*this)` (`W:Source/WebCore/platform/SharedBuffer.cpp:53,139,149`), **1**; the web process maps it and `return SharedBuffer::create(sharedMemoryBuffer->span())` (`SharedBuffer.cpp:86-89`), which builds `DataSegment::create(data)` from the span (`:478-479`), **1**; to our worker by reference (§1.2), 0; `tryCreateArrayBuffer`, **1**; the client's join 0–1 | **the app's main thread**: `didReceiveData` runs `getExceptionTypeFromMainRunLoop` (`WKURLSchemeTask.mm:130`) and `ASSERT(RunLoop::isMain())` (`WebURLSchemeTask.cpp:177`); then the web process's main thread (`WebURLSchemeTaskProxy`, a `WebPage` message) → our worker | iOS 11 (*WA* a1) |
| **named buffers** (*WA* a13; `addBuffer:name:contentWorld:`) | **0–1 into the web process, then one pass in script**: if the bytes lie in a read-only region, `SharedMemory::wrapMapWithZeroedEdges(dataSpan)` (`W:Source/WebKit/UIProcess/API/Cocoa/WKUserContentController.mm:237-263`), which for a page-aligned span is `wrapMap`, a `MAP_MEM_VM_SHARE` memory entry (`W:Source/WebCore/platform/cocoa/SharedMemoryCocoa.mm:155-166,241-247`), **0**; unaligned, a `mach_vm_remap(…, true, …)` copy-on-write snapshot with the edges copied (`:202,210-211`); otherwise `SharedMemory::copyBuffer`, **1**; the page reads `asUTF16String()`, an `ExternalStringImpl` over the mapping (`W:Source/WebKit/WebProcess/UserContent/SharedMemoryJSBuffer.cpp`), **0**; a script loop writes each 16-bit unit into the decoder's input: that pass **is** D, at script speed (theory) | the page's main thread (the buffers are on `window.webkit`, *WA* a13; in a worker **not found**; a string posted on is copied, theory); each frame an `addBuffer` sent to the web process and a notice by script (theory) | iOS 27 |
| **loopback WebSocket** | 4–5 + D (*LL* §2.2) | the web process's main thread, then our worker (§1.2, *PW* I2) | a listening socket closed in the background (*LL* L8) |
| **messages, `callAsyncJavaScript`** | base64 both ways (*LL* §2.2): out | the app's and the page's main threads | — |
| **memory shared both ways** | **not found** (*WA* a37, O133); a named buffer is read-only to the page | — | — |

**A live share on iOS?** A page-aligned read-only span is shared, not copied (`MAP_MEM_VM_SHARE`), so writes the app
makes later through a second, writable mapping of the same memory might show through it (theory, not tried, not
promised by any page read); an unaligned one is a snapshot. *Corrected 2026-12-27, twice:* first to "tried: both show
the app's later write"; now: on the iOS 27.2 simulator (the 625 train) both the page-aligned span and one 16 bytes in
show the app's later write, in a fresh string and in one held from before (*measured*, run 52155015626,
[`iphone-memory-doors.md`](iphone-memory-doors.md)); from the 626 train only a span whose start and length are
multiples of `vm_page_size` is shared, the unaligned one a snapshot by source (*derived*); no page promises either. The cheapest check: on a simulator, map one page twice,
read-only and read-write, `addBuffer` the read-only one, write through the other, and read `asUTF16String()` again.
That is LINK-IPHONE-LEAN's to try, not this page's.

**The script argument.** `callAsyncJavaScript`'s arguments are `NSNumber, NSString, NSDate, NSArray, NSDictionary, or
NSNull` (*LL* L6): no bytes, so how WebKit encodes them between processes is **not read**: the way is out by its types.

## 3. Shares the platforms do not offer

| way | standing | why (labelled) |
| --- | --- | --- |
| **a file both read**: the origin private file system's files | **out: not promised** | Chromium keeps them under `"File System"` (`C:storage/browser/file_system/obfuscated_file_util.cc:311-312`) by an obfuscated layout kept in a database (the class's name and §2's paths, derived); a file the app writes there is unknown to that database (theory), and no page of either platform promises the layout (not found). Reading would be cheap: a sync access handle in our worker reads with `backing_file_.Read(offset, data)` in the renderer (`C:third_party/blink/renderer/modules/file_system_access/file_system_access_regular_file_delegate.cc:57`), 1 copy, no message (derived); with the app's write, 2 + D (theory). On iOS the layout is not read. |
| **a file the app writes, read by a page loaded with `loadFileURL:allowingReadAccessToURL:`** (iOS, *WA* a15) | **out: the origin** | the page's origin becomes `file:`, so WebTransport, storage and our server's origin rules change (theory); the read goes through the network process's closed loader, then `SharedMemory::copyBuffer` into shared memory (`W:Source/WebCore/platform/SharedBuffer.cpp:149`; only a segment of `FileSystem::MappedFileData` goes by a virtual-memory share, `:145-146,597-600`, and the app's `NSData` is not one, `W:Source/WebCore/platform/cocoa/SharedBufferCocoa.mm:94-99`), then the `ArrayBuffer`: no fewer copies than the scheme's and the same main thread (theory, from those lines) |
| **WebAssembly memory handed in** | **no gain** | a `WebAssembly.Memory` makes its own buffer; none wraps a buffer the app made (theory, from the constructor's shape; not re-read): the decoder's input copy, D, stays, as with §2.1's shared memory |
| **a GPU surface** (`AHardwareBuffer`, `IOSurface`) read exactly by the page | **not found** on either phone | no web API of either web view imports one (not found); on computers only Electron's `sharedTexture` does, in colour formats only (*CD* answer 4) |
| **the page's own WebTransport** | **no link of ours** | §1, the control; *RL*'s routes with no link |
| **a proxy the app names for the web view** | **no link of ours** | `ProxyController.setProxyOverride`, `proxyConfigurations` (*WA* a29): PAGE-THROUGH-OUR-PROXY tries it |
| **a packet tunnel** (`NEPacketTunnelProvider`, *WA* a34) | **no link of ours** | the page's own packets: §1's copies plus the tunnel's (theory) |

## 4. Computers, from *CD*

| shell | the frame into the page's script, copies past our core | the page's main thread in the path | needs |
| --- | --- | --- | --- |
| Electron | 0 with the renderer unsandboxed and context isolation off; 1 by `contextBridge`; ≥ 2 by a port to our worker | 0-copy forms: the context the addon runs in; the port: no (theory) | an N-API addon per system |
| WebView2 | 0–1 by `PostSharedBufferToScript`, main frame only | yes (no worker, not found) | a C ABI or COM host |
| WKWebView on macOS | iOS's §2.2: named buffers from macOS 27, the scheme otherwise | yes, as iOS | Swift host |
| CEF | 0 by `CefV8BackingStore` written by our code in the renderer, else 1 | a worker's context not read | a C++ host; our network in a sandboxed renderer (theory) |
| Tauri | ≥ 2 everywhere | its channels, as *CD* | Rust only |
| Qt Quick, Compose for desktop | no web view: 0 by a native texture or our own window | — | C++/QML; the JVM |

## Fixtures and limits

Source read at one tag of each engine and one version of each crate, named above; which phone's WebView or iOS runs
those tags is not found. Nothing here is timed: a copy's cost, a thread's wait and a page's script pass are theory, and
*LL* §6 is the only phone timing of these links (one S23, WebView 159), *PW* the only behaviour (one emulator, WebView 133;
simulators 18.6 and 26.2). Not read: Network.framework, CFNetwork and `NSURLSession` (closed), so iOS's page-side counts
are floors; Chromium's TLS for the WebSocket; how an inline mojo message (64 KiB or less) crosses to the renderer (ipcz), so the port's 4 + D there is a floor; Android's JNI copy into a `byte[]` (taken as 1). The worker's thread for
Chromium's WebTransport pipe is theory. Counts are per frame and per chunk alike: a frame split into chunks pays each
count per chunk, as both sides do.

## Owed, and to whom

* Android: Rust writing straight into the mapping, the ring taken by our worker, one copy: **LINK-RING-LEAN**, queued.
* iOS: a path to our worker without the page's main thread, the scheme's app-side hop left out, and the live-share check
  above: **LINK-IPHONE-LEAN**, queued. Its bar is now known to include the web process's main thread (§1.2).
* The totals over a series and a session (copies × chunks, memory held, the processor): **LINK-TOTAL-COST**, queued.
* WebKit's own unnecessary copy in WebTransport (§1.2) is upstream's to remove: nothing for us to do but count it.

## Sources (fetched 2026-12-25 UTC)

* **P1** androidx `webkit` releases, <https://developer.android.com/jetpack/androidx/releases/webkit>: "Latest Update …
  December 16, 2026 1.18.0 - - 1.19.0-alpha04"; under "Version 1.19.0-alpha03 December 02, 2026": "Adds
  SharedArrayBuffer which supplies a ByteBuffer for the shared memory, this can be used in WebMessageCompat for
  WebViewCompat#postWebMessage and JavaScriptReplyProxy#postMessage . ( I54a6c , b/552897761 )"; among the important
  changes of 1.18.0: "Introduces new profile-level APIs ( Profile#setCrossOriginIsolatedAllowlist and
  getCrossOriginIsolatedAllowlist ) to allow the use of SharedArrayBuffer and other APIs that require cross-origin
  isolation . Web pages must also opt in by setting the Document-Isolation-Policy header as appropriate. When this
  feature is used, origins on the allowlist will be permitted to use these APIs despite not being fully cross-origin
  isolated."
* **P2** `androidx.webkit.SharedArrayBuffer`, <https://developer.android.com/reference/androidx/webkit/SharedArrayBuffer>:
  "Added in 1.19.0-alpha04"; "A SharedArrayBuffer is a region of memory that is shared between the application and the
  web content running in WebView, which means that writes performed on one side are visible on the other side without
  copying the data or posting another message."; "Web content that is not cross-origin isolated cannot use a
  SharedArrayBuffer ; see setCrossOriginIsolatedAllowlist ."; the two sentences quoted in §2.1.1; `allocate` is
  `@AnyThread @RequiresFeature (name = WebViewFeature.WEB_MESSAGE_SHARED_ARRAY_BUFFER …)`.
* **P3** `androidx.webkit.Profile`, <https://developer.android.com/reference/androidx/webkit/Profile>:
  `setCrossOriginIsolatedAllowlist`: "Set the list of origin patterns where Cross Origin Isolated APIs should be
  accessible.", `@RequiresFeature (name = WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST …) @UiThread`.
* Engine and crate source at the tags in the header, at the lines cited.

## For the owner, in plain words

The question was whether an app that keeps our web page whole and only does the networking itself can hand each
picture to the page as cheaply as the page's own browser connection does. Reading the browsers' own code says yes on
Android and nearly on the iPhone. On Android the browser's connection already lives in the app's process and passes
each picture to the page through shared memory, copying it three times on the way; the app's message channel copies it
the same three times for a piece over 64 KiB but at least four times for a smaller one, and the new shared-memory
buffer copies it once, so the app can be cheaper than the browser, by shared memory. On
the iPhone, the browser's own connection copies each picture four times and stops on the page's main thread even when
our background worker is the reader; the app's own address copies it three to five times and stops on the same thread,
plus a stop on the app's own main thread, which is the one real extra. The iPhone's newer named buffers copy less but
arrive as text the page must convert on its main thread, so they are not clearly better. If our client reads the browser's connection
into a buffer of its own (its `readMin` setting), the iPhone's own connection costs one copy more. Nothing here was
timed: these are counts read from source. *Corrected 2026-12-25 after review:* the channel's count for small pieces,
the iPhone's buffered read, WebView's network placement now read at a line, and the iPhone's file route (§3). **Owner's decision:** none new; the two follow-up rows already queued (the lean ring on
Android, the lean path on the iPhone) carry it forward.
