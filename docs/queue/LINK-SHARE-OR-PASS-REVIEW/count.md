# The page's own WebTransport, socket to `ArrayBuffer`: the reviewer's count, blind

Written 2026-12-25 before reading `docs/app/evidence/link-share-or-pass.md`. Read from source only (derived, nothing
run). Copies counted past decryption; the kernel's copy into the socket buffer is common to every way and not counted.
D is the decoder's own copies, the same in every way.

## Android WebView, Chromium 162.0.8239.0 (quiche 625458a8, from `DEPS` `quiche_revision`)

The network service runs in the app's own process: `android_webview/lib/aw_main_delegate.cc`, "Have the network
service in the browser process even if we have separate renderer processes." then `content::ForceInProcessNetworkService();`.

| # | copy | where |
|---|---|---|
| 1 | stream frame into the stream's reassembly buffer | quiche `quic/core/quic_stream_sequencer_buffer.cc:242` `memcpy(dest, source, bytes_to_copy);` |
| 2 | reassembly buffer into the Mojo data pipe (shared memory, app process to renderer process) | `services/network/web_transport.cc:383-403`, `writable_->BeginWriteData(...)` then `incoming_->Read(absl::MakeSpan(chars))`, reaching `Readv` (`quic_stream_sequencer_buffer.cc:279` `memcpy`) |
| 3 | data pipe into a new `Uint8Array` (or a BYOB view) | `third_party/blink/renderer/modules/webtransport/incoming_stream.cc:293` `auto* buffer = DOMUint8Array::Create(source);` (BYOB: `:288` `view.copy_prefix_from(...)`) |

**3 + D.** One process hop (app process's network thread to the renderer, by shared memory, no copy for the hop
itself). The thread that reads the stream (a worker's, if the page reads it there) is the only renderer thread in
the path: the page's main thread is not, from a worker.

## WKWebView, WebKit-7626.1.17.10.8

QUIC is in Network.framework, closed: its copies are not read, so this count is a floor.

| # | copy | where |
|---|---|---|
| 0 | Network.framework's own (decrypt, reassembly) | closed, not counted |
| 1 | `dispatch_data_t` into a `Vector` | `NetworkProcess/webtransport/cocoa/NetworkTransportStreamCocoa.mm:261-267`, "FIXME: Not only is this an unnecessary string copy" … `request.append(buffer);` |
| 2 | `Vector` into the IPC encoder's buffer; above `inlineMessageMaxSize = 4096` it travels out of line as `MACH_MSG_VIRTUAL_COPY` (pages remapped, not copied) | message `StreamReceiveBytes(..., std::span<const uint8_t> bytes, ...)` (`WebProcess/Network/WebTransportSession.messages.in`); `Platform/IPC/cocoa/ConnectionCocoa.mm:59,336,371` |
| 3 | received span into a new `ArrayBuffer`, then handed to the reader by transfer, not copied | `Modules/webtransport/WebTransportReceiveStreamByteSource.cpp:140-143` `ArrayBuffer::tryCreateUninitialized` + `memcpySpan`; `Modules/streams/ReadableByteStreamController.cpp:364` `transferArrayBuffer` (BYOB: `:324` `memcpySpan`, one more) |
| +1 | in a worker only: the span copied into a `Vector` for the worker's task, on the main thread | `Modules/webtransport/WorkerWebTransportSession.cpp:118-119` `ASSERT(RunLoop::isMain());` … `data = Vector<uint8_t> { data }` |

**3 + D from the document, 4 + D from a worker; a BYOB reader adds one.** Hops: network process to web process; in
a worker, then the web process's main thread to the worker's. Every byte passes the web process's main thread
(`ASSERT(RunLoop::isMain())`), worker or not.
