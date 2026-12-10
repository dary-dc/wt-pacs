# How other systems deliver medical images, and what they do better

*Queue row 61, TRANSFER.*

The transport was built by measurement against one baseline ([`transport-conclusions.md`](transport-conclusions.md)).
This file reads how others deliver: DICOMweb, progressive HTJ2K in an open-source web viewer and in cloud imaging
services, JPIP, plain HTTP/3, QUIC datagrams with forward error correction, and Media over QUIC. Web research only,
2026-10-07, no measurement. Each claim cites its source and the source's date; **unconfirmed** marks what rests on a
search summary or secondary text. Products, viewers and services are not named here, under a naming rule since
narrowed (the owner, 2026-10-09): only the private comparison stack the term scanner guards is never named; open-source
projects, vendors and standards are named and cited like any other source. Their documentation was read and is
described, not linked.

## 1. DICOMweb: WADO-RS

PS3.18 2026d (read 2026-10-07, <https://dicom.nema.org/medical/dicom/current/output/html/part18.html>):

* **What it sends.** A frame is a resource, `…/instances/{i}/frames/{list}`, returned as `multipart/related`, one part
  per frame with its own `Content-Location` (§8.6.1.2, §10.4.1.1). The transfer syntax is negotiated per part from
  `Accept` and its q-values; a compressed frame is never `application/octet-stream`, and HTJ2K is `image/jphc`
  (§8.7.3.3, §8.7.8). One frame, one request, over whatever HTTP the browser picks.
* **A lossy picture the server makes.** `…/rendered` and `…/thumbnail` return a server-rendered image: JPEG by
  default, `quality` 1–100, `viewport` crops and scales (§8.3.5.1, §8.7.4). A server that supports any thumbnail
  resource supports all of them (§10.4.1.1.4).
* **Part of a frame: only generic HTTP Range.** "Single part payloads may be requested with an HTTP Range request. If
  supported by the server…"; on a multipart payload the range covers the whole response, multipart markers included
  (§8.6.1.1–2, from CP-2204, 2022-10-28). Optional for the server; nothing frame- or codestream-aware.
* **Loss.** No frame-level loss handling: HTTP semantics, the transport's retransmission.

## 2. Progressive HTJ2K

**The standard's half.** Sup 235 (final text 2023-11-14, <https://www.dicomstandard.org/News-dir/ftsup/docs/sups/sup235.pdf>)
added three HTJ2K syntaxes; `.202` (RPCL, lossless) "allows for progressive display of images, as well as retrieval of
thumbnail images": RPCL order, enough decompositions that the smallest level is ≤ 64 on a side, **TLM markers
required** "to support smart streaming", 64×64 code blocks and one tile suggested (PS3.5 2026d §10.18.1, read
2026-10-07). The standard's own way to ask for a lower resolution is **JPIP** (`.204`/`.205`, `fsiz=w,h` on the
provider URL), not Range. The committee's slides (2023-11-16, informative, not peer-reviewed,
<https://www.dicomstandard.org/news-dir/progress/docs/sups/sup235-slides.pdf>): a 140 KB lossless CT frame gives 128²
from ~10 KB, 256² from ~30 KB, 512² from ~90 KB; over 4G a 128 KB Range prefix rendered first in 45 ms against 66 ms
for the whole frame.

**An open-source web viewer's image loader** (its progressive-loading docs and source, main branch, read 2026-10-07):

* **Two stages a frame.** Stage 1 asks every frame with `Range: bytes=0-<n>` and decodes at a reduced level; stage 2
  asks `Range: bytes=<held>-` and appends — no byte fetched twice. A third stage drops Range for servers without it.
  The source defaults the first chunk to 128 KiB (the docs still say 64 KB, 1/16–1/10 of the image); a frame is
  re-decoded at most every 500 ms as bytes arrive. An alternative mode decodes the growing prefix of one ordinary
  fetch, which needs only RPCL, not Range.
* **Order across a volume.** Middle, first and last frames whole; then every 4th frame from offset 3 as a prefix,
  neighbours replicated into the gaps; then offset 1; then every frame whole in the same strides; then a retry pass.
* **Loss and cancellation** are the browser's HTTP stack's.

## 3. Cloud imaging services

Read from three services' conformance statements and developer guides (2026-08-11 to 2026-10-07):

* One **transcodes lossless input to HTJ2K RPCL (`.202`) at import** by default and serves frames as stored only on
  `transfer-syntax=*` (default: uncompressed); a second transcodes to HTJ2K on retrieve; the third offers JPEG 2000,
  not HTJ2K. All three render JPEG/PNG; **none documents Range or any partial-frame retrieval** (an absence,
  **unconfirmed**). An open-source DICOMweb server plugin is reported not to support Range on bulk data
  (**unconfirmed**, search snippet only).
* What they share: the frame is an HTTP resource, so any HTTP cache or CDN in the path can hold it.

## 4. JPIP

ITU-T T.808 | ISO/IEC 15444-9 V2 (12/2022, <https://www.itu.int/rec/T-REC-T.808>; a 06/2026 edition is listed, not
read): a **stateful server keeps a model of the client's cache** and sends only what it lacks; a stateless request
carries the client's cache contents instead, so any host can answer it. The unit is the precinct data-bin, a
contiguous run in an RPCL codestream. Transports: http, https, http-tcp, http-udp. No peer-reviewed 2020+ measurement
of JPIP or JPEG 2000 streaming of medical images in a browser was found (**unconfirmed** absence).

## 5. Plain HTTP/3

