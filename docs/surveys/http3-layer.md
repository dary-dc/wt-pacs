# HTTP/3 as a layer: what each way of using it gives a phone that changes networks

*A first-round survey, model-led, written 2026-12-15 from sources and this repository's documents; nothing was built
or run for it. A second round with the owner corrects and verifies it. Every claim is labelled:*

* ***source*** *— quoted verbatim, with its URL (specifications and vendors' own code and docs first);*
* ***source (repo, measured)*** *— a number this repository already measured, with the file that holds it;*
* ***derived*** *— a step from sources, shown;*
* ***unverified*** *— from memory, a third party, or not read.*

**Pins.** Chromium `main` at `fe46d4dcd3ab619b1b6a63ab540186a698267374` (2026-12-15), read at
`https://chromium.googlesource.com/chromium/src/+/fe46d4dcd3ab619b1b6a63ab540186a698267374/<path>`; Firefox `main` at
`021c73e978c5625016009da3207b27551749d4ac` (2026-12-15), read at
`https://github.com/mozilla-firefox/firefox/blob/021c73e978c5625016009da3207b27551749d4ac/<path>`; quinn-proto 0.11.19,
quinn 0.11.12 and quiche 0.30.1 from docs.rs; nginx's documentation as served 2026-12-15; WebTransport over HTTP/3
draft -17 and over HTTP/2 draft -16 (both last updated 2026-11-02 on the IETF datatracker); the W3C WebTransport
Editor's Draft of 4 December 2026; the Fetch Living Standard of 8 December 2026. Safari's networking is not open
source, so every Safari line rests on Apple's and WebKit's own words.

**What this adds to what the repo already holds.** [`../transport/delivery-prior-art.md`](../transport/delivery-prior-art.md)
§8 reasoned HTTP/3 `fetch()` against WebTransport from Chromium 141; [`../transport/evidence/stacks.md`](../transport/evidence/stacks.md)
§6 measured four stacks in one container; [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Session survival and §Resumption
and 0-RTT read Chromium's WebTransport client. This survey re-reads those claims at today's sources, extends them to
Firefox, Safari and the server stacks, and adds what none of them covered (§9).

## 1 · The layer, in one picture

```
one QUIC connection (UDP), ALPN h3
 └ HTTP/3
    ├ request streams ........... fetch(), <video src>, <img>: one request and response a stream
    ├ extended CONNECT → WebTransport session (our wire today: one control bidi, one shared media uni)
    └ extended CONNECT → WebSocket (RFC 9220)

the same requests over TCP + TLS, when UDP does not get through
 └ HTTP/2 ── request streams (fetch); extended CONNECT → WebSocket (RFC 8441); → WebTransport (draft)
```

The protocol lets all of these share one connection. **What decides what a page gets is which part of the browser owns
the connection**, and in Chromium that differs between a `fetch()` and a `new WebTransport()` (§2). *derived*

## 2 · The owner's belief: "browsers give WebTransport no connection migration"

### 2.1 Two different things are called migration

* **Active migration**: the client moves itself, sending from a new address (Wi-Fi to cellular). "The use of a
  connection ID allows connections to survive changes to endpoint addresses (IP address and port), such as those
  caused by an endpoint migrating to a new network." "An endpoint MUST NOT initiate connection migration before the
  handshake is confirmed" (RFC 9000 §9, <https://www.rfc-editor.org/rfc/rfc9000.txt>). *source*
* **NAT rebinding**: the client does nothing; a middlebox changes the address the server sees. "Not all changes of
  peer address are intentional, or active, migrations. The peer could experience NAT rebinding: a change of address
  due to a middlebox, usually a NAT, allocating a new outgoing port or even a new outgoing IP address for a flow. An
  endpoint MUST perform path validation (Section 8.2) if it detects any change to a peer's address, unless it has
  previously validated that address." (RFC 9000 §9, same URL). *source*

So **NAT rebinding is the server's to survive, whatever the browser does**; active migration needs the browser's
client to act. *derived*

### 2.2 Chromium (desktop and Android): the belief holds for active migration

* **WebTransport has one client, dedicated, HTTP/3 only.** `net/quic/web_transport_client.cc`: for an `https` URL it
  returns `std::make_unique<DedicatedWebTransportHttp3Client>(...)`; there is no other branch but failures. *source*
* **That client observes no network change.** `net/quic/dedicated_web_transport_http3_client.cc` contains no
  `NetworkChange`, `OnNetwork…` or `Migrat…` symbol (searched at the pin); it creates its socket once in `DoConnect()`:
  `socket_ = context_->GetNetworkSessionContext()->client_socket_factory->CreateDatagramClientSocket(DatagramSocket::DEFAULT_BIND, target_network_, ...)`.
  *source (absence of a code path, not a device result)* — this re-confirms
  [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §What this means for the stack choice at today's `main`.
* **No resumption either.** Its crypto config is built with `/* session_cache */ nullptr` (same file). *source* This
  is the code behind the repo's 216 dials that never offered a PSK (*source (repo, measured)*, Chromium 141,
  [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Resumption and 0-RTT).
* **No pooling with the page's HTTP/3.** The W3C API defines `allowPooling` ("Let newConnection be "no" if options's
  allowPooling is true; otherwise "yes-and-dedicated"", W3C WebTransport ED 4 Dec 2026,
  <https://w3c.github.io/webtransport/>); Chromium's `web_transport_options.idl` at the pin has no `allowPooling`
  member. *source (absence)*. The same constructor refuses pooling with `serverCertificateHashes` (a
  `NotSupportedError`, same spec, read through a summarizer, *unverified wording*).
* **What a WebTransport session may still survive: NAT rebinding**, on a server that permits it (§3). The repo
  measured it: one quinn endpoint survived 16 of 16 port-only rebinds at 40 ms (*source (repo, measured)*,
  [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §What this means for the stack choice; "not modelled: a new IP address").
* **Open: does a Wi-Fi → cellular switch look like a rebind to a dedicated client?** If the operating system keeps the
  old socket usable and sends its packets out the new interface with a new source address, the server sees a rebind
  and the session could survive with no client support. If the old socket is bound to the old network (Android's
  `target_network_` above, or a connected UDP socket whose source address disappears), its sends fail and the session
  dies. Which happens on Android and on iOS is **unverified**; it is the cheapest thing a device can tell (§8, M1).

**Ordinary HTTP/3 requests in Chromium** go through `QuicSessionPool` and `QuicChromiumClientSession`, which hold all
the migration code. Their defaults (`net/quic/quic_context.h`, `net/base/features.cc` at the pin), *source*:

| parameter | default | what it means (*derived* from the comment beside it) |
| --- | --- | --- |
| `migrate_sessions_on_network_change_v2` | `kMigrateSessionsOnNetworkChangeV2`: `FEATURE_ENABLED_BY_DEFAULT` under `BUILDFLAG(IS_ANDROID)`, `FEATURE_DISABLED_BY_DEFAULT` otherwise; "Network-change migration requires NetworkHandle support, which are currently only supported on Android" | **Android migrates a pooled connection when the platform changes the default network; desktop does not** |
| `migrate_sessions_early_v2` | `false` | no early move to cellular while Wi-Fi is merely poor |
| `migrate_idle_sessions` | `false` | an idle connection is closed, not moved: "If idle sessions won't be migrated, close the connection." (`quic_chromium_client_session.cc`) |
| `allow_port_migration` | `true` | "sessions with open streams will attempt to migrate to a different port when the current path is poor": a client-side rebind, every platform |
| `close_sessions_on_ip_change`, `goaway_sessions_on_ip_change` | `false`, `false` | on desktop an IP change neither closes nor drains the pooled connections; they live or die by their socket |
| `allow_server_migration` | `true` in `QuicParams`; the field-trial reader `AllowServerMigration` defaults its parameter to `"false"` (`components/network_session_configurator/browser/network_session_configurator.cc`) | the server's preferred address; which value a shipped Chrome runs was not settled |

Every one of these is a field-trial parameter (`network_session_configurator.cc` reads each from
`quic_trial_params`), so **what a given Chrome actually runs is the code default unless a server-side experiment
changes it, which is not public**. *unverified* for any shipped build.

**Verdict for Chromium.** The belief holds: a WebTransport session never migrates actively, on desktop or Android, and
never resumes. A `fetch()` (or a `<video>` element's own request) on Android migrates when the default network
changes, **if it has a request in flight** and the server allows it; on desktop it does not migrate on a network change
at all, by default. Both survive NAT rebinding where the server permits it. *derived from the sources above; no device
run*

### 2.3 Firefox: neither path migrates actively

* `netwerk/protocol/http/Http3Session.cpp` and `netwerk/socket/neqo_glue/src/lib.rs` at the pin call no migration
  API; the only `Migration` symbol in the glue is an error mapping (`TransportError::InvalidMigration`). *source
  (absence)*
* On a network change Firefox's HTTP handler prunes dead connections, verifies traffic, and: "We exclude HTTP/3 for an
  origin when any error occurs during connection establishment. A common error is caused by UDP being blocked by the
  network. When the network changes, it's likely that UDP is no longer blocked, so we should reset the exclusion list
  to give HTTP/3 another chance." (`netwerk/protocol/http/nsHttpHandler.cpp`, `NS_NETWORK_LINK_TOPIC`). *source*
* Firefox's WebTransport sessions live inside the same `Http3Session` class as its HTTP/3 requests (173 mentions in
  that file); whether a WebTransport session shares the page's HTTP/3 connection was not traced. *unverified*

### 2.4 Safari and iOS: migration exists in Apple's stack, and an app must opt in

* "When a device moves from Wi-Fi to cellular, it takes time to reestablish new connections and that can make your
  application stall. Using connection migration eliminates those stalls. To opt in, set the multipathServiceType
  property to .handover on your URLSession configuration, or on your NWParameters." (Apple, WWDC22 *Reduce networking
  delays for a more responsive app*, <https://developer.apple.com/videos/play/wwdc2022/10078/>). *source*
* Whether Safari's (WebKit's) own page loads set `.handover` is not published. *unverified* — a device decides.
* "Safari 26.4 adds support for WebTransport" and "When the underlying network environment doesn't support QUIC,
  WebTransport can run over HTTP/2 and TCP as a fallback with the same API." (WebKit, *WebKit Features for Safari
  26.4*, 24 March 2026, <https://webkit.org/blog/17862/webkit-features-for-safari-26-4/>). *source*; whether the
  sentence describes Safari's implementation or the protocol's design is not clear from the post. *unverified*
* WebKit bug 319818 (a session stalls after 16 MB) is the repo's reading, not reproduced
  ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Recycling before the stall); whether 26.4 fixed it was not checked.
  *unverified*

### 2.5 The table

| | HTTP/3 `fetch` / `<video>` | WebTransport |
| --- | --- | --- |
| **Chrome Android** | active migration on a default-network change, requests in flight only; port migration on a poor path | none; no resumption; HTTP/3 only |
| **Chrome desktop** | no migration on a network change; port migration on a poor path | none; no resumption; HTTP/3 only |
| **Firefox** | none found | none found; HTTP/2 implemented, off (`network.webtransport.http2.enabled: false`, `modules/libpref/init/StaticPrefList.yaml`) |
| **Safari iOS / macOS** | Apple's stack has it, opt-in for apps; Safari's own setting unknown | shipped in 26.4; HTTP/2 fallback claimed; migration unknown |
| **every browser** | NAT rebinding survived if the server permits | the same |

*source* rows Chrome and Firefox (code at the pins), *source* and *unverified* row Safari, *derived* last row.

## 3 · The server stacks

| stack | migration and rebinding | 0-RTT | priorities (RFC 9218) | notes |
| --- | --- | --- | --- | --- |
| **quinn** (under `wtransport`, today's server) | `ServerConfig::migration`: "Whether to allow clients to migrate to new addresses Improves behavior for clients that move between different internet connections or suffer NAT rebinding. Enabled by default." (<https://docs.rs/quinn-proto/0.11.19/quinn_proto/struct.ServerConfig.html>) *source* | the repo's server resumes and refuses early data (*source (repo)*, [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Resumption and 0-RTT) | per-stream send order only: `set_priority`: "Locally buffered data from streams with higher priority will be transmitted before data from streams with lower priority." (<https://docs.rs/quinn/0.11.12/quinn/struct.SendStream.html>) *source*; parsing an HTTP `priority` header is the HTTP layer's | per-core endpoints drop rebinds, `(W−1)/W` of them (*source (repo, measured)*); today's HTTP/3 surface answers no plain request |
| **h3 over h3-quinn** | quinn's | quinn's | not read *unverified* | the repo's lab clients build it |
| **quiche** | `set_disable_active_migration`: "The default value is false."; `probe_path`: "Requests the stack to perform path validation of the proposed 4-tuple." (<https://docs.rs/quiche/0.30.1/quiche/>) *source* | `enable_early_data` *source* | `quiche::h3` exports `Priority` ("Extensible Priorities parameters.") and a `PriorityUpdate` event *source* | Cloudflare's stack |
| **quic-go** (Caddy) | "quic-go handles this automatically, so no action is needed from the application" (NAT rebinding); Preferred Address listed as future work (<https://quic-go.net/docs/quic/connection-migration/>) *source* | not read | not read | |
| **nginx** | `quic_bpf` (default `off`): "Enables routing of QUIC packets using eBPF. When enabled, this allows supporting QUIC connection migration." (<https://nginx.org/en/docs/http/ngx_http_v3_module.html>) *source* | "To enable 0-RTT: ssl_early_data on" (<https://nginx.org/en/docs/quic.html>); "Before version 1.29.1, 0-RTT support could not be enabled with OpenSSL regardless of the ssl_early_data directive value." *source* | no directive in the module's documentation *source (absence)*; whether it honours the header *unverified* | "The module is experimental, caveat emptor applies."; `http3_stream_buffer_size` default 64k *source* |
| **a CDN** | no vendor's official statement found; an Apple forums user reported Cloudflare "completely ignores connection migrations" (<https://developer.apple.com/forums/thread/771945>, read through a search summary) | — | — | *unverified* |

* **nginx without `quic_bpf` and with several workers**: a rebound or migrated client's packets reach whichever
  worker the kernel's `SO_REUSEPORT` hash picks for the new 4-tuple, the same mechanism that made the repo's per-core
  endpoints drop `(W−1)/W` of rebinds. So nginx's default should drop most migrations past one worker. *derived from
  the repo's measurement and the directive's text; not measured on nginx.*
* **The admission bound is keyed on the client's address** (one of WIRE.md's rules, [`../glossary.md`](../glossary.md)
  *admission bound*). RFC 9114 §10.10: "Since a QUIC client's address might change during a connection …, such
  implementations will need to either actively retrieve the client's current address or addresses when they are
  relevant or explicitly accept that the original address might change." *source*. A migrated session keeps counting
  against the address it was admitted from. *derived*; whether that matters is the owner's.

## 4 · After a network change: resumption and 0-RTT

* **WebTransport cannot be opened in 0-RTT**: "Clients cannot initiate WebTransport sessions in 0-RTT packets, as the
  CONNECT method is not considered safe (see Section 10.9 of [HTTP3])." (draft-ietf-webtrans-http3-17 §3.2,
  <https://www.ietf.org/archive/id/draft-ietf-webtrans-http3-17.txt>). *source*. So even a browser that resumed would
  save the certificate's bytes and not a round trip before the CONNECT; the repo measured that on its native client
  (resumed 85.2 against 85.0 ms to ready at 40 ms, *source (repo, measured)*,
  [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Resumption and 0-RTT). *derived*
* **A pooled `fetch()` can be resumed and sent in 0-RTT.** Chromium's pool builds its crypto config with a
  `QuicTrackingSessionCache` (`quic_session_pool.cc`) and has a `disable_tls_zero_rtt` switch; Firefox ships
  `network.http.http3.enable_0rtt: true`. *source*. Which request methods Chromium lets into 0-RTT was not read;
  a GET is safe in HTTP's sense. *unverified*
* **Replay**: "The use of 0-RTT with HTTP/3 creates an exposure to replay attack." (RFC 9114 §10.9). *source*. Every
  ask is a read, so a replayed GET costs bytes, not state, until a URL carries a credential. *derived*
* **What it buys, in round trips to the first byte of a re-asked frame after the old path dies**: a resumed `fetch`
  in 0-RTT, 1; a resumed `fetch` without 0-RTT, 2; today's WebTransport re-dial, about 3 to a ready session plus the
  ask (the repo's 3.03 round trips to a ready session in the dev dial, *source (repo, measured)*,
  [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §What production adds) — and a migrated `fetch` 0, if it migrated in time.
  *derived; detection time comes first in every case and is the same deadline problem today's client has.*

## 5 · Where UDP does not get through, and how a browser picks HTTP/3

* **WebTransport today has no TCP path in Chromium** (§2.2), and a swallowed dial costs 4 004 ms before anything else
  can start (*source (repo, measured)*, [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback). WebTransport
  over HTTP/2 is a draft ("This protocol enables the use of WebTransport when a UDP-based protocol is not available.",
  draft-ietf-webtrans-http2-16, <https://www.ietf.org/archive/id/draft-ietf-webtrans-http2-16.txt>) *source*;
  implemented and off in Firefox, absent in Chromium, claimed by Safari (§2.5).
* **`fetch()` falls back by itself, and fast.** Chromium races a TCP "main job" against the QUIC "alternative job";
  the main job waits `1.5 × smoothed RTT` (300 ms when unknown) **only when QUIC has worked on this network before**,
  else not at all (`QuicSessionPool::GetTimeDelayForWaitingJob`); a failed alternative is marked broken for
  `kDefaultBrokenAlternativeProtocolDelay = base::Seconds(300)`, doubling up to `base::Days(2)`
  (`net/http/broken_alternative_services.cc`). *source*. So a blocked network costs a `fetch` at most about 1.5 RTT
  once, against WebTransport's 4 s. *derived*
* **Discovery.** "An HTTP origin can advertise the availability of an equivalent HTTP/3 endpoint via the Alt-Svc HTTP
  response header field or the HTTP/2 ALTSVC frame" (RFC 9114 §3.1.1) *source*: the first response comes over TCP,
  unless an HTTPS DNS record with `alpn` carrying `h3` announces it first (RFC 9460). Chromium:
  `BASE_FEATURE(kUseDnsHttpsSvcb, base::FEATURE_ENABLED_BY_DEFAULT)`; Firefox: `network.dns.use_https_rr_as_altsvc:
  true`, `network.dns.native_https_query: true` (except Windows 10). *source*. The repo measured an HTTPS record taking
  one round trip off every milestone of a cold open (*source (repo, measured)*,
  [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The static plane). Whether Chrome on Android asks for HTTPS records when
  it uses the system resolver was not read. *unverified*
* **A certificate from a private authority turns HTTP/3 off in Chromium.** `ProofVerifierChromium` returns
  `ERR_QUIC_CERT_ROOT_NOT_KNOWN` when `!is_issued_by_known_root && !ShouldAllowUnknownRootForHost(hostname_)`
  (`net/quic/crypto/proof_verifier_chromium.cc`); the exceptions are `origins_to_force_quic_on`,
  `force_quic_everywhere` and a debug switch (`quic_session_pool.cc`). *source*. A WebTransport dial with no
  certificate hashes goes through the same check, with `webtransport_developer_mode` as one more exception
  (`dedicated_web_transport_http3_client.cc`). *source*. Consequence: **a hospital that issues its own certificates
  gets `fetch()` over HTTP/2 on TCP in Chromium without an error**, and WebTransport only by pinning a hash, whose
  certificate may live at most `kCustomCertificateMaxValidityDays = 14` days. *derived*. This is why the element path's
  check needed `--origin-to-force-quic-on` ([`../design/us-element-play.md`](../design/us-element-play.md) §8 at
  `ee46397bf`, its *Checked* paragraph).

## 6 · Fill shapes, priorities, cancelling, caching

### 6.1 The fill as requests

Three shapes, each against today's shared stream (*derived*): **a GET a frame**, many in flight; **one GET with a byte
range** over a file whose frames sit in order (the series bundle has a frame table, so the range for frames *k…N* is
known); **one GET a fill** whose body is the envelopes in order. What the repo already measured
(*source (repo, measured)*, [`../transport/evidence/stacks.md`](../transport/evidence/stacks.md) §6.1, §6.5; one
container, headless Chromium 157, a relay ≤ 90 Mbit/s, one series `dbts_b1`, no radio):

* fills tie with WebTransport on clean links (CLEAN, PUB: 0.999–1.003);
* a GET a frame is ×0.630 on the long-RTT cell (the 6 MiB stream credit binds a single stream, not 15 MiB across
  many), ×1.598 on the loss cell's frame inter-arrival p99, ×1.67–1.80 on an ask during a fill;
* the browser spent ×1.6 the CPU on both HTTP/3 fetch shapes;
* the fill-shape ask during a fill is **not decided** (a build defect voided it).

Why a GET a frame can be slower under loss although it isolates losses (*derived*, a reading to test): with many
responses in flight the server's scheduler decides who goes first; if it shares the link among them (RFC 9218's
`incremental`, or round-robin), every frame finishes later than if they went one after another, which the shared
stream does by construction.

### 6.2 Priorities

* "They are only a suggestion and do not guarantee any particular processing or transmission order for one response
  relative to any other response." (RFC 9218 §1, <https://www.rfc-editor.org/rfc/rfc9218.txt>). *source*
* Fetch: "A request has an associated priority, which is "high", "low", or "auto"." and the user agent may map it to
  "priorities used in Extensible Prioritization Scheme for HTTP for transports where it applies (including HTTP/3)"
  (<https://fetch.spec.whatwg.org/>). *source*
* Chromium: `static_cast<spdy::SpdyPriority>(HIGHEST - priority)` (`net/quic/quic_http_utils.cc`), with
  `RequestPriority` from `THROTTLED = 0` to `HIGHEST = 5`. *source*. So six urgencies of RFC 9218's eight are
  reachable, 0 to 5. *derived*. Which `RequestPriority` a worker's `fetch(…, {priority})` gets, and whether a changed
  priority is sent as `PRIORITY_UPDATE`, were not read. *unverified*
* Today the ask overtakes the fill because the server orders one stream and an ask ends the fill
  ([`../transport/design.md`](../transport/design.md) §Rules). With requests, it overtakes only if the server honours
  urgency (quiche exposes it; nginx documents nothing; quinn offers a send order the HTTP layer must set) or the client
  cancels. *derived*

### 6.3 Cancelling, and the 5.9 MB

* "Clients cancel requests if the response is no longer of interest … Implementations SHOULD cancel requests by
  abruptly terminating any directions of a stream that are still open." (RFC 9114 §4.1.1) *source*. "An endpoint that
  receives a STOP_SENDING frame MUST send a RESET_STREAM frame if the stream is in the "Ready" or "Send" state. … If
  any outstanding data is declared lost, the endpoint SHOULD send a RESET_STREAM frame instead of retransmitting the
  data." (RFC 9000 §3.5) *source*
* So what a cancelled response wastes is the bytes in flight plus what the server had queued past its QUIC stack, and
  at most the stream credit the client had granted. *derived*
* The repo's observation: nginx logged 5.9 MB sent past the page's read on an aborted range, with
  `http3_stream_buffer_size 4m` ([`../design/us-element-play.md`](../design/us-element-play.md) §8 at `ee46397bf`).
  Two readings, not separated: (a) the buffer plus what was in flight, which that section adopts; (b) Chromium's
  per-stream receive credit, `kQuicStreamMaxRecvWindowSize = 6 * 1024 * 1024` (`net/quic/quic_context.cc`) *source*:
  5.9 MB is 0.94 of 6 291 456 B *derived*, which is what a server may send to a reader that **stopped reading without
  cancelling**. Whether the video element cancels a range or only stops reading it was not read. *unverified*. The
  link the observation was made on is not in this repository.
* Against the constraint that each frame is sent once: bytes sent and then discarded are sent again when the frame is
  wanted later. *derived*. Today's server bounds that through its own frame pool and the stop rule
  ([`../transport/design.md`](../transport/design.md) §Rules: "A stop on a media stream ends that stream only").

### 6.4 Caching

* Chromium's HTTP cache is keyed by "the top-level site and the current-frame site" since Chrome 86 (Chrome for
  Developers, *Gaining security and privacy by partitioning the cache*, <https://developer.chrome.com/blog/http-cache-partitioning>). *source*
* A frame fetched with a stable URL lands in the browser's disk cache beside the client cache in OPFS, two copies of
  patient data on the device unless `Cache-Control: no-store` (already raised in
  [`../transport/delivery-prior-art.md`](../transport/delivery-prior-art.md) §8). *derived*
* A shared cache in front (a CDN) may not alter a response marked `no-transform`: "The no-transform response directive
  indicates that an intermediary (regardless of whether it implements a cache) MUST NOT transform the content"
  (RFC 9111 §5.2.2.6). *source*. A CDN also terminates QUIC, so migration then depends on the CDN (§3). *derived*

## 7 · What the server would need, for any request path (capabilities, not a design)

Plain HTTP/3 requests on the same endpoint (today's surface answers none); `Range`; the same frames, bit-exact, under a
URL per series revision; `Alt-Svc` from a TCP listener and/or an HTTPS DNS record; a certificate from a public
authority for Chromium to use HTTP/3 at all; urgency honoured, or the client's cancel bounded; connection-ID routing
that survives migration (one endpoint, or eBPF in nginx); a decision on 0-RTT; HTTP/2 over TCP for the fallback; and
an access rule for patient frames that a CDN or cache would have to respect. *derived from §2–§6*

## 8 · Options, what rules each out, what decides

| option | in one line | ruled out if |
| --- | --- | --- |
| **A. WebTransport alone** (today) | migration only as NAT rebinding; cold re-dial on a handover | M1 shows handovers lose seconds that B or C do not, on the target phones |
| **A+. WebTransport, the WebSocket race on** (built, off) | adds TCP where UDP is blocked; still cold on a handover | M3's UDP-blocked rate at the target is negligible |
| **B. WebTransport for asks, HTTP/3 requests for the fill** | the fill rides a pooled, migratable, resumable connection; the ask keeps today's latency | a private CA at the deployment (fetch is then HTTP/2, §5); M1 shows Chrome Android does not carry an in-flight request across the switch; M2's cancel waste breaks "sent once" |
| **C. HTTP/3 requests only** | one connection for page, metadata and frames; TCP fallback for free | the ask during a fill stays ×1.67–1.80 after M5 (no server urgency, no cheap cancel); the ×1.6 browser CPU holds on a phone |
| **D. The video element over HTTP/3** (the view only) | already built for the AV1 view of a cine; never the exact frame | it is the view, so it cannot carry the lossless frame; it is listed for the migration question alone |
| **E. WebTransport over HTTP/2** (the browser's fallback) | the same API on TCP | Chromium ships none; Firefox's is off; only Safari claims it |

**What would decide between them** (each pre-registered, arms interleaved, the host's saturation stated):

* **M1 · A handover, on devices.** Arms: today's WebTransport (TS client), a GET a frame, a ranged GET for the fill,
  the WebSocket. Browsers: Chrome Android, Safari iOS, Firefox Android. A switch Wi-Fi → cellular and back in the
  middle of a fill. Metrics: time from the switch to the next frame's first byte, bytes sent twice, the fill completing
  by itself; a server-side record of each connection's 4-tuples and path validations, so a migration, a rebind and a
  new connection are told apart. It also answers §2.2's open question for free. *Fixtures:* a series whose fill
  outlasts the switch — `dbts_b1` (107 407 602 B) takes about 43 s at 20 Mbit/s *derived* — and a small one for the
  first frame; a handful of rounds a browser, since a radio switch cannot be scripted fast.
* **M2 · What a cancel wastes.** Arms: nginx at `http3_stream_buffer_size` 64k, 1m, 4m; today's server's stop. A range
  cancelled at a fixed byte, and a range left unread; through the relay at two RTTs. Metric: bytes sent after the
  cancel. Separates §6.3's two readings. *Fixtures:* any one series larger than 6 MiB; no device needed.
* **M3 · UDP blocked.** The relay dropping UDP; arms `fetch` (expect ≤ 1.5 RTT), WebTransport (4 s), the race.
  Metric: time to the first frame. The rate of such networks at the target is a field number no lab gives.
* **M4 · Private authority.** One check: a page served under a private CA's certificate, `fetch()` a frame, read
  `nextHopProtocol` in Chrome, Firefox and Safari. Decides whether B and C need a public certificate.
* **M5 · An ask during a request-shaped fill, with urgency.** Arms: a server that honours RFC 9218 and one that does
  not, a fetch priority `high` for the ask and `low` for the fill, against today's WebTransport. Metric: the ask's
  latency during the fill. Re-runs the cell §6.1 says is not decided. *Fixtures:* `dbts_b1` as HTJ2K, the relay's
  phone profiles.

## 9 · What nobody asked, and might matter

* **Chrome on desktop does not migrate even a `fetch`** on a network change, by default (§2.2). A laptop moving between
  networks gets the same cold reconnect as WebTransport, with resumption as the only gain. *source*
* **An idle connection is closed, not migrated** (`migrate_idle_sessions: false`). A reader who stops scrolling and
  then walks out of Wi-Fi gets a new connection either way. *source*
* **The private-authority rule** (§5) may decide B and C before any timing does. *source*, consequence *derived*
* **Three origins, three handshakes.** The view server, the exact server and the static host sit on different ports,
  so they are different origins: nothing pools across them, and a handover costs each its own reconnect. *derived*
* **Safari may already offer WebTransport over TCP**, which the repo's WebSocket was built to supply. *source*
  (vendor's post), untested.

## 10 · What this survey could not settle

* Safari's and WebKit's migration, resumption and HTTP/2 fallback behaviour; and whether 26.4 still has the 16 MB
  stall.
* Which Chrome field-trial values ship for migration, port migration, and 0-RTT.
* Whether Chrome on Android queries HTTPS records through the system resolver.
* How Blink maps a worker's `fetch()` priority, and whether a priority change is sent.
* Whether the video element cancels a range or only stops reading it; which of §6.3's readings explains the 5.9 MB.
* Whether a Wi-Fi → cellular switch looks like a NAT rebind to a dedicated WebTransport client on Android or iOS.
* What any CDN does with migration, priorities and range requests.
* Firefox: whether its WebTransport shares the page's HTTP/3 connection.

## 11 · Questions for the owner

1. Will a deployment's certificate come from a public authority, or from the hospital's own? (§5 decides whether B or
   C is HTTP/3 at all in Chromium.)
2. How often does a reader change network in the middle of a series, as far as you know? A rare handover makes
   migration a small prize next to the first frame and the ask.
3. Does "each frame is sent once" forbid bytes sent and discarded after a cancel, or only a frame resent in full?
4. Is the browser's disk cache acceptable for patient frames, or must every path send `no-store`?
5. Is a CDN in front of the frames ever in scope, given that frames are patient data?
6. Is Chrome desktop a target of the handover question, or only phones?
7. Which browsers must M1 cover first: Chrome Android alone, or Safari iOS alongside it?
