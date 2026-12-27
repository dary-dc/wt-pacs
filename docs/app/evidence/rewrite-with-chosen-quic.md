# A complete rewrite with a QUIC library we choose: which library each toolkit can carry

*Written 2026-12-26 by one session. **Read only: nothing was built or run for this page.** Every library was read at
its own repository, documents or package page on 2026-12-26, at the commit named in §Sources; a library's phone
support is taken from its own words or its own build and CI files, never a third party's. Labels: **source** (the
project's or platform's words, quoted, L-n and T-n below), **read** (code, header, build or CI file at the commit
named), **derived** (from those), **theory** (reasoned, not checked). Cell words: *possible* (its documents name the
platform and the toolkit documents the kind of call), *possible if* (a condition named), *no* (a sourced hard fact),
*not documented* (the library's own documents are silent on that platform).*

**Decides:** whether the complete rewrite (none of our Rust: screens, planning and session in the toolkit's language)
stands beside the rewrite over our Rust, and with which library on each phone.

**What our server accepts (read, [`../../WIRE.md`](../../WIRE.md)):** WebTransport over HTTP/3 (wtransport 0.7.2,
draft-02 settings, [`../../native/quic.md`](../../native/quic.md) §4), a WebSocket, and raw QUIC under the ALPN
`wt-pacs/1`, "Off by default, for the paused native client: `--raw-quic` turns it on" (§The raw QUIC mapping). There is
no plain HTTP/3 door. The client checks the server's certificate by its SHA-256 (`cert_sha256=` in the banner). So a
library reaches the server unchanged only through WebTransport; one that gives only QUIC reaches it through
`wt-pacs/1`, which would become a shipped path; one that gives only HTTP requests does not reach it.

## The answer

1. **The system stacks were the narrow part, not the rewrite.** With a library of our choosing every toolkit can reach
   the server, because every toolkit calls C (§2), and C libraries with documented phone builds exist: Cloudflare
   quiche (Android and iOS build sections and CI build jobs, L2), LSQUIC ("tested on" iOS ARM and Android ARM, L5),
   MsQuic ("best-effort … with no support guarantee", L1). None of those three speaks WebTransport as a client, so each
   reaches us over `wt-pacs/1` (*read*).
2. **One library documents a WebTransport client on both phones: `web-transport-ffi`** (moq-dev/web-transport, 0.4.0,
   2026-12-25): quinn under UniFFI, a Swift package for iOS 16 and a Kotlin package for Android `minSdk` 24, the
   certificate pinned by its raw SHA-256 (L9). It is the only library documented on both phones that leaves our server unchanged. 0.4.0 exposes no
   socket choice, no move and no 0-RTT, and "Each session buffers at most 10 MB of stream data you have not read. The
   limit is not configurable" (L9). Its Maven package is one day old (0.4.0 of 2026-12-25, one version) and the Swift build is a tarball (*corrected 2026-12-27*: this said two months old, against the versions in §1).
3. **Apple's Network framework stays the iPhone's zero-size choice, for raw QUIC only.** No WebTransport API is
   documented by Apple (the likely pages answer 404; Safari 26.4 "Added support for WebTransport." for the web only,
   L11). Its QUIC options carry no congestion controller and no 0-RTT; its QUIC moves by `.handover` on `NWParameters`,
   Apple's sample "Enable connection migration on NWParameters for QUIC" (WWDC22 10078, L11; untried; *corrected 2026-12-27*:
   this said no move); iOS 26 adds
   `QUIC.TLS.certificateValidator` for a custom check (L11).
4. **Android's own stacks stay out of reach of our server.** Cronet and HttpEngine are HTTP only and expose no
   WebTransport class (L4, *read* `api.txt`); HttpEngine's "0-RTT connection establishment between sessions" with its
   disk cache (`addQuicHint`, L4) is for those HTTP requests, so not for our server; Cronet "dropped its best-effort iOS implementation as of version M108"
   (L4).
5. **No toolkit but Swift and Kotlin has a binding of its own to any of these** (§2): Flutter, React Native and .NET
   reach a C library through `dart:ffi`, a C++ Turbo Module or P/Invoke, written by us; Dart packages over quinn exist
   (`webtransport`, `rk_quic`) but neither documents a run on a phone (L13); no React Native QUIC or WebTransport module
   was found (L15); System.Net.Quic documents no iOS or Android (L14).
6. **Two pairings earn a trial (§3):** Swift and Kotlin over `web-transport-ffi` (the server unchanged), and Swift on
   Network.framework beside Kotlin on Cloudflare quiche over `wt-pacs/1` (each phone's best-documented QUIC).

## 1. The libraries, each by its own documents

Releases are git tags with their dates, or package registry versions: GitHub's release pages answered 403 to this
session, so a tag is not proof a release page was published.

| library | language · licence · keeper | last three | iPhone, its words | Android, its words | API |
| --- | --- | --- | --- | --- | --- |
| MsQuic | C · MIT · Microsoft | v2.6.5 12-08, v2.6.4 11-10, v2.6.3 10-13 (and 2.5.x) | "may work on other platforms, including macOS, iOS, Android … best-effort basis with no support guarantee"; CI builds iOS (*read*) | the same; CI cross-builds Android (*read*) | C |
| Cloudflare quiche | Rust · BSD-2-Clause · Cloudflare | 0.30.2 12-18, 0.30.1 11-10, 0.30.0 09-17 | "To build quiche for iOS, you need the following:"; CI `quiche_ios` builds (*read*) | "Building quiche for Android (NDK version 19 or higher, 21 recommended)"; "Android's DNS resolver uses quiche" | Rust; "a thin C API" behind the `ffi` feature |
| Google QUICHE, alone | C++ · BSD-style · Google | no tags | not documented: "QUICHE has binaries that can run on Linux platforms." | not documented | C++ only; "platform APIs need to be implemented" |
| Cronet · HttpEngine | C++ under Java · BSD · Chromium | Maven 500.1.0 10-01, 500.0.2 08-21, 500.0.1 07-29 | **no**: "dropped its best-effort iOS implementation as of version M108" | yes: "for use on Android"; HttpEngine "Added in API level 34" | Java |
| ngtcp2 + nghttp3 | C · MIT · ngtcp2 | v1.27.0 12-20, v1.26.0 11-02, v1.25.0 07-26 | not documented (no iOS job, *read*) | not documented (a configure comment only) | C |
| LSQUIC | C · MIT · LiteSpeed | v4.13.0 12-12, v4.12.1 11-27, v4.12.0 11-22 | "tested on the following platforms: … iOS - ARM" | "… Android - ARM" | C |
| picoquic | C · MIT · Private Octopus | date tags only, several a day | not documented | not documented | C |
| quinn | Rust · MIT OR Apache-2.0 · quinn-rs | 0.11.12 09-14, 0.11.11 06-22, 0.11.9 2025-08-27 | not documented: "tested on Linux, macOS and Windows"; no iOS job | not documented in prose; CI tests on an Android emulator (*read*) | Rust; **no C API** ("potentially a C or C++ API") |
| noq (quinn fork) | Rust · MIT OR Apache-2.0 · n0-computer | 1.7.0 12-09, 1.6.0 12-02, 1.5.0 11-19 | "Broad platform support, including Linux, Windows, macOS, android, iOS and wasm" | the same; CI Android build and emulator test (*read*) | Rust; no C API |
| `web-transport-ffi` | Rust under UniFFI · MIT OR Apache-2.0 · moq-dev | 0.4.1 12-27 (not read here), 0.4.0 12-25, 0.3.0 11-23, 0.2.2 10-14 | "Requires Swift 5.9 or later and macOS 12 or iOS 16 or later" | "Android consumers need `minSdk` 24 or higher"; "The Android target is opt-in" at build | Swift, Kotlin (Python) |
| kwik (+ flupke) | Java · **LGPL** · one maintainer | 0.12.5 12-04, 0.12.4 11-30, 0.12.3 11-15 | not documented | a changelog line only ("signature algorithm on Android"); flupke: "a custom build is necessary" | Java |
| Network.framework | the OS · Apple | with the OS | `NWProtocolQUIC` from iOS 15.0; `QUIC` struct iOS 26.0 | **no** (Apple only) | Swift, C (`nw_*`) |
| swift-network-evolution | Swift · Apache-2.0 · Apple | 0.9.0 12-06, 0.8.0 11-18, 0.7.0 11-09 | "apps should use the Network.framework that comes with the operating system" | "Android API 23+"; "all types … marked as SPI and subject to change" | Swift (SPI) |
| Dart `webtransport` · `rk_quic` | Dart over Rust (wtransport · quinn) · MIT | 0.1.0 10-15 · 0.4.0 09-28, 0.3.0, 0.2.2 | not documented ("Flutter desktop / mobile") · "built and linked" | not documented · "built and packaged" | Dart |
| System.Net.Quic | C# over MsQuic · MIT · .NET | with .NET | not documented ("not part of our testing matrix") | not documented | C# |
| JavaScript | — | — | `node:quic` is "Early development", Node only; no React Native module found | the same | — |

| library | WebTransport | moving a connection | 0-RTT | controllers | TLS · how the certificate is checked |
| --- | --- | --- | --- | --- | --- |
| MsQuic | **no**: "a generic QUIC transport for any application protocol" | client sets `QUIC_PARAM_CONN_LOCAL_ADDRESS`; `QUIC_PARAM_CONN_LOCAL_INTERFACE` "The local interface index to bind to"; the library owns the sockets | `QUIC_SEND_FLAG_ALLOW_0_RTT`; none on Schannel | Cubic; BBR behind a preview flag; fixed | quictls or OpenSSL off Windows; a peer-certificate event lets the app check it (hash pin by us) |
| Cloudflare quiche | **no**: Extended CONNECT only (*read*) | sans-I/O, the app owns and binds the socket; "Connection migration can only be initiated by the client" (`migrate_source`, C `quiche_conn_migrate_source`) | `enable_early_data`, `set_session` | Reno, CUBIC (default), BBRv2; fixed | BoringSSL; "by default, no verification is performed" (`verify_peer`); a CA file; no pin API |
| Google QUICHE | **yes**, client and server: drafts 02, 07, 17; `WebTransportOnlyClient` | `MigratePath`; a migration manager fed the platform's network events by the embedder | yes, with the embedder's session cache | Cubic, Reno, BBR, BBRv2, BBRv3, Prague and more; `SendAlgorithmInterface` | BoringSSL; the embedder's `ProofVerifier` |
| Cronet · HttpEngine | **no** class in the API (*read*) | by the library: `enableDefaultNetworkMigration`; `bindToNetwork` | `enableTlsZeroRtt` | tags only (`addConnectionOption`) | the platform's TrustManager; `addPublicKeyPins` (SPKI SHA-256) |
| ngtcp2 + nghttp3 | **no**: Extended CONNECT only | sans-I/O; "Only client can initiate migration." (`ngtcp2_conn_initiate_migration`) | yes (`…_0rtt_transport_params`) | Reno, CUBIC, BBRv2; fixed | the app's TLS library, chosen from seven; ngtcp2 checks nothing itself |
| LSQUIC | **server only**, off by default, a build option | the app owns sockets; client moves only to the server's preferred address | `sess_resume` | CUBIC, BBRv1 (default), BBRv3; fixed | BoringSSL; "If the function pointer is not set, no verification is performed" (`ea_verify_cert`) |
| picoquic | **yes**, client and server, over its own HTTP/3 (h3zero); also the draft-02 setting `0x2b603742` | `picoquic_probe_new_path`; multipath | "enabled by default" | NewReno (default), CUBIC, BBR, Prague and more; **pluggable** | picotls; a root file or a callback, no system store; "fail open" without a root file |
| quinn · noq | **no** (moq-dev's `web-transport-quinn` and `-noq` add it) | `Endpoint::rebind(UdpSocket)`, every connection at once; noq adds `open_path` from a chosen local IP | `into_0rtt` | quinn Bbr, Cubic, NewReno; noq Bbr3, Cubic, NewReno | rustls; a custom `ServerCertVerifier` |
| `web-transport-ffi` 0.4.0 | **yes**, client and server | **not exposed**: one shared socket per address family | **not exposed** | Default, CUBIC, BBR | OS trust store, or "The pin is the raw SHA-256 digest" |
| kwik (+ flupke) | flupke: draft-13, "still experimental" | `migrate(Duration)`: "a new UDP port on the same interface" | yes | NewReno, fixed window | its own TLS, "not security tested"; a `X509TrustManager` |
| Network.framework | **no** API documented | none on the QUIC options; `.handover` on `NWParameters` for QUIC (WWDC22 10078, untried; *corrected 2026-12-27*: this said `multipathServiceType` not said to apply to QUIC); `betterPathUpdateHandler`: "try establishing a new connection"; `requiredInterfaceType` | `allowFastOpen` (not said to apply to QUIC) | not exposed | the OS; `sec_protocol_options_set_verify_block`, iOS 26 `certificateValidator` |
| System.Net.Quic | no | MsQuic's default, not exposed | — | not exposed | `SslClientAuthenticationOptions` |

**Size added:** documented by none (searched every README and docs folder). The one number read is Cronet's
`cronet-bundled-500.1.0.aar`, 13 956 135 bytes for all processors before shrinking (*read*, Maven's Content-Length;
not an app's size). Earlier, [`../../native/quic.md`](../../native/quic.md) §2 gave tquic ≈ 2 MB stripped.

**Against our server (derived from the two tables and §What our server accepts):**

* **Unchanged server, WebTransport:** `web-transport-ffi` 0.4.0 (quinn; web-transport-quinn's client "should work" with our
  settings, *read, not tested*, [`../../native/quic.md`](../../native/quic.md) §4); picoquic and Google QUICHE carry a
  client, neither documents a phone. flupke's draft-13 against our draft-02 server: **not known**.
* **`wt-pacs/1`:** MsQuic, quiche, ngtcp2, LSQUIC, picoquic, kwik, Network.framework, quinn and noq.
* **Neither:** Cronet and HttpEngine; System.Net.Quic on a phone (not documented).
* **Three check no certificate unless told** (quiche, LSQUIC, picoquic): the trial and any product code sets the check
  and is tested with a wrong certificate.

## 2. How each toolkit calls a library

Each from the toolkit's own documents (T-n). "Copies" counts from the library's buffer into the toolkit's language;
each library copies once more from the socket into its own stream buffer (*theory*, not read per library).

| toolkit | how the call is made | bytes and copies | the library's thread | what the build makes |
| --- | --- | --- | --- | --- |
| **Swift** (iOS) | C directly by a module map or bridging header; C++ from Swift 5.9 (T1) | 0 by `UnsafeRawBufferPointer` in the callback or `Data(bytesNoCopy:…deallocator:)`; 1 into a `Data` (*theory* from T1) | a `@convention(c)` callback "that doesn't capture any local variables"; context by `user_data`; the hop to an actor is ours (T1) | an XCFramework, device and simulator slices apart: "must remain separate" (T0) |
| **Kotlin** (Android) | JNI from the NDK; our C glue per function (T2) | 0 by `NewDirectByteBuffer` over the library's memory (kept alive by us; JNI gives no finalizer); 1 by `SetByteArrayRegion` (T2) | "Until a thread is attached, it has no JNIEnv"; attach once, cache classes in `JNI_OnLoad` (T2) | `.so` for arm64-v8a, armeabi-v7a, x86_64, 16 KB aligned for Play (T0) |
| **Kotlin Multiplatform** | iOS: cinterop from a `.def` (`staticLibraries` "Experimental"); Android: JNI as Kotlin (T3) | 0 into a pinned `ByteArray` the library fills; 1 from the library's own buffer (*theory*) | `staticCFunction` "must not capture any values", `StableRef` for context; no rule found for a foreign thread (T3) | an XCFramework from Kotlin, the C library linked in; Android as Kotlin |
| **Flutter** | `dart:ffi`; build hooks "introduced in Dart 3.10", recommended "Since Flutter 3.38" (T4) | 0 by `asTypedList(…, finalizer:)` freeing through the library; 1 into a new `Uint8List`; a platform channel copies by its codec (T4, *theory*) | `NativeCallable.listener` "can be invoked from any thread", void only, the buffer valid "until the call completes"; `isolateLocal` aborts on another thread (T4) | the hook builds per processor; names consistent across processors for Apple's frameworks (T4) |
| **React Native** | a C++ Turbo Module over JSI; New Architecture default from 0.76 (T5) | ≥ 1: no documented way to hand native memory to JS without a copy; 0.88's borrow runs JS to Java, synchronous only (T5) | `CallInvoker.invokeAsync` "will jump onto the JS thread"; the bytes must outlive the hop (T5) | the iOS and Android halves as for Swift and Kotlin |
| **.NET** (MAUI) | P/Invoke; on iOS `__Internal` for a static library, documented on an archived Xamarin page only; `NativeReference` (T6) | 0 by a `Span<byte>` over the pointer in the callback; 1 into a `byte[]` (T6, *theory*) | `UnmanagedCallersOnly`, or `MonoPInvokeCallback` on static methods registered at compile time; no JIT on iOS (T6) | `AndroidNativeLibrary` per ABI; a static `.a` on iOS |

The Apple rule for every toolkit: "iOS … support third-party frameworks but don't support third-party standalone
dynamic libraries" (T0). So each library ships to iOS as a static library or a framework inside an XCFramework.

### Library by toolkit

*Possible* needs the library's own word for the platform (§1) and a documented call (§2); a C library behind Kotlin
always needs our JNI glue, and behind Flutter, React Native and .NET our binding, so those are *possible if*.

| library | Swift (iOS) | Kotlin (Android) | KMP (both) | Flutter (both) | React Native (both) | .NET (both) |
| --- | --- | --- | --- | --- | --- | --- |
| MsQuic | possible if best-effort is accepted (L1) | possible if best-effort is accepted, and our JNI | possible if, as both | possible if, our `dart:ffi` binding | possible if, our Turbo Module | possible if, P/Invoke to MsQuic; System.Net.Quic not documented (L14) |
| Cloudflare quiche | **possible**, its C API (L2) | possible if our JNI (L2) | possible if our cinterop and JNI | possible if our `dart:ffi` binding | possible if our Turbo Module | possible if our P/Invoke |
| Google QUICHE | not documented (L3) | not documented | not documented | not documented | not documented | not documented |
| Cronet · HttpEngine | **no** (L4) | possible, its Java API, **but no door to our server** | no on iOS | Android only, `cronet_http`, HTTP only (L13) | Android only, HTTP | Android only |
| ngtcp2 | not documented (L6) | not documented | not documented | not documented | not documented | not documented |
| LSQUIC | possible, "tested on … iOS - ARM" (L5) | possible if our JNI | possible if, as both | possible if our binding | possible if our binding | possible if our P/Invoke |
| picoquic | not documented (L7) | not documented | not documented | not documented | not documented | not documented |
| quinn · noq | possible if we write the C layer (L8); quinn not documented on iOS | possible if we write the C layer and JNI | possible if, as both | possible if (`rk_quic` is one such layer, L13) | possible if | possible if |
| `web-transport-ffi` 0.4.0 | **possible**, its Swift package (L9) | **possible**, its Kotlin package (L9) | Android possible; iOS not documented (UniFFI makes no documented C header for cinterop) | possible if a platform channel to the two packages (copies) | possible if a Turbo or Expo module over the two packages | not documented |
| kwik (+ flupke) | no (Java) | not documented (L10) | Android not documented | not documented | not documented | not documented |
| Network.framework | **possible** (L11) | no | iOS possible (*theory*: cinterop to `nw_*`, not read); Android no | iOS possible if a Swift plugin | iOS possible if a Swift module | iOS not documented |

## 3. The pairings worth a trial

Each on GitHub's standard runners, an Android emulator and an iOS simulator: **behaviour only**, no time quoted as a phone's.

1. **Swift and Kotlin over `web-transport-ffi`, the server unchanged.** Decides whether a library we did not write
   opens our server's WebTransport (draft-02 settings, the certificate pinned by its hash) and carries a series exact
   on both systems, and what its fixed levers cost: one shared socket and no rebind (a move is a re-dial), no 0-RTT,
   10 MB unread per session. Refuted by a refused session or a frame not exact. If it holds, the complete rewrite needs
   no change to the server.
2. **Swift on Network.framework (iOS) beside Kotlin on Cloudflare quiche (Android), over `wt-pacs/1`.** Decides whether
   each phone's best-documented QUIC reaches the raw path with the certificate checked by its hash (Network.framework's
   verify block; quiche's check turned on and tested with a wrong certificate), and so whether `--raw-quic` would become
   a shipped path. Refuted by a refused handshake, a wrong certificate accepted, or a frame not exact. If it holds, the
   iPhone carries no QUIC of ours (*derived*: the OS's) and Android a C library with a documented Android build.

**Not earning a trial now:** Flutter, React Native and .NET each add our binding to the same libraries (§2), so they
follow pairing 1 or 2 rather than test anything new; Google QUICHE, ngtcp2 and picoquic document no phone; kwik's
LGPL and its own untested TLS; MsQuic's best-effort.

## 4. Beside the rewrite over our Rust

The rewrite over our Rust keeps one session (asks, plan, envelope, check) in Rust under every toolkit, and quinn as
its QUIC, the same as the server's; only the screens are written again. The complete rewrite with a chosen library
keeps none of our client code: the session and the plan are written again in the toolkit's language (twice for Swift
and Kotlin, once for Flutter, KMP, React Native or .NET), and only the transport is bought. What it buys is a
library its keeper maintains (quinn again under `web-transport-ffi`, or the OS's QUIC on the iPhone); what it loses is
our levers on the transport (`web-transport-ffi` 0.4.0 exposes neither a socket nor a move), and one client behaviour across
phones, browser and native, unless both phones use the same library. Neither is measured here.

## Fixtures and limits

Reading only, 2026-12-26: repositories at the commits below, Apple's documentation as JSON, Google's Maven and
Android's reference pages, pub.dev and npm. No library was built, sized or run; no phone, emulator or simulator used.
Release rows are tags or registry versions (GitHub release pages refused). No library documents its size on a phone.

## Sources

**Libraries** (each read 2026-12-26):

* L1 MsQuic at `26aef1155cc92466bd1d9e462343737dc1dcb36a`: `docs/Release.md` L34, `docs/Platforms.md`,
  `docs/FAQ.md` L11–17, `docs/Settings.md` L55, L65, L184, L201, `docs/api/QUIC_CREDENTIAL_CONFIG.md`,
  `.github/workflows/build.yml` L102, L206. https://github.com/microsoft/msquic/blob/26aef1155cc92466bd1d9e462343737dc1dcb36a/docs/Release.md
* L2 Cloudflare quiche at `39247d722b59b470723cc4dad51ed2bad9f63d46`: `README.md` L10–11, L31, L291–300, L351–352,
  L392, L425; `quiche/src/lib.rs` L787–802, L7413–7432; `quiche/include/quiche.h` L894–898;
  `.github/workflows/stable.yml` L127–131, L317–323. https://github.com/cloudflare/quiche/blob/39247d722b59b470723cc4dad51ed2bad9f63d46/README.md
* L3 Google QUICHE at `211fce416c9fd61ffe79113e79d0c835e5465409`: `README.md` L13, L35;
  `quiche/quic/core/http/quic_spdy_session.h` L138–159; `quiche/quic/tools/web_transport_only_client.h` L37–38.
  https://github.com/google/quiche/blob/211fce416c9fd61ffe79113e79d0c835e5465409/README.md
* L4 Cronet at Chromium `6814d8080cc28c15c816e2c215f9d7551e56f276`: `components/cronet/README.md`,
  `components/cronet/android/api.txt`; Google Maven `org.chromium.net` group index and `cronet-bundled-500.1.0.pom`;
  https://developer.android.com/reference/android/net/http/HttpEngine; …/HttpEngine.Builder `addQuicHint`: "Note that
  enableHttpCache ( HTTP_CACHE_DISK ) is needed to take advantage of 0-RTT connection establishment between sessions." (2026-12-27)
* L5 LSQUIC at `1eea1d9745edc9d46ce40c916b27140385af0804`: `README.md` L44, L57, L170–182; `include/lsquic.h`
  L446–450, L518–523, L1512–1523; `src/liblsquic/lsquic_hcso_writer.c` L192–198. https://github.com/litespeedtech/lsquic/blob/1eea1d9745edc9d46ce40c916b27140385af0804/README.md
* L6 ngtcp2 at `f5cfb3ca8885bb1fb89d5ade598df2c02f8e5d31`, nghttp3 at `3017646cd0023404dbdf2a2af5301d7c827c245f`:
  `README.rst` L279–285, `doc/source/programmers-guide.rst` L596–679, `lib/includes/ngtcp2/ngtcp2.h` L1756–1769, L6260;
  nghttp3 `lib/includes/nghttp3/nghttp3.h` L1865–1866. https://github.com/ngtcp2/ngtcp2/blob/f5cfb3ca8885bb1fb89d5ade598df2c02f8e5d31/README.rst
* L7 picoquic at `2c0fc2b03d9e0736d5f580c074a4fff3eebf5be8`: `README.md` L46, L63–64, L102; `doc/pico_webtransport.md`;
  `doc/zero_rtt.md` L6; `picoquic/picoquic.h` L809–819, L1186, L1900–1916; `picohttp/h3zero.h` L234–241.
  https://github.com/private-octopus/picoquic/blob/2c0fc2b03d9e0736d5f580c074a4fff3eebf5be8/README.md
* L8 quinn at `72f03d46210409be84d57368461779e8e5e80e9a` (`README.md` L22, L31; `quinn/src/endpoint.rs` L266–280;
  `.github/workflows/rust.yml` L218) and noq at `e8516f8ce597bc815a9de8d72c74328eb9130da6` (`README.md` L27–33;
  `noq/src/connection.rs` L459–481; `.github/workflows/ci.yml` L214). https://github.com/quinn-rs/quinn/blob/72f03d46210409be84d57368461779e8e5e80e9a/README.md
* L9 moq-dev/web-transport at `d0b1aadf101fa8070eb71195324377d0df687515`: `rs/web-transport-ffi/Cargo.toml`,
  `rs/web-transport-ffi/src/client.rs` L14–46, `rs/web-transport-ffi/README.md`, `kt/README.md`, `swift/README.md`,
  `.github/workflows/release-ffi.yml` L40–60; crates.io and Maven Central `dev.moq:web-transport`.
  https://github.com/moq-dev/web-transport/blob/d0b1aadf101fa8070eb71195324377d0df687515/rs/web-transport-ffi/src/client.rs
* L10 kwik at `b5109cf53e7181c590348d9655665cfed160e868` (`readme.md`, `CHANGELOG.md` L110,
  `core/src/main/java/tech/kwik/core/QuicClientConnection.java` L54–67) and flupke at
  `1c7872569ac6a9c4cc4d26c30226f4a9b21e40c1` (`readme.md`, `android/readme.md`).
* L11 Apple: https://developer.apple.com/documentation/network/nwprotocolquic and `/options`,
  `/network/quic/tls-swift.struct/certificatevalidator(_:)`, `/network/nwparameters/multipathservicetype-swift.enum/handover`, https://developer.apple.com/videos/play/wwdc2022/10078/ (code at 6:29,
  "Enable connection migration on NWParameters for QUIC": `NWParameters.quic(alpn:)`, `multipathServiceType = .handover`),
  `/network/nwconnection/betterpathupdatehandler`, `/network/nwparameters/allowfastopen`,
  `/security/sec_protocol_options_set_verify_block(_:_:_:)`, `/safari-release-notes/safari-26_4-release-notes`;
  `network/nwprotocolwebtransport` and `foundation/urlsessionwebtransporttask` answered 404.
* L12 apple/swift-network-evolution at `8fc308b3c2fcfeae1c6270677931ebc1945cbea2` (`README.md` L7, L18);
  apple/swift-nio-quic at `c84ecc772d1881bcebb4966c9f12fba1ef8e237e` ("macOS 27.0 and up or Linux").
* L13 pub.dev: https://pub.dev/packages/webtransport, https://pub.dev/packages/rk_quic,
  https://pub.dev/packages/cronet_http, https://pub.dev/packages/cupertino_http
* L14 https://learn.microsoft.com/en-us/dotnet/fundamentals/networking/quic/quic-overview
* L15 Node at `a10efa1a5ece922aa7b7601fb61c56805098adf7` `doc/api/quic.md`; npm searches "react-native webtransport",
  "react-native quic": none.

**Toolkits** (each read 2026-12-26):

* T0 https://developer.apple.com/documentation/bundleresources/placing-content-in-a-bundle,
  https://developer.apple.com/documentation/xcode/creating-a-multiplatform-binary-framework-bundle,
  https://developer.android.com/ndk/guides/abis, https://developer.android.com/guide/practices/page-sizes
* T1 https://www.swift.org/documentation/articles/wrapping-c-cpp-library-in-swift.html,
  https://www.swift.org/documentation/cxx-interop/, https://developer.apple.com/documentation/swift/using-imported-c-functions-in-swift,
  https://docs.swift.org/swift-book/documentation/the-swift-programming-language/attributes/
* T2 https://developer.android.com/training/articles/perf-jni
* T3 https://kotlinlang.org/docs/native-definition-file.html, https://kotlinlang.org/docs/native-c-interop.html
* T4 https://dart.dev/tools/hooks, https://docs.flutter.dev/platform-integration/bind-native-code,
  https://api.dart.dev/dart-ffi/NativeCallable/NativeCallable.listener.html, https://api.dart.dev/dart-ffi/Uint8Pointer/asTypedList.html
* T5 https://reactnative.dev/blog/2024/10/23/the-new-architecture-is-here, https://reactnative.dev/blog/2024/08/12/release-0.75,
  https://reactnative.dev/blog/2026/10/16/react-native-0.88
* T6 https://learn.microsoft.com/en-us/previous-versions/xamarin/ios/platform/native-interop,
  https://learn.microsoft.com/en-us/dotnet/ios/building-apps/build-items, https://learn.microsoft.com/en-us/dotnet/maui/macios/interpreter,
  https://learn.microsoft.com/en-us/dotnet/api/system.runtime.interopservices.unmanagedcallersonlyattribute

## In plain words, for the owner

Before, the "everything rewritten" option was judged with only the networking each phone ships: the iPhone's gives
raw QUIC, Android's gives web requests, neither gives WebTransport, so our server would have had to talk two ways. A
library we pick removes that limit. Every app toolkit can call a C library, and a few have documented phone builds:
Cloudflare's quiche and LiteSpeed's LSQUIC on both phones, Microsoft's MsQuic "best-effort". These speak plain QUIC,
which our server already understands under its `wt-pacs/1` switch (off today). One young library, `web-transport-ffi` (0.4.0),
gives WebTransport on both phones with ready Swift and Kotlin packages, so the server would not change at all; it is
the same quinn our server runs, but it hides the socket, so a network change means reconnecting. Nothing was built,
sized or run for this page, and no library documents its size. Two trials would settle it, on emulators and
simulators: those Swift and Kotlin packages against our unchanged server, and the iPhone's own QUIC beside quiche on
Android over `wt-pacs/1`.