* **Range** (RFC 9110 §14, 2022-06, <https://www.rfc-editor.org/rfc/rfc9110.html>): a server may ignore it or
  coalesce ranges. A 206 may be cached as an incomplete 200 and joined under one strong validator (RFC 9111 §3.3–3.4);
  whether browser caches and CDNs do is **unconfirmed**. In a browser `Range` is CORS-safelisted only as one range
  with a start, `bytes=a-` or `bytes=a-b`; a multi-range ask is preflighted, and `Content-Range` must be exposed to be
  read cross-origin (Fetch Standard, 2026-10-06, <https://fetch.spec.whatwg.org/>).
* **Priorities** (RFC 9218, 2022-06): urgency 0–7 and an incremental flag; same-urgency non-incremental responses go
  in stream order, incremental ones share; `PRIORITY_UPDATE` reorders in flight; all advisory. Fetch's
  `priority: "high" | "low" | "auto"` feeds an implementation-defined priority; what a browser sends for it is
  **unconfirmed**.
* **Head-of-line blocking matters less than expected.** Under random loss HTTP/3 was not better than HTTP/2 on Speed
  Index, and the congestion controller decided more (Yu and Benson, WWW 2021, <https://cs.brown.edu/~tab/papers/QUIC_WWW21.pdf>);
  parallel streams help as random loss rises (0–5 %), sequential wins under bursty loss, higher bandwidth or lower
  round trip (Sander et al., TMA 2022, <https://www.comsys.rwth-aachen.de/fileadmin/papers/2022/2022-sander-h3-prio-hol.pdf>);
  across 14 707 sites, under loss no general trend (Trevisan et al., MedComNet 2021, DOI 10.1109/MedComNet52149.2021.9501274).
  This agrees with the shared stream's campaigns ([`../adr/stream-shape.md`](../adr/stream-shape.md)).
* **Cancellation** (RFC 9114, RFC 9000 §3.5, 2021–2022): an abort resets both directions; bytes in flight are spent
  and still count against connection flow control. How a browser maps `AbortController` to frames is **unconfirmed**.

## 6. QUIC datagrams and forward error correction

* **Datagrams** (RFC 9221, 2022-03): never retransmitted, congestion-controlled, one per packet. WebTransport exposes
  them with `maxDatagramSize` tied to the path MTU, age limits and send groups (W3C CR snapshot, 2026-07-30,
  <https://www.w3.org/TR/webtransport/>). No primary source uses them for bulk or lossless transfer: exact delivery
  over them means the application's own retransmission or FEC.
* **FEC.** QUIC-FEC (Michel et al., IFIP Networking 2019, arXiv 1904.11326): on long transfers or low loss and delay
  "the FEC overhead negatively impacts the download completion time"; it helps small files and high loss by avoiding
  retransmission timeouts. FlEC (IEEE/ACM ToN 31(2), 2023-04, arXiv 2208.07741): repair symbols for the **last flight
  only**, retransmission for the rest; on a real satellite access link 50 kB uploads that saw a loss finished in a median
  247 ms against 272 (mean 340 against 393); repair every round trip "consumes too much bandwidth for the bulk
  use-case"; a few 40–100 kB transfers got slower; a plugin prototype halved loopback throughput. RFC 9265 (IRTF,
  2022-07): FEC must not hide congestion; it pays for tail losses and non-congestive loss. Every QUIC FEC draft has
  expired, the IRTF group has concluded, and no browser carries one (**unconfirmed** for browsers).

## 7. Media over QUIC, and a reset that keeps a prefix

* **MoQ transport** (draft-ietf-moq-transport-22, 2026-10-01): track → group → subgroup → object, **one stream per
  subgroup**, priorities by subscriber, then publisher, then group order; a delivery timeout makes the publisher reset
  a stale stream. Like the product: independent units, a priority order, cancel by reset. Unlike it: built for media
  that goes stale and may be dropped; a lossless frame cannot be. Its per-subgroup stream is the shape the product
  measured as `per-frame` and rejected for the shared stream ([`../adr/stream-shape.md`](../adr/stream-shape.md)).
  A one-stream-per-frame media draft (draft-kpugin-rush-03, 2025-04) has expired.
* **`RESET_STREAM_AT`** (draft-ietf-quic-reliable-stream-reset-11, 2026-09-06) is **approved, in the RFC Editor
  queue**; WebTransport over HTTP/3 (-16, 2026-07-06) requires it, and the W3C API's `committedOffset` maps to it.
  It is what abandoning a frame's tail after its prefix needs
  ([`../adr/resolution-fitting-for-large-frames.md`](../adr/resolution-fitting-for-large-frames.md) §6), still not
  in quinn or wtransport.

## 8. HTTP/3 `fetch()` in place of WebTransport, reasoned

*Queue row H3FETCH, 2026-10-10: mechanism, predictions and a protocol; nothing built or timed. It sharpens §Proposed
rows 1 (FETCH).* Chromium's source is read at tag `141.0.7390.37` (`net/quic/`, `net/spdy/`), the lab's browser;
Firefox's and Safari's HTTP/3 stacks were not read.

*Re-read 2026-12-10 (H3-ARMS-DESIGN) at Chromium `158.0.8127.107`, the phone's engine, against the claims below: unchanged.*
The 15 MB and 6 MB windows (`quic_context.cc`: `kQuicSessionMaxRecvWindowSize = 15 * 1024 * 1024`,
`kQuicStreamMaxRecvWindowSize = 6 * 1024 * 1024`); `InitializeQuicConfig` used by `quic_session_pool.cc` and by
`dedicated_web_transport_http3_client.cc`; the RFC 9218 `priority` header from `ConvertRequestPriorityToQuicPriority`
(`spdy_http_utils.cc`); migration only in `quic_chromium_client_session.cc` (no "migrat" in the dedicated client at either
tag); HTTPS records used by default (`features.cc`: `BASE_FEATURE(kUseDnsHttpsSvcb, base::FEATURE_ENABLED_BY_DEFAULT)`).
The lab's runners still run `141.0.7390.37` (`playwright-core` 1.56.1's `browsers.json`, the CI pin). One rule this section
missed (`http_stream_factory_job_controller.cc`, both tags): an `Alt-Svc` naming a port of 1024 or more is ignored on an
origin below 1024 ("don't allow protocol upgrades to user-controllable ports"), so a page on 443 cannot send its
`fetch()` to an HTTP/3 server on 4433 or 4434 by `Alt-Svc`. On the lab host's path the bound is not the browser's window:
about 53 Mbit/s each way at 114-197 ms RTT ([`evidence/host-ceiling.md`](evidence/host-ceiling.md)) is a product of 0.75-1.3 MB
(**derived**), under the 6 MB stream window.

**What stays the same.**

* **The QUIC stack and its receive bound.** In Chromium both paths are quiche, and both build their configuration
  with the same `InitializeQuicConfig`: a 15 MB connection and a 6 MB stream receive window
  (`quic_context.cc`, `kQuicSessionMaxRecvWindowSize`, `kQuicStreamMaxRecvWindowSize`), used by the session pool
  that carries `fetch()` (`quic_session_pool.cc`) and by `DedicatedWebTransportHttp3Client`. Whatever bounds the
  browser's receive rate today ([`transport-conclusions.md`](transport-conclusions.md)) bounds a fetch too.
* **The server's congestion control**, if the server is ours: a GET served over the same quinn endpoint sends with
  the same controller and initial window. A frame's bytes, its digest and the client's exactness check do not change.
* **Loss and head-of-line blocking.** A request is a stream of its own, the shape measured as `per-frame`; with an
  order on the server's side it was level with the shared stream ([`../adr/stream-shape.md`](../adr/stream-shape.md)),
  and the HTTP/3 studies in §5 found streams buy little under random loss.

**What changes.**

* **The connection is pooled.** `fetch()` to an origin rides the page's own HTTP/3 connection when it has one
  (`QuicSessionPool`); WebTransport opens a dedicated connection and session every time, and never resumed one in
  216 dials ([`transport-conclusions.md`](transport-conclusions.md) §9, *Closed*). A frame fetched from the page's
  origin, on a connection already up, skips the dial — the 3.03 round trips to a ready session that
  [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §What production adds counts — and a reconnect can resume TLS and send a
  GET in 0-RTT, which the WebTransport draft forbids for CONNECT. Discovery is the price: Chromium uses HTTP/3 only
  after an `Alt-Svc` from a TCP response or an HTTPS DNS record with `alpn=h3` (measured: −1.06 round trips to every
  milestone, §The static plane there), so a first visit without the record speaks HTTP/2 over TCP.
* **Connection migration.** Chromium's migration on network change lives in `QuicChromiumClientSession`, driven by
  the session pool; the dedicated WebTransport client has none ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §What this
  means for the stack choice). A pooled HTTP/3 fetch is the only way a page reaches it. Whether Chromium on Android
  migrates by default, and how often a viewer changes network mid-series, are not read or measured.
* **A request a frame, or a range of frames.** Each GET is a request stream with QPACK-coded headers (tens of
  bytes) and a response header; a fill is either one GET a frame or one GET for `[k … N]` whose body is the frames
  in order — the shared stream's shape. The server's `initial_max_streams_bidi` caps requests in flight; Chromium
  queues the rest.
* **Priorities are the browser's, advisory.** Chromium writes an RFC 9218 `priority` header on every HTTP/3 request,
  urgency = `HIGHEST − ` the request's priority, incremental from the request (`spdy_http_utils.cc`,
  `quic_http_utils.cc`); how Blink maps `fetch()`'s `priority` hint and a worker's requests onto that was not read.
  Today the ask jumps the fill because the server orders one stream; with fetch it jumps only if the server honours
  urgency or the client cancels the fill.
* **Cancellation.** `AbortController` ends the request; the bytes in flight are spent and count against connection
  flow control (§5). An ask during a one-GET fill means aborting the fill and re-asking from where it stopped — the
  downloader's re-issue today ([`../WIRE.md`](../WIRE.md) §An ask during a fill).
* **No push at session open.** The opening ask — frame 0 sent with the session — has no HTTP equivalent; a GET for
  frame 0 sent at page load, or in 0-RTT on a resumed connection, is the nearest.
* **HTTP caching and CDNs.** A frame with a stable URL is cacheable: a repeat view from the browser's cache, a CDN in
  front of the server. The cache writes every frame to the device's disk on first view, and on a shared device a
  patient's frames persist there; `Cache-Control: no-store` turns it off. Which is wanted is the owner's.
* **CORS.** Same-origin frames need nothing. Cross-origin, a GET with no custom header and at most one `Range` is a
  simple request; any other header (a session token) draws a preflight, cached for `Access-Control-Max-Age`.
* **TCP comes for free.** The same `fetch()` falls back to HTTP/2 over TCP where UDP is blocked; today that needs the
  WebSocket path behind `--websocket` ([`transport-conclusions.md`](transport-conclusions.md) §9 item 10).

**What the server would need.** Today its HTTP/3 surface ends any non-CONNECT request with no response
(`wtransport`'s behaviour, [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Other clients). A GET path means a request
handler on the same quinn endpoint (wtransport extended, or `h3` over `h3-quinn`, which the lab's other clients
already build), a TCP listener for HTTP/2 and `Alt-Svc`, responses from the same store with the frame's length and,
for a fill, the frames in order on one response; caching and CORS headers; and an HTTPS DNS record in deployment.
Structural: a second wire beside today's, not built.

**Predictions** (fetch × today's WebTransport, the same server, controller and initial window, Chromium):

| cell | predicted | why |
| --- | --- | --- |
| warm ask, every link | ×0.97–1.05 | the same round trip; a request header more |
| fill, clean links, 1× | ×0.97–1.03 | the same stack and controller; the wire is the clock |
| fill at 4× | ×1.00–1.06 | a request's per-frame work in the renderer and network service |
| fill under 1–3 % loss | ×0.95–1.05 | streams buy little under random loss (§5) |
| ask behind a running fill | ×1.0–2.0 | today the server orders one stream; fetch relies on urgency or an abort |
| first frame, cold, the page's origin already on HTTP/3 | ×0.5–0.7 | the dedicated dial skipped |
| first frame, cold, no HTTPS record | ×1.0–1.3 | HTTP/2 over TCP and TLS |
| a reconnect after a network change on a phone | far below today's | migration or 0-RTT against a cold session; not container-measurable |

**Protocol.** The server with a GET path beside WebTransport on one quinn endpoint, both arms printing their full
settings (controller and initial window, transport options, decoder path) and differing in the delivery path alone;
the lab downloader with a fetch arm in its worker (one GET a frame, and one GET a fill); headless Chromium 141 through
the relay on 5, 20, 50 Mbit, `lte-good` and `wifi-home`, 1× and 4×; `g512`, tomosynthesis 614×1359 and full-field
3328×4096; arms Williams-ordered, n ≥ 10, `VOID` handled as [`../av1/queue.md`](../av1/queue.md) §Protocol says; every frame against its digest. Measured:
the first frame cold with the origin's connection up and with none, a warm ask, an ask behind a fill, the fill, and
time to every 8th frame. Firefox as a second engine where its dial settles.

**Decision rule.** *Worth a design* (a GET path beside WebTransport, the owner's) when the warm ask and the fill are
≤ ×1.02 in ≥ 8 of 10 rounds on every link and throttle, the ask behind a fill ≤ ×1.10, and the cold first frame on
an origin already up ≤ ×0.85. *Rejected* when any fill or warm ask is over ×1.05 at 4× in ≥ 8 of 10 rounds. Between
the two, not conclusive in the container: migration and 0-RTT decide it on a phone, and the owner's criterion asks
first how often a viewer changes network mid-series (field telemetry). *Proposed, not queued.*
*Added 2026-12-10*: its relay form ran on 2026-11-18/19 as [`evidence/stacks.md`](evidence/stacks.md) (H3-frame and
H3-fill on a lab GET path of our own quinn endpoint, Chromium 157, the TUN relay at ≤ 90 Mbit/s): fills tie on clean links,
an ask during a fill is slower one GET a frame (×1.67-1.80). Its host form, against a stock server, is §8.1.

### 8.1 · Against a stock HTTP/3 server on the lab host (protocol, 2026-12-10)

*Pre-registered 2026-12-10 by the session that wrote it (H3-ARMS-DESIGN), which builds and runs none of it
(H3-HOST-BUILD, H3-HOST-RUN). The owner's question, 2026-12-10: on the lab host's real path, does HTTP/3 delivery from a
browser do as well as our WebTransport? Nothing here is measured; every prediction is **theory**.*

**Arms**, each printing its full settings into its rows before its first check:

| arm | server | client | settings printed |
| --- | --- | --- | --- |
| **W** | the product as deployed on the host (`host` mode, no `stats`, the commit HOST-TOOLS-GATHER deployed or a later release one, named), UDP 4433 | the product's transport client (`client/transport/ts`, the raw session the lab's stream-shape page drives), in the harness page below; no decode | the server's flags as `ps` shows them: controller (`cubic-restart`, the default), initial window (12 000 B), quinn's version |
| **W′** | W again | W again | — (the A/A arm) |
| **S** | **nginx 1.29**, the official `nginx:1.29-alpine` image at the digest the product's web stage is built `FROM` (`deploy/Containerfile`), so no new server software reaches the host; a host job starts it on TCP and UDP **4434** and removes it at its end | `fetch()` in the same page, and a `<video>` element where the cell says | `nginx -V` verbatim (it must list `--with-http_v3_module`, else the row stops), the config file verbatim |

**Why nginx** (sources read at `release-1.29.8`, 2026-04-07): its QUIC controller is CUBIC since 1.27.5 ("Feature: CUBIC
congestion control in QUIC connections", nginx.org `CHANGES`; `ngx_event_quic_ack.c`, `NGX_QUIC_CUBIC_BETA 7`), the
product's controller family, and its initial window is `ngx_min(10 * NGX_QUIC_MIN_INITIAL_SIZE, ngx_max(2 *
NGX_QUIC_MIN_INITIAL_SIZE, 14720))` = 12 000 B (`ngx_event_quic.c`), the product's: the two settings that moved fills here
before are equal by construction. What differs is the stack: no pacer (no "pacing" or "pacer" in `src/event/quic/`, where
quinn paces), a CUBIC that keeps its window through an idle (`ngx_quic_congestion_idle`, "RFC 9438, 5.8. Behavior for
Application-Limited Flows", where the product restarts slow start after a silence), and no RFC 9218 priorities (no
"priority" or "urgency" in `src/http/v3/` or `src/event/quic/`). Caddy (quic-go), h2o (quicly) and lsquic were not read
and not chosen: none was needed to make the two settings equal, and each would add an image to the host.

**S tuned**, each line with its reason (`deploy/` gets nothing; the job writes this file):

* `http3_stream_buffer_size 4m;` the default 65 536 caps each stream's unacknowledged bytes: `flow = qs->acked +
  qc->conf->stream_buffer_size - qs->sent;` (`ngx_event_quic_streams.c`), so one response would carry at most 64 KiB a round
  trip, 2.7-4.6 Mbit/s at 114-197 ms (**derived**), a tenth of the path. 4 MiB is three times the path's largest product,
  1.3 MB (**derived**), and under Chromium's 6 MB stream window.
* `quic_gso on;` (off by default, `ngx_conf_merge_value(conf->quic.gso_enabled, prev->quic.gso_enabled, 0)`): the product
  sends up to 24 datagrams a `sendmsg` ([`design.md`](design.md)), so S gets the same batching.
* `listen 4434 quic reuseport; listen 4434 ssl; http2 on; worker_processes auto;` the host's two CPUs, TCP 4434 only for
  the `Alt-Svc` a deployment would need.
* `add_header Alt-Svc 'h3=":4434"; ma=86400' always; add_header Cache-Control no-store always;` and
  `Access-Control-Allow-Origin *`, `Access-Control-Expose-Headers Content-Range` for the cold cell's opaque page.
* The host's certificate and key from `TLS_DIR`, read-only; `ssl_early_data off` (no cell can use 0-RTT: every context is fresh).
* `http3_max_concurrent_streams` left at 128: the most a cell opens at once is 16.

**How the browser reaches HTTP/3.** The runner's Chromium is launched with `--origin-to-force-quic-on=<name>:4434`
(`network_switch_list.h`, both tags), so S's first request is already HTTP/3: the wire alone is compared, not discovery.
Every S resource's `PerformanceResourceTiming.nextHopProtocol` is recorded, and a check with one not `h3` is void.
*Corrected 2026-12-10, on review (B2):* a check with one not `h3` passes when the set read is empty, and Resource Timing may record no media
request (C1e). So every S check names the requests it expects (C0, C1f, C1x, C2r, C2a: one each; C2f: sixteen; C1e: every
media request the element makes, at least one) and is **void unless each has a protocol reading that is `h3`**. C1e's come
from the browser's net log, not Resource Timing: Chromium is launched with `--log-net-log=<file>` ("Enables saving net
log events to a file", `network_switches.cc`) for its C1e checks, the MP4's URL carries the check's id as a query
(`?check=<id>`, which nginx ignores for a static file), and each `URL_REQUEST` to it counts as `h3` only when its stream
carries `HTTP_STREAM_REQUEST_BOUND_TO_QUIC_SESSION` ("Identifies the NetLogSource() for the QuicSession that handled the
stream") to a QUIC session for `<name>:4434`, or `HTTP_STREAM_REQUEST_PROTO` with `"proto": "h3"`
(`net/log/net_log_event_type_list.h`, both read at `141.0.7390.37`). A C1e check whose log holds no such request is void.
Discovery is not a cell: without the flag a first visit speaks HTTP/2 over TCP until an `Alt-Svc` or an HTTPS record
(above). **Ports**: S has UDP and TCP 4434 (open on
the host and at the provider, [`../design/lab-host.md`](../design/lab-host.md)); W keeps UDP 4433; UDP 443 is closed. The S
job refuses to start while 4434 is taken (the `pair` deploy's exact server, `ceiling.sh`), as `ceiling.sh` does.

**The harness page** is served by S (`https://<name>:4434/h3/`), so W's session passes the origin check as deployed
(`Origins::SameHost`, any port, `server/src/transport/origin.rs`). Each check is a fresh browser context (its own QUIC
pool and TLS cache), one cell and one arm a context. Readings on the client's clock only, as epoch ms
(`performance.timeOrigin + performance.now()`, the product's `now()`), and at the **delivery boundary**: a frame counts when
its last byte is in the page's JavaScript and its SHA-256 equals the manifest's. The manifest is made on the host by the
job from the same `.sbnd` files W serves, one hash a frame and one a file.

*Corrected 2026-12-10, on review (B1):* the page is S's, so every S check after C0 asks on a connection already up, while W's session was dialled
inside the check; at C2r that dial (3.03 round trips, 0.34-0.60 s at 114-197 ms, **derived**) is 6-10 % of the fill, over
the 2 % floor. So **every reading but C0's starts at the ask on a ready transport in both arms**: W opens its session first
and starts the clock only after `ready` resolves (the dial, `new WebTransport` → `ready`, recorded beside each check, no
verdict); S asks on the page's connection, which loaded the page over HTTP/3 (the forcing flag) and is still up (its
`nextHopProtocol` and `connectEnd` of the page recorded; a check where the GET's `connectStart` differs from its
`fetchStart`, a new connection, is void). The dial is read only in C0, where both arms are cold. What remains unequal, and
is named, not removed: S's connection has carried the page (a few tens of kB, **theory**: a few round trips of slow start
and an RTT sample), W's carried only its CONNECT.

*Corrected 2026-12-10, on review (m3):* "in hand" is stamped as the bytes arrive, not after the body ends: S's bodies are read as a stream
(`response.body.getReader()`), each frame stamped when the running byte count passes its end offset in the manifest, as W's
frames are stamped at their last byte; every SHA-256 is computed after the check's clock stops, in both arms.

**Content**, the same bytes in every arm (not a lever): the frames' coded bytes as the server stores them. S serves them as
files the job writes from the `.sbnd` with the repository's own reader: one file a frame, one file of every frame in
order (a Range picks frames from it), and for the AV1 series one fragmented MP4 holding the same frames (written by the
element path's writer, `claude/us-element-play:client/decode/fmp4.js`, whole groups in decode order); the MP4's bytes over the frames'
are counted and stated.
*Corrected 2026-12-10, on review (m1):* that writer puts `moov` first, at byte 28 after a 28-byte `ftyp`, the whole init segment before any
`moof`: 603 B of `moov` for a limited-range stream, 622 B with the full-range `colr` box (**derived** by running the writer at
`claude/us-element-play` on its two test streams, `client/contract/av1/`; the coded `usb_cine`'s own sizes printed by the
build). The element needs no read past the start to begin.
*Corrected 2026-12-10, on review (m5):* AV1 in MP4 on the runner's Chromium is assumed, not checked (**theory**: open-source Chromium carries dav1d
and MP4 for open codecs). The build first asks `HTMLMediaElement.canPlayType('video/mp4; codecs="<the coding's own codec
string>"')` on the runner (for example `av01.0.08M.08`, the string printed with the coding) and drops C1e with that answer
if it is not `probably`; C1f needs no decode and stays.

**Cells**, each prediction **theory**, written now:

| cell | series | arms | reading | predicted S ÷ W | why |
| --- | --- | --- | --- | --- | --- |
| **C0** cold first frame | `dbts_b1`, frame 0 | W, S from an `about:blank` context (no connection up) | request issued (W: `new WebTransport`) → frame 0 in hand | ×0.70-0.95 | S: one handshake then a GET; W: handshake, SETTINGS and CONNECT before the opening ask (3.03 round trips to a ready session, [`../ARCHITECTURE.md`](../ARCHITECTURE.md)); 2.1 MB at 12 000 B in both, so slow start dominates |
| **C1f** ultrasound fill | an optimal-quality AV1 coding of `usb_cine` (below) | W, W′, S-fetch (the MP4 as one GET) | first byte asked → every frame in hand | ×1.00-1.10 | equal controller and window; S's unpaced bursts meet the host's queue, which drops bursts below the cap ([`evidence/host-ceiling.md`](evidence/host-ceiling.md)) |
| **C1e** ultrasound element | the same | S-element (`<video src>`, `preload="auto"`) beside C1f's W | `src` set → the file's last byte (Resource Timing's `responseEnd` of its last request; if Chromium 141 records none for media, `buffered` covering the duration, said so). *Corrected 2026-12-10, on review (m2):* each media request's `Range` and `Content-Range` recorded from the net log; the read is given 30 s from `src` set, and a check whose element has not read the file's last byte by then is void with that reason (the loader's read-ahead is its own heuristic, **theory**). (B1): `src` is set on the page's connection, already up | ×1.00-1.30 | the element's own ranges and read-ahead; first frame presented (`requestVideoFrameCallback`) recorded, no verdict: it includes a decode W's reading does not |
| **C1x** exact frame | `usb_cine` (lossless HTJ2K), frame 37, on a warm connection 1 s idle. *Corrected 2026-12-10, on review (m4):* warmed by C1f: 1 s after C1f's fill ends, in the same W and S-fetch checks (W on the same session, S on the same connection) | W ask, S one GET | ask → its last byte | ×0.90-1.05 | one round trip each; W restarts slow start after the silence, nginx keeps its window: S no slower |
| **C2r** DBT fill, one range | `dbts_b1` HTJ2K, frames 0-15 (the view's memory window, 16 of 50; about 34 MB, **derived** from its 107 MB pack over 50 frames, read exactly by the build) | W, W′, S-range (one GET, `Range` over frames 0-15 of the whole file) | first byte asked → frame 15 in hand; frame 0 in hand | fill ×1.00-1.10, frame 0 ×0.85-1.00. *Corrected 2026-12-10, on review (B1):* frame 0 ×0.90-1.05 | as C1f; frame 0 sooner by the dial S's page connection already paid (the page's origin up). *Corrected 2026-12-10, on review (B1), written before any row:* both clocks start at the ask on a ready transport, so the dial no longer counts; frame 0 is about 2.1 MB in slow start from 12 000 B in both arms, and S's connection has carried the page (a few round trips' growth and an RTT sample) while W's has carried only its CONNECT, so S at most slightly sooner; nginx's unpaced bursts into the host's queue (as C1f) could cost it as much, so a tie is as likely (**theory**) |
| **C2f** DBT fill, a GET a frame | the same | S-frames (16 GETs issued together) | as C2r | fill ×0.97-1.10, frame 0 ×1.5-8 | one controller; nginx serves the 16 streams without priorities, so frame 0 shares the path with 15 others (**theory**: round-robin) |
| **C2a** warm ask | `dbts_b1` frame 40, 1 s after C2r's fill ends, in the same W and S-range checks | W ask, S one GET | ask → its last byte | ×0.85-1.00 | 2.1 MB after a silence: W restarts from 12 000 B, S keeps its CUBIC window |

*Measured 2026-12-10, H3-HOST-RUN* ([`evidence/h3-fetch.md`](evidence/h3-fetch.md); two runs from Azure eastus3 and
eastus2, 16 rounds each, none void), S ÷ W beside the prediction above, with the rule's verdict:

| cell | predicted | measured, run 1 / run 2 | verdict |
| --- | --- | --- | --- |
| C0 | ×0.70-0.95 | ×0.83 / ×0.82 | S better |
| C1f | ×1.00-1.10 | ×0.81 / ×0.79 | S better |
| C1e | ×1.00-1.30 | ×0.81 / ×0.79 | S better |
| C1x | ×0.90-1.05 | ×0.28 / ×0.28 | S better (W on a never-used session) |
| C2r fill / frame 0 | ×1.00-1.10 / ×0.90-1.05 | ×0.97 / ×0.98; ×0.86 / ×0.87 | not held (not decided, tie) / S better |
| C2f fill / frame 0 | ×0.97-1.10 / ×1.5-8 | ×0.96 / ×0.96; ×0.88 / ×0.85 | not held (not decided, tie) / S better |
| C2a | ×0.85-1.00 | ×0.91 / ×0.97 | not decided |

The answer to the owner's question is **not decided** by the rule (C2r, C2f and C2a short of a verdict in both runs); no
cell is worse for S. Where S wins, the gap is one to three round trips on transfers under a megabyte~~, where the
transfer's starting congestion window governs (**theory**, the evidence file's §Reading)~~.
*Corrected 2026-12-10, on review (H3-HOST-RUN-REVIEW B1; H3-HOST-RUN-FIX):* not the starting window: C1f's frame 0 (16 028 B,
over the 12 000 B initial window) ties, S ÷ W − 1 +0.8 % [+0.5, +1.3] and +0.2 % [−1.8, +1.2] (**measured**,
`claude/work-ledger:docs/queue/H3-HOST-RUN-REVIEW/frame0.py`), so both arms start the transfer alike and S's lead builds
during it. Why is **untested**; the candidates are the stack differences *Why nginx* names (no pacer in nginx, where quinn
paces), ACK handling and the slow-start exit. C1x's gap is W's never-used session, by construction; C0's is W's dial, a
protocol cost, not a setting.

The AV1 ultrasound series does not exist on the host (its list: `dbts_b1-q8-g8`, `dbts_b1`, `usb_cine`, HOST-TOOLS-GATHER's
health job, 2026-12-09). H3-HOST-BUILD codes `usb_cine` with the repository's AV1 path at the demo's optimal-quality setting,
printed, and places it beside the others; if it cannot, C1f and C1e are dropped and said so, never moved to
`dbts_b1-q8-g8` (10-bit, outside the element path's 8-bit 4:2:0). `usb_cine` is lossy-sourced
([`../FIXTURES.md`](../FIXTURES.md)): its sizes say nothing of clinical ultrasound; the ratio is a transport reading on those
bytes only.

**Order and n.** On the runner, `lab/order.mjs`'s Williams order over each cell's arms, rotated a round; every cell in
every round; both servers up for the whole run, one check at a time. **16 rounds a run, two runs** on two runners (two
regions as GitHub places them), one warm-up round each discarded. A round is about 50 s (**derived**: C2's four fills of
34 MB at about 47 Mbit/s, 23 s; twelve fresh contexts at about 1 s each), so a run is about 14 min and the host is held about
40 min with set-up (HOST-LOCK, the run row's).
*Corrected 2026-12-10, on review (n1):* the host's egress, beside its minutes: about 17 rounds (one warm-up) × C2's four fills × 34 MB ≈ 2.3 GB a
run, 4.6 GB for the two (**derived**; C0, C1, C1x and C2a add a few per cent).
*Corrected 2026-12-10, on review (n2):* S's buffer memory: at `http3_stream_buffer_size 4m`, C2f's 16 streams may hold up to 64 MiB unacknowledged in
nginx (**derived** from the flow line above; `max_frames` scales with it, `ngx_event_quic.c`: `(max_concurrent_streams_uni +
max_concurrent_streams_bidi) * conf->stream_buffer_size / 2000`); it fits the host's about 1 GB beside the product's server.

**Rule**, fixed now. Per cell, arm X and round r: R = X_r ÷ W_r, and the A/A R′ = W′_r ÷ W_r where the cell has W′.
Statistic: the median of R − 1 over the run's rounds and its 95 % bootstrap interval (10 000 resamples of rounds, seed 1).
The noise floor m is 2 %, or the A/A interval's larger end in absolute value where larger (C0, C1x and C2a use C2r's).
**S better** when the interval's upper end is below −m; **worse** when its lower end is above +m; **a tie** when the
interval lies within ±m; else **not decided**. Each run is read alone, and a verdict holds only if both runs give it.
**Void**: a check with a frame off its hash, an S resource not on `h3`, or a W session refused (*Corrected 2026-12-10, on review (B1, B2, m2):* also an S request expected with no protocol reading, an S GET on a new connection after C0, a C1e element short of the last byte at 30 s); an arm with more than 2 of 16
rounds void has no verdict. A round whose `RcvbufErrors` rose is kept and counted; an arm with more such rounds than W's is
called client-bound.

**The answer to the owner's question**: HTTP/3 delivery from a browser **does as well** on this path when S ties or wins
C1f, C2r (or C2f) and C1x and C2a in both runs; **does worse** when any of them is worse; otherwise not decided. C0, C1e and
frame 0 are reported with their verdicts and inform the dial and the element, not the delivery.

**What it decides.** Nothing is adopted: a GET path is a second wire, structural and the owner's (§8). As well or better:
§8's *worth a design* gains its first real path, and the next question is the one the host has not asked, an ask during a
fill. Worse: the product's delivery beats a stock stack at equal controller and window on this path, and the losing cell
names how (pacing, the idle restart, the stream credit).

**G** (a GET path on our own endpoint) **is not an arm here.** S alone cannot tell nginx's stack from the delivery's shape;
the relay already did, with the controller and window held equal on our quinn endpoint ([`evidence/stacks.md`](evidence/stacks.md)
§6: fills tie on clean links), and putting that lab server on the host is an image build this round's time does not hold.
Named for later, needed only if S wins a fill cell.

**Never claimed**: a phone, a radio or any loss but the path's own; migration and 0-RTT; Firefox or Safari; anything past
about 53 Mbit/s or outside the runners' regions; an ask during a running fill; several viewers; a CDN or a cache; the element
on a phone (its decode is the runner's software one). The runner is a GitHub-hosted `ubuntu-24.04` (4 vCPU, `rmem_max`
1 MiB, software decode), Chromium `141.0.7390.37`; the host two vCPUs and about 1 GB, both servers on it at once.

### 8.2 · Every way a page can receive a series and an exact frame (survey, 2026-12-10)

*Survey by TRANSFER-OPTIONS, 2026-12-10, for the owner's ask that day: understand every way the browser can receive our data
before building on one. Nothing built or timed. Sources were read on 2026-12-10 and are quoted in the list below the table.
Each claim is labelled **source** (quoted), **theory** (reasoned from the sources or the mechanism), **measured** (with a link)
or **unconfirmed**.* Two columns name an arm: **S** is a stock HTTP/3 server (nginx, §8.1) serving files, and **G** is a GET
path on our own QUIC endpoint (§8). A dash means that way needs neither.

| way | who orders the bytes | how an ask jumps a running fill | dial, reconnect | migration | TCP fallback | caching | server | ships (BCD) | arm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **WebTransport** (today) | the server, one shared stream | the server puts the ask first | a dedicated connection every time, 3.03 round trips, never resumed | none in Chromium's client | ours, the WebSocket | ours (OPFS, `cache.js`) | ours | Chrome 97, Firefox 114, Safari 26.4 | — (W) |
| **`fetch()`, one GET a frame** | the client, by when it asks; the server only through RFC 9218 urgency, which is advisory | a new GET shares the path with the GETs in flight, or the fill's GETs are aborted | the page's pooled connection; 0-RTT for a GET on a resumed one | Chromium's pooled session | automatic, HTTP/2 | the HTTP cache, a URL a frame | S (a file a frame) or G | `fetch` everywhere | S (C2f) |
| **`fetch()`, one GET whose body streams a fill** | the server's response: the file's order from S, any order from G | abort and re-ask from where the fill stopped, or a second GET beside it | as above | as above | as above | one URL for the whole fill | S (one file) or G | `Response.body`: Chrome 43, Firefox 65, Safari 10.1 | S (C1f, C2r) |
| **`Range` requests** | the client picks each byte span; each span arrives in file order | a new ranged GET, as one GET a frame | as above | as above | as above | 206 cannot enter the Cache API | S | everywhere | S (C2r) |
| **The media element's own loading** (`src` set to a URL) | the browser: which ranges, when, and when it stops | the page has no say; a seek makes the browser pick a range | as above | as above | as above | the browser's media cache | S | everywhere; the codec decides | S (C1e) |
| **Media Source Extensions fed by `fetch()`** | the client, which appends what it fetched | as one GET a frame | as above | as above | as above | as above | S or G | iPhone only through `ManagedMediaSource` (iOS 17.1) | none: the same wire as `fetch()` |
| **A service worker with the Cache API**, over any `fetch()` way | the way it wraps | the way it wraps | the way it wraps | the way it wraps | the way it wraps | a disk copy the page controls; no 206 | the way it wraps | Chrome 40, Firefox 44, Safari 11.1 | none: a layer, not a wire |
| **WebSocket** | the server, one ordered TCP byte stream | the server puts the ask first, behind what TCP already holds | a TCP and TLS dial | none | it is TCP | ours | ours (`--websocket`, built, off) | everywhere | none here; its own row |
| **WebRTC data channel** | the server, per SCTP stream, ordered or not | another SCTP stream; large messages hold the association without interleaving | ICE, DTLS and SCTP set-up, with signalling | none (an ICE restart re-dials) | none (a TURN relay over TCP is the nearest) | none | a WebRTC stack on the server | Chrome 24, Firefox 22, Safari 11 | none |
| **Media over QUIC** | the publisher and subscriber priorities | a higher-priority subscription | WebTransport's dial, in a browser | WebTransport's | none | relays | an MOQT server or relay | none: a protocol carried over WebTransport | none |

**Left out**, each with its reason: server-sent events (`EventSource`) carry text only ("Streams must be decoded using the UTF-8
decode algorithm", **source** [T7]), so a coded frame would grow by an encoding such as base64 (a third more, **theory**). WebRTC
media tracks are lossy by design (**theory**), and the final image is exact. `WebSocketStream` is the WebSocket row with read
backpressure. It is in Chrome 124 only (**source** [T3]).

**WebTransport, today's way.** The page opens a dedicated session, and the server writes a series down one shared stream in an
order it chooses. An ask from the page jumps the fill because the server writes the ask first ([`../WIRE.md`](../WIRE.md)).
The dial takes 3.03 round trips to a ready session ([`../ARCHITECTURE.md`](../ARCHITECTURE.md)). Chromium never resumed one in
216 dials (**measured**, [`transport-conclusions.md`](transport-conclusions.md)), and its dedicated client has no migration (§8,
**source** read at both Chromium tags). Where UDP is blocked, our WebSocket takes over. The coded-frame cache is our own
(`client/transport/cache.js`, OPFS). The three engines ship it: Chrome 97, Firefox 114, Safari 26.4 (**source** [T1]). On iOS a
session stalls after 16 MB (WebKit bug 319818, [`../CLIENTS.md`](../CLIENTS.md)). Our client keeps everything it has; this is
the baseline W.

**`fetch()`, one GET a frame.** Each frame is a URL, and each GET is its own HTTP/3 request stream on the page's pooled
connection. The client orders the series by when it asks. The server can reorder only by RFC 9218 urgency, which is advisory,
and nginx has none (§8.1). To jump a fill, the page either sends the ask beside the GETs in flight, so the ask shares the path
with them, or aborts them. An abort does not recover the bytes already in flight (§5). On the relay with our own endpoint, an
ask during a fill was ×1.67-1.80 slower this way (**measured**, [`evidence/stacks.md`](evidence/stacks.md)). What it gains is
everything the pooled connection gives (§8): no dial on an origin that is already up, TLS resumption with 0-RTT for a GET,
Chromium's migration, HTTP/2 when UDP fails, and the HTTP cache. The server needs no code: S serves one file a frame. Our
client would delete its wire (`session.ts`, `wire.ts`) and the server's ordering of asks, and keep the downloader's plan,
which would then issue GETs. The cache, the exactness check and the view stay. This is C2f in §8.1.

**One GET whose body streams a fill.** One request; the response body is read as a stream (`response.body.getReader()`) and
cut into frames by their offsets. Every engine ships this (**source** [T2]). From S the order is the file's. From G our server
could write the shared stream's order, so the fill has the same shape as today's with an HTTP request in front of it. To jump
it, an ask is a second GET on the same connection. With S that second GET shares the path with the running body (**theory**:
no priorities in nginx). With G the server could put the ask ahead of the fill. That needs a token on both requests to tie
them together, which is design work (**theory**). Otherwise the page aborts the fill and re-asks from where it stopped, which
is today's re-issue ([`../WIRE.md`](../WIRE.md) §An ask during a fill). The connection properties are those of the row above.
This is C1f (the MP4 as one GET) and C2r (as one range) in §8.1.

**`Range` requests.** A GET with one `bytes=a-b` range is CORS-safelisted (§5). The client picks the span, and the bytes in
the span come in file order. It is the one-GET-a-frame row with frames chosen by offset into one file. A 206 response cannot
enter the Cache API: "If innerResponse's status is 206, return a promise rejected with a TypeError" (**source** [T4]). Whether
the browser's HTTP cache joins ranges is **unconfirmed** (§5). It needs only S. This is C2r.

**The media element's own loading.** The page sets `src` and the browser does the rest. Which bytes it fetches is the
browser's choice: "Let byteRange … be the byte range required to satisfy missing data in media data. This value is
implementation-defined and may rely on codec, network conditions or other heuristics" (**source** [T5]). Preloading is only a
hint: "The attribute may be ignored altogether, for example based on explicit user preferences or based on the available
connectivity" (**source** [T5]). And "User agents may decide to not download more content at any time" (**source** [T5]). Nothing on the page
orders the bytes, jumps a fill or checks a frame, and the element exposes no coded frame for an exactness check (**theory**).
So it can only carry ultrasound playback (the element path, AV1 in MP4), never the exact frame. It needs S. It is C1e, where
the owner asked for it (12-10); its reading is the file's last byte, not a frame.

**Media Source Extensions fed by `fetch()`.** The page fetches the bytes and appends them to a `SourceBuffer`. On the wire it is
one of the `fetch()` rows above. The difference is where the bytes go: to the element's decoder instead of our own. On iPhone
it exists only as `ManagedMediaSource`, from iOS 17.1 (**source**, [`../decode/browser.md`](../decode/browser.md) F127, F128).
The `MediaSource` entry reads "Exposed in Mobile Safari on iPad but not on iPhone." (**source** [T6]). There, "the user agent
can evict content … from its" buffers (**source**, F126). It changes nothing that a transport reading can see (**theory**), so
it is not an arm. It belongs to the element-playback question, the view decision of goal 3.

**A service worker with the Cache API.** The worker sits between the page and any `fetch()` way, and the Cache API keeps a
copy on disk that the page controls (Chrome 40, Firefox 44, Safari 11.1, **source** [T6]). It cannot store a 206 response (the
quote above) and does not refill a cold fill (**theory**). A WebTransport session is not a `fetch()`, so the worker does not
see it (**theory**, not read in the WebTransport spec). It would take the place of `cache.js`'s OPFS files only if the frames
came by GET (**theory**). It is a layer, not a wire, so it is not an arm. A repeat view is a deployment property (§What they do
better).

**WebSocket.** One ordered byte stream over TCP and TLS, which our server already speaks behind `--websocket` (built and off;
on TCP 443 behind nginx through PR 510, under review). The server orders it as today, so an ask jumps the fill. Any bytes TCP
already holds, retransmissions included, still come first (**theory**: one byte stream). The page's `WebSocket` hands over
each message as it arrives, with no read backpressure. `WebSocketStream` adds backpressure in Chrome 124 only (**source** [T3]).
RFC 8441 runs one "over a single stream of an HTTP/2 connection" and RFC 9220 does the same for HTTP/3 (**source** [T8]).
Whether Chromium uses either for a new socket is **unconfirmed**: a 2018 Chromium thread says it does so only on an HTTP/2
connection that already exists. It is our fallback, and its cost on the host is a question of its own, not an HTTP/3 arm.

**WebRTC data channel.** SCTP over DTLS over UDP. RFC 8831 §5 lists "ordered and out-of-order message delivery" and "reliable
or partially reliable message transport". Its §6.6 warns: "sending a large user message can monopolize the SCTP association
… As long as message interleaving is not supported, the sender SHOULD limit the maximum message size to 16 KB" (**source**
[T9]). The server would need ICE, DTLS and an SCTP stack, a signalling exchange before the first byte, and a congestion
controller other than QUIC's. A data channel has no HTTP fallback, no cache and no migration (**theory**). Every engine ships
it (Chrome 24, Firefox 22, Safari 11, **source** [T6]). It offers exact bulk delivery nothing that QUIC streams lack, so it is
not an arm.

**Media over QUIC.** "A publish/subscribe protocol that runs over QUIC and WebTransport" (draft-ietf-moq-transport-23,
2026-11-02, **source** [T10]). In a browser it is WebTransport carrying another application protocol. The wire is today's;
what is new is relays and fan-out, and objects dropped when they go stale (§7). An exact frame cannot be dropped. No browser
ships MOQT itself; a page would bring it as a library over WebTransport (**theory**). It is not an arm.

**Worth an arm in §8.1's protocol** (**theory**). Four of these ways are already its cells. One GET a frame is C2f. One
streamed GET is C1f and C2r. `Range` is C2r. The element is C1e. Each runs against S, so §8.1 needs **no new arm**. Two of
its limits follow from this survey, and the build should keep both in its rows. First, S can send only the file's order. A
fill in an order the server chooses, and an ask that jumps one inside the server, need G, which stays named for later (§8.1).
Second, §8.1 never claims an ask during a fill, and the ways that differ most from today differ there. MSE, the service worker
and MoQ reach the wire only through `fetch()` or WebTransport, so a transport reading cannot tell them from the row they ride
on. The WebSocket's cost on the host is the product's own fallback. It wants a row of its own once PR 510 is deployed, with W
against the WebSocket on the same cells, and is named for later. The WebRTC data channel is not worth an arm: no exact-delivery
gain, and a server stack we do not have.

**Sources** (read 2026-12-10):

* [T1] MDN browser-compat-data `api/WebTransport.json` at `528db56d5`: `"chrome": {"version_added": "97"}`, `"firefox":
  {"version_added": "114"}`, `"safari": {"version_added": "26.4"}`; Android and iOS `"mirror"`.
* [T2] The same, `api/Response.json`, `body`: Chrome 43, Firefox 65, Safari 10.1.
* [T3] The same, `api/WebSocketStream.json`: `"chrome": {"version_added": "124"}`, `"firefox": {"version_added": false}`,
  `"safari": {"version_added": false}`.
* [T4] Service Workers, W3C editor's draft (<https://w3c.github.io/ServiceWorker/>), `Cache.put`: "If innerResponse's status
  is 206, return a promise rejected with a TypeError."; `addAll`: "If response's type is "error", or response's status is not
  an ok status or is 206, reject responsePromise with a TypeError."
* [T5] HTML Living Standard, media elements (<https://html.spec.whatwg.org/multipage/media.html>): the byte-range sentence quoted
  above; "The preload attribute is intended to provide a hint to the user agent about what the author thinks will lead to the
  best user experience. The attribute may be ignored altogether …"; "User agents may decide to not download more content at any time".
* [T6] MDN browser-compat-data at `528db56d5`: `api/MediaSource.json` (`safari_ios` 13, `partial_implementation`, "Exposed in Mobile Safari on
  iPad but not on iPhone."), `api/ServiceWorker.json` (40, 44, 11.1), `api/Cache.json` (40, 41, 11.1), `api/RTCDataChannel.json`
  (24, 22, 11).
* [T7] HTML Living Standard, server-sent events §9.2.6: "Streams must be decoded using the UTF-8 decode algorithm."
* [T8] RFC 8441 (2018-09), abstract: "a mechanism for running the WebSocket Protocol (RFC 6455) over a single stream of an
  HTTP/2 connection"; RFC 9220 (2022-06), abstract: "equally applicable to HTTP/3". For Chromium's use of RFC 8441, the 2018
  blink-dev intent to ship is a secondary source and **unconfirmed**.
* [T9] RFC 8831 (2021-01) §5 and §6.6, quoted above.
* [T10] draft-ietf-moq-transport-23 (2026-11-02, datatracker), abstract, quoted above.

**Built 2026-12-10** (H3-HOST-BUILD, `claude/h3-host-build`; nothing timed on the host). Where the build had to choose, and
the fix review's three minors:

* **S's binary** is nginx 1.29.8 from `wt-pacs-web`, built `FROM` the digest above and adding no module
  (`deploy/Containerfile`), not a fresh pull of `nginx:1.29-alpine`: the registry refused the digest from the build's session
  (HTTP 429), and the web image is already on the host. `nginx -V` lists `--with-http_v3_module` (measured, the image of
  `71a3c6d7e`). `Timing-Allow-Origin *` is added beside the CORS headers: C0's S request is cross-origin, and Resource Timing
  zeroes a cross-origin request's connection times without it (**theory**, Resource Timing's timing allow check).
* **C0**: both arms run from a page Playwright serves itself at `https://<name>:4433/h3-cold/`, in a fresh context, so no
  connection to either server is up; an `about:blank` page has an opaque origin, which the product's origin check refuses
  (`server/src/transport/origin.rs`). W opens as the product does, frame 0 carried by the session URL.
* **C1x on W** asks on a second session, to `usb_cine`, dialled and ready before C1f's ask: a session serves one series
  ([`../WIRE.md`](../WIRE.md) §Naming the series), so one session cannot hold both. That session carried no byte before its
  ask, where S's connection carried the MP4: named, not removed.
* **The AV1 series** is `usb_cine` at Q 8 G 8 coded as 4:2:0 by `claude/us-element-play` `0110af423`'s ingest (the element
  path's form; `claude/release-v0`'s ingest codes 4:0:0, which the element path refuses), its MP4 by that commit's `fmp4.js`:
  64 frames, 466 786 B; the MP4 472 941 B, 7 563 B over the frames, `moov` at byte 28, codec string
  `av01.0.01M.08.0.110.01.01.01.1` (measured). Both live on `claude/h3-host-data` (never merged), whose `h3.sh place` puts
  the series in `STUDIES`; `usb_cine` is lossy-sourced ([`../FIXTURES.md`](../FIXTURES.md)).
* **m-a**: a reused connection is `connectEnd` = `connectStart`. **m-b**: only `HTTP_STREAM_REQUEST_BOUND_TO_QUIC_SESSION` to
  a QUIC session for `<name>:4434` counts as `h3`. **m-c**: each C1e media request's QUIC session must be the page's; a C1e
  check whose net log cannot be read, or holds no media request, is void (so a browser that writes no log voids every C1e).
* **C1e's last byte** is the latest body read of a request that reaches the file's end (a 206 ending at its size − 1, or a
  whole 200), from the net log. `loadeddata` is recorded beside `requestVideoFrameCallback`, which never fired on the
  headless page locally (measured, Chromium 158); neither has a verdict.
* **In hand**: W's frame when the session has parsed its last byte (`FrameResult.timing.lastChunkMs`), S's when the
  stream's running byte count passes its end; every hash after the clock, in both arms.
* **Checked on loopback only** (2026-12-10; Chromium 158.0.8127.88; this tree's `series-server`; S's content and config in
  the web image's nginx; a self-signed certificate passed by its SPKI; `--disable-features=LocalNetworkAccessChecks`, since
  Chromium blocks a loopback target from the routed page): 3 rounds, 30 checks, none void, every frame on its hash, every S
  request on `h3`, the C1e range one `bytes=0-` answered 206 whole, `h3_read.py` printing its table. A function check:
  loopback numbers are no reading. The runners' Chromium 141 was not run; its `canPlayType` answer and its net log are read
  by the run's settings line and the void rules.

How H3-HOST-RUN runs it: HOST-LOCK; W deployed in `host` mode without `stats`; once, a job `h3.sh place` at
`claude/h3-host-data`'s tip; then a job `h3.sh 1800 dbts_b1 usb_cine-q8-g8 usb_cine` at that tip and at once `ask.json`
`{"check": "h3", "rounds": 17}` on `claude/net-check` (with this build merged); twice, on two runners; `read.sh` each run into
its own file; `h3_read.py RUN1 RUN2`.

## What they do better, and the measurement that would test it

| what others do | what the product does | the measurement here |
| --- | --- | --- |
| **A frame's prefix first, the rest after**, no byte twice (the viewer's two stages over RPCL + Range; DICOM's RPCL syntax exists for it) | whole frames; the decoder can draw a prefix (L19) and the wire piece is unbuilt | the cell already fixed in [`../adr/resolution-fitting-for-large-frames.md`](../adr/resolution-fitting-for-large-frames.md) §6 (25 % prefix, 20 Mbit / 50 ms, adopt at ≥ 2× to first viewable), with the rest on the same stream |
| **Coarse-to-fine order across a series**, prefixes in strides then the whole frames | the fill is sequential; the coarse-to-fine fill (queue row O1) measured every 8th frame 5.5× sooner and the fill unchanged, not adopted ([`transport-conclusions.md`](transport-conclusions.md) §The fill's order) | that order combined with prefixes, time to a scrubbable series, on phone profiles |
| **A frame is a cacheable HTTP resource** — a CDN or the browser's cache can serve a repeat | every byte comes from the server over a session | not a lab cell; a deployment property. What a repeat view costs the server is the measurable half |
| **Survives where UDP does not**, over any HTTP | WebSocket fallback built, off ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback) | field failure rate (open item 10 there) |
| **Tail protection by FEC** (FlEC: the last flight only) | a lost tail waits for recovery; the depth-1 tail is open ([`transport-conclusions.md`](transport-conclusions.md) §9 item 7) | in the relay: a 64 KB ask at 1–3 % loss, 30–80 ms, depth 1, with the frame's last packets sent twice against once; p50 and p95, interleaved |
| **A server-rendered lossy picture** (`/rendered`, `/thumbnail`) | none; lossy previews measured as client decodes: the lossy first picture, the lossy preview plus residual, the embedded codecs and the scalable payload (queue rows 12, 17, 22, 24 in [`../av1/queue.md`](../av1/queue.md)) | already measured there; nothing new |

**Not better here.** Range on multipart frames covers the multipart markers, so a prefix needs the response's shape
held fixed; a multi-range ask is preflighted; no service documents partial retrieval; under random loss HTTP/3's
streams buy little over one ordered stream, which is what the product chose; MoQ's deadlines and datagrams do not fit
exact frames.

## Proposed rows (not queued)

1. **FETCH — the same frames over plain HTTP/3 `fetch()`.** *Mechanism, predictions and rule: §8.* One GET a frame, then the viewer's two stages (a Range
   prefix, then the rest), against the product, through the relay on the phone profiles ([`transport-conclusions.md`](transport-conclusions.md) §1 *Link profiles close to a phone*), interleaved: ask
   latency, fill, time to every 8th frame. The lab has never measured the product against the way everyone else
   delivers, and the transport's choices rest on that comparison being won.
2. **PREFIX — the §6 cell above**, prefix then rest on the shared stream, combined with the coarse-to-fine order.
3. **TAIL — a duplicated tail** in the relay, the cell in the table; a server change only if it pays at the target.
4. **One Chromium session's transport parameters** — whether it advertises `reset_stream_at` — added to the draft
   compatibility check that is already open item 1 in [`transport-conclusions.md`](transport-conclusions.md) §9.
