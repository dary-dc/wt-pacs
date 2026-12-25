# LINK-SHARE-OR-PASS-REVIEW: findings

Reviewed 2026-12-25, blind (this session wrote none of it): `docs/app/evidence/link-share-or-pass.md` on
`claude/link-share-or-pass` `db6d70d5b`, draft PR 899 into `claude/app-docs-gather`. Read only, as the page is. Source
at the page's own tags: Chromium `162.0.8239.0` (GitHub mirror), quiche `625458a8` (from the tag's `DEPS`
`quiche_revision`), WebKit `WebKit-7626.1.17.10.8`, quinn-proto 0.11.19 and quinn 0.11.11 (crates.io).

## The blind count against the page's

Counted first and pushed before the page was read (`count.md`, ledger `0de6a1b25`). It agrees with the page:
Android's WebTransport **3 + D** (reassembly `quic_stream_sequencer_buffer.cc:242`; into the pipe `:279` through
`web_transport.cc:383-403`; `DOMUint8Array::Create`, `incoming_stream.cc:293`); WKWebView's **3 + D** from the
document and **4 + D** from a worker, the web process's main thread in the path either way. Two differences, m1 and m2.

Quotes spot-checked at their lines, all as the page gives them: `content_features.cc:722-725`,
`network_service_util_internal.cc:55-64`, WebView's README `:13-17`, `web_transport.cc:1443`, `big_buffer.h:63-66,85`,
`big_buffer.cc:53-63`, `string_message_codec.cc:220-221,230-238`, `message_payload.cc:56-59`,
`blink_transferable_message_mojom_traits.cc:183`, `NetworkTransportStreamCocoa.mm:261-275`,
`NetworkTransportSession.cpp:79`, `ConnectionCocoa.mm:59,336,371`, `NetworkProcessConnection.cpp:132-135`,
`WorkerWebTransportSession.cpp:118-119`, `WebTransportReceiveStreamByteSource.cpp:140-142`, `WKURLSchemeTask.mm:127,130`,
`SharedBuffer.cpp:53,139-150,86-89`, `WKUserContentController.mm:237`, quinn `rustls.rs:630`, `assembler.rs:208-215`,
`recv_stream.rs:149,172`.

## B1: the port's count is 3 + D only above 64 KiB (blocker)

The page: "The app's port carrying a `byte[]` makes **3 + D** too: a tie" (§The answer 1, §2.1, §5, the owner's
paragraph), and of `BigBuffer`: "only the message's size limit goes". At or below `kMaxInlineBytes = 64 * 1024` the
`BigBuffer` is inline (`big_buffer.cc:87-92`, `bytes_ = base::HeapArray<uint8_t>::Uninit(size)`), and mojo serialises its
bytes into the message (`big_buffer_mojom_traits.cc:56-59` returns `buffer.byte_span()`;
`mojo/public/cpp/bindings/lib/array_serialization.h:144`, `memcpy(data, input->storage(), input->size() *
sizeof(DataElement))`). The renderer reads a `BigBufferView` over the message and copies once out
(`blink_transferable_message_mojom_traits.cc:172-183`). So **4 + D at or below 64 KiB** (derived), 3 + D above; how the
inline message itself crosses to the renderer (ipcz) is not read, so 4 is a floor. Above 64 KiB the page stands.
The tie by the port is therefore size-dependent, and the verdict "costs no more copies than the browser's own
WebTransport by the port" is wrong for frames and chunks of 64 KiB or less. The decision's outcome does not move
(shared memory, 1 + D, still beats the control), but the port is an arm of LINK-TOTAL-COST and a fallback of the
route, so the count it carries must be right. Fix: LINK-SHARE-OR-PASS-FIX.

## Minors (none blocks; the fix row takes them since it edits the page)

* **m1** WebView's network service in the app's process is labelled theory ("not read at a line"). It is derived:
  `android_webview/lib/aw_main_delegate.cc:255-257`, "Have the network service in the browser process even if we have
  separate renderer processes." then `content::ForceInProcessNetworkService();`: WebView forces it, whatever the RAM
  rule and the feature the page cites.
* **m2** iOS's BYOB read is one copy more: `ReadableByteStreamController.cpp:324`, `memcpySpan(currentView->mutableSpan()…`
  after the `ArrayBuffer`'s own; the default reader takes the buffer by `transferArrayBuffer` (`:364`), no copy. The
  client has a BYOB mode (`readMin`, `client/transport/ts/frame-session.ts:19-21,202-208`): under it the control is
  4 + D from the document, 5 + D from a worker. Android's BYOB is no extra (the page has it).
* **m3** One way not named here: **a file the app writes, read by a page under `loadFileURL:allowingReadAccessToURL:`**
  (iOS), *WA* a15. §3's file row reads only the origin private file system. Theory: the page's origin becomes `file:`
  (WebTransport, storage and our server's origin rules change), the read goes through the network process's closed
  loader, then `SharedBuffer`'s copy into shared memory (`SharedBuffer.cpp:149`; only `FileSystem::MappedFileData`
  segments go by VM share, `:145-146,597-600`, and the app's `NSData` is not one, `SharedBufferCocoa.mm:94-99`), then
  the `ArrayBuffer`: no fewer than the scheme's copies and the same main thread. Out for the origin; one row in §3.

## Against the brief and the plan

All five parts answered; labels kept; sources dated; fixtures and limits named; the owner's paragraph present.
Nothing outside the brief changed (the diff: the page, `docs/app/README.md` one line, `docs/lines/app.md`).
The gate's prerequisites failed in the author's container and CI did not run: the page says so.

Not merged, as the row says.
