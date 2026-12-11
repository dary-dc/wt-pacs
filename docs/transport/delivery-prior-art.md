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

#### 8.1.1 · Arm H: the same nginx over HTTP/2 on TCP, under two controllers (protocol, 2026-12-10)

*Pre-registered 2026-12-10 by the session that wrote it (H2-ARM-DESIGN), which builds and runs none of it (H2-ARM-BUILD,
H2-ARM-RUN). The owner, 2026-12-10: an HTTP/2 control beside HTTP/3, which also checks the setup; every arm's controller
stated from its source; each stack run at its best as well as its default. Nothing here is measured; every prediction is
**theory**, every host estimate **derived**.* The harness page, the fresh context a check, the ready transport before every
clock but the cold cell's, the delivery boundary, the content and the void rules are §8.1's, unchanged. Arm H's client is
§8.2's H2 (TCP-WAYS-BUILD, `claude/tcp-ways`: a second Chromium with `--disable-quic`, every request's `nextHopProtocol`
`h2` or void); this protocol adds the controller it sends with, the link profiles it runs under and the readings that tell
HTTP/2 from HTTP/3.

**The arms and their controllers**, each from its source:

| arm | stack | controller, default | at its best | pacing |
| --- | --- | --- | --- | --- |
| **W** | the product, quinn-proto 0.11.19 over UDP 4433 | `cubic-restart`: quinn's Cubic that "restarts slow start after a silence instead of halving" (`server/src/transport/tuning.rs`, `restart.rs`) | `bbr`: "quinn's BBR is a port of quiche's BBRv1, not BBRv3." (`tuning.rs`), the product's own flag `--congestion bbr`, which the relay found 12-19× faster under 1-3 % loss ([`transport-conclusions.md`](transport-conclusions.md)) | quinn paces (§8.1 *Why nginx*) |
| **S** | nginx 1.29 QUIC, UDP 4434, §8.1's tuned config | CUBIC, its only one ("Feature: CUBIC congestion control in QUIC connections", §8.1); no directive chooses another | §8.1's tuned config (`http3_stream_buffer_size 4m`, `quic_gso on`); its default is **S-stock**, the same server with neither line | none (§8.1) |
| **H** | the same nginx, the same files and certificate, over its `listen 4434 ssl; http2 on;` (§8.1's config, nothing added), kernel TCP | the host's `net.ipv4.tcp_congestion_control`, read by the job (`lab/host/h3.py`'s `KERNEL_TCP`); **cubic expected** (Linux's `tcp_cubic.c`, whose HyStart is on by default: `static int hystart __read_mostly = 1;`, v6.8), not read here; nginx sets none: its `listen` takes `fastopen`, `backlog`, `rcvbuf`, `sndbuf`, `so_keepalive` and others, no controller (nginx.org `ngx_http_core_module`, read 2026-12-10) | **BBR** for the runner's address only, by a route (below) | cubic: only if the root qdisc is `fq`, which paces each flow at the rate TCP sets ("200 % of current rate" in slow start, "120 %" after, `tcp_input.c` `tcp_update_pacing_rate`, v6.8); under any profile the helper's tree is the root, so none. BBR: always, "with the fq qdisc ... otherwise TCP stack falls back to an internal pacing using one high resolution timer per TCP socket" (`tcp_bbr.c`, v6.8) |
| **H′** | H again | the block's | — | — (the A/A arm) |

*Like for like.* H's handshake is TCP and TLS 1.3, S's is QUIC's, by protocol; everything a setting can hold equal is: one
server process and config, the same bytes, the same name and certificate, the same page connection warmed the same way. What
cannot be held equal is named: H's initial window is 10 segments (`#define TCP_INIT_CWND 10`, `include/net/tcp.h`), about
14.5 kB, against S's and W's 12 000 B; H's sender is the kernel (TSO, SACK, RACK) where S's is nginx in user space with GSO.

**BBR for one route, never host-wide.** `ip route` "congctl lock NAME (Linux 3.20+ only) Sets a specific TCP congestion
control algorithm only for a given destination. ... If the modifier lock is used, then an application is not allowed to
overwrite the specified congestion control algorithm for that destination, thus it will be enforced/guaranteed to use the
proposed algorithm." (`ip-route(8)`, man7.org, read 2026-12-10). A server's accepted connection takes it from the route to
its peer: `u32 ca_key = dst_metric(dst, RTAX_CC_ALGO);` then `icsk->icsk_ca_ops = ca;`, "If no valid choice made yet,
assign current system default ca." (`tcp_ca_openreq_child`, `net/ipv4/tcp_minisocks.c`, v6.8). So the job adds
`<runner's IPv4>/32 via <the default gateway> dev <its device> congctl lock bbr` for the bbr blocks and removes it for the
cubic blocks; W and S are UDP and untouched, the coordinator's SSH and every other peer keep the host's default. The module
loads on first use only for a privileged caller (`if (!ca && capable(CAP_NET_ADMIN)) { ... request_module("tcp_%s", name);`,
`tcp_cong.c`), and a route needs `CAP_NET_ADMIN` too, so the build adds one verb to the root-owned helper of
[`../design/lab-host.md`](../design/lab-host.md) §10 (a route to one public unicast IPv4, `bbr` only, removed by the helper's
deadline as a profile is), reinstalled by the coordinator from the reviewed commit; no new grant to `labrun`. The runner's
address is the one nginx logs (`$remote_addr`) for the warm-up round; a run whose S and H requests come from more than one
address stops, said so.

**Blocks.** A controller is the host's state, so it switches on the host's clock in ABBA blocks, as HOST-ARMS switches
server arms (`lab/host/arms.sh`: a switch log, the reader assigning each check to its block by the log and dropping any
that overlap a switch). One switch moves both arms that have a choice: **cubic blocks** (W `cubic-restart`, H the host's
default) and **bbr blocks** (W `--congestion bbr`, H the route); S is the same in every block, so S anchors every comparison
across blocks. In `clean-40` two **stock blocks** add the defaults not otherwise run: nginx reloaded with S-stock's config
(W `cubic-restart`, H the default, which is also H's default config).

**Profiles**, PROFILES-OF-INTEREST's (`claude/profiles-of-interest`, [`../design/lab-host.md`](../design/lab-host.md) §10, its
limits as PROFILES-OF-INTEREST-FIX leaves them), one a segment, applied by `link-profile.sh` for the segment's length; the
filter takes source ports 443, 4433 and 4434, so every arm's server traffic, and H's TCP 4434 among it. **Core**, in this
order: `clean-40`, `loss1-40`, `loss3-40`, `far-40`. **Extension**, in this order, while the host's time allows:
`burst1-40`, `policer-10`, `deep-18`, none (the host's own path and qdisc). A segment is whole or not run.

**Cells**, on `usb_cine` and `dbts_b1` as §8.1 places them; each reading on the client's clock:

| cell | what | arms | readings |
| --- | --- | --- | --- |
| **K0** cold | a fresh context from `about:blank`, one GET of a 1 200 B file the job writes (`/h3/k0.bin`); W's dial | S, H; W's `new WebTransport` → `ready` beside, no verdict | the GET's `startTime` → `responseEnd` (Resource Timing), and its `connectStart` → `connectEnd` |
| **K1** one response | C1f's: the 467 kB AV1 MP4 of `usb_cine` as one GET on the page's connection; W's fill of the same frames on a ready session | W, S, H, H′ | the ask → every frame in hand |
| **K2** sixteen responses | `usb_cine`'s lossless frames 0-15 (about 77.6 kB each, 1.24 MB), sixteen GETs issued together on the page's connection, each body read as a stream and stamped per chunk; W's fill of the same frames | W, S, H | the ask → the last frame in hand; the **stall**: the summed time, inside the transfer, in which no byte of any of the sixteen reached the page for longer than half the segment's RTT (*corrected 2026-12-10, H2-ARM-DESIGN-FIX, B1*: on this server the stall is one response's recovery in both arms, not HOL across sixteen; §*Correction, K2*) |
| **K3** the DBT fill | C2r's: `dbts_b1` frames 0-15, about 34 MB, one `Range` GET; W's fill | W, S, H | the ask → frame 15 in hand; frame 0 in hand |

K3 runs in `clean-40`, `deep-18` and none only: a 34 MB fill under a loss-based controller at 1-3 % takes minutes (below).
A check past 90 s is void, with that reason.

**Setup checks**, the differences theory makes firm. A segment's readings count only when all of its checks pass; a check
that fails voids the segment (or, for SC5, the run's bbr blocks), says which and why, and the run goes on.

* **SC1, the protocol and the handshake's version.** §8.1's and §8.2's void rules (every S request `h3`, every H request
  `h2`, on the page's connection after K0), and every H request logged by nginx with `$ssl_protocol` `TLSv1.3`.
* **SC2, a cold connection one round trip longer for H.** QUIC: "A full 1-RTT handshake, in which the client is able to
  send application data after one round trip" (RFC 9001 §2.1, **source**), so S's GET leaves after one round trip; H's after
  two, TCP's SYN exchange then TLS 1.3's full handshake (RFC 8446 Figure 1, the client's Finished and first data in its
  second flight), with neither TCP Fast Open (not set in the config) nor 0-RTT (§8.1). So K0's median of H − S over the
  segment lies within 0.5-1.5 of the segment's RTT, the median `minrtt` of H's sockets (`ss -tin` on the host, sampled
  every 200 ms by the job). Below 0.5: a connection reused or a round trip saved where none should be; above 1.5: a
  handshake lost in most rounds; either voids the segment.
  *Corrected 2026-12-10 (H2-ARM-DESIGN-FIX, m1; the text above kept):* H − S alone cannot say which side moved, so each
  arm is read against its own count first: K0's `connectStart` → `connectEnd`, median over the segment, within 0.5-1.5 RTT
  for S (one round trip) and 1.5-2.5 RTT for H (two); a side outside its band voids the segment and is named as the one
  that missed, and only then is H − S read as above. S has a known way to miss high: "Prior to validating the client
  address, servers MUST NOT send more than three times as many bytes as the number of bytes they have received." (RFC 9000
  §8.1), so a certificate chain and handshake past three times the client's padded Initial costs S a round trip; the build
  prints S's first-flight bytes beside the reading, and a miss with the flight over that limit is voided with that reason.
* **SC3, the controller.** Every H socket on 4434 from the runner's address shows the block's controller in that sampling
  (`cubic` or `bbr`); W's server shows the block's flag (the switch log's `ps`); `tcp_available_congestion_control` lists
  `bbr` once the route is set.
* **SC4, the profile binds.** The helper's `qdisc.txt` drop share over the segment within 0.5-2 % for `loss1-40` and
  `burst1-40`, 2-4.5 % for `loss3-40`; H's `minrtt` at least 90 ms above `clean-40`'s in `far-40`; K3's H fill at 30-40
  Mbit/s in `clean-40` (the profile, not the path's ~53 Mbit/s, is the bottleneck); K1's goodput at most 10 Mbit/s in
  `policer-10`.
* **SC5, BBR does not back off on random loss.** "The core algorithm does not react directly to packet losses or delays"
  (`tcp_bbr.c`, v6.8), where CUBIC cuts its window on each loss event (RFC 9438 §4.6): in `loss3-40`, K1's H, bbr blocks
  against cubic blocks (each ÷ S of its round), ×0.7 or lower. Otherwise the route did not take and the run's bbr blocks
  are void.
* **SC6, flow control does not bind H.** The H session's `SETTINGS_INITIAL_WINDOW_SIZE` and its connection window (the
  runner's net log, `HTTP2_SESSION_SEND_SETTINGS` and `HTTP2_SESSION_UPDATE_RECV_WINDOW`), the host's `tcp_wmem` maximum and
  the runner's `tcp_rmem` maximum each at least 2.6 MB, twice the largest product, 40 Mbit/s × 0.26 s (`far-40`, **derived**);
  S's 4 MiB is (§8.1). If one is short, H's K1-K3 verdicts are void and the limit named.
  *Added 2026-12-10 (H2-ARM-DESIGN-FIX, n1):* the job prints `net.ipv4.tcp_no_ssthresh_metrics_save` with the host's other
  TCP settings (`tcp_congestion_control`, `tcp_wmem`, the root qdisc). Linux sets it to 1 (`sysctl_tcp_no_ssthresh_metrics_save = 1`,
  `net/ipv4/tcp_ipv4.c`, v6.8); at 0 every fresh H connection to the runner starts from the last one's cached ssthresh, which S
  has no equivalent of, so a 0 voids H's K0 and K1 readings and is named.

**HTTP/2 against HTTP/3, by profile.** The owner's expectation was "HTTP/3 slightly better clean, better under loss". What
the sources give, before any row:

* **Where the protocols differ.** The handshake (SC2): one round trip more for HTTP/2 on every new connection, 114-178 ms on
  this path at rest, 214-261 ms in `far-40` (**derived**: the measured RTT plus the profile's 100 ms one way). And head-of-line
  blocking across responses: "because the parallel nature of HTTP/2's multiplexing is not visible to TCP's loss recovery
  mechanisms, a lost or reordered packet causes all active transactions to experience a stall regardless of whether that
  transaction was directly impacted by the lost packet." (RFC 9114 §1.1); QUIC provides "reliable, in-order, per-stream
  delivery" (§1.2). *Corrected 2026-12-10 (H2-ARM-DESIGN-FIX, m2): those words are not in the RFC; §1.2 says "By
  providing reliability at the stream level and congestion control across the entire connection, QUIC has the capability
  to improve the performance of HTTP compared to a TCP mapping." (RFC 9114 §1.2).* Within one response both are in order: HTTP/3 buys nothing there.
* **Where they do not.** How fast a transfer goes, once open, is its controller's, and the controller is a setting of each
  stack, not of either protocol: H takes CUBIC or BBR by a route, W either by a flag, S has CUBIC only. Under random loss
  CUBIC cuts on every loss event and BBR does not (SC5's sources), so a comparison across controllers measures the
  controller. The protocol comparison is H against S in cubic blocks; the controller's is each arm's bbr blocks against its
  cubic blocks.
* **So the expectation is corrected.** Clean: HTTP/3 is better by one round trip on a cold connection (firm) and by no
  protocol reason on a warm one; the stacks differ (S's measured lead over W on transfers under a megabyte, cause
  untested, §8.1), so H against S is a reading, not a prediction from protocol. Under loss: HTTP/3 is better only where
  several responses share a connection, and there as **stalls** (K2's), whose cost to the whole transfer is about one round
  trip per loss event that reaches the page, small beside a loss-bound transfer (below); for one response (K1, K3) the
  protocol gives no difference. *Corrected 2026-12-10 (H2-ARM-DESIGN-FIX, B1; the text above kept): K2 does not show
  this on this server, because nginx sends the sixteen responses one after another in both protocols (§Correction, K2);
  the protocol's head-of-line difference is **not tested** by this protocol.* H under BBR can beat S under loss by its controller, which a reader must not take for the
  protocol. Where UDP is blocked or throttled HTTP/2 is the only one: "Measurement studies have shown between 3% [Trammell16]
  and 5% [Swett16] of networks block all UDP traffic, though there is little evidence of other forms of systematic
  disadvantage to UDP traffic compared to TCP [Edeline16]." (RFC 9308 §2); this path passes UDP (§8.1's runs), so never
  claimed here.
* **Kernel TCP against user-space QUIC.** At these rates the stacks' CPU does not bind: the host's tool used 16-27 % of
  its two CPUs sending up to 50 Mbit/s ([`evidence/host-ceiling.md`](evidence/host-ceiling.md), **measured**); the stacks'
  loss recovery and slow start differ (the kernel's RACK and HyStart, nginx's own and not read), **untested**.

**Correction, K2 (2026-12-10, H2-ARM-DESIGN-FIX, B1; the cell, its predictions and the text above kept).** The stall
predictions assumed the sixteen responses on the wire side by side. In this nginx they are not, in either protocol (sources
quoted in `claude/work-ledger:docs/queue/H2-ARM-DESIGN-REVIEW/sources.txt` and `claude/work-ledger:docs/queue/H2-ARM-DESIGN-FIX/sources.txt`, nginx release-1.29.0):

* *HTTP/3 (S).* A stream's buffered body becomes one STREAM frame put at the tail of the send queue (`ngx_quic_stream_flush`
  → `ngx_quic_queue_frame`: `ngx_queue_insert_tail(&ctx->frames, &frame->queue);`), up to `http3_stream_buffer_size` (4m in
  S) a stream (`flow = qs->acked + qc->conf->stream_buffer_size - qs->sent;`), and a lost STREAM frame goes back to the
  tail (`ngx_quic_resend_frames`). So S sends response 1, then 2, and so on.
* *HTTP/2 (H).* `ngx_http_v2_queue_frame` keeps the order of frames of equal rank and weight; nothing here sets either, so H
  sends them in turn too.
* *So.* With one response on the wire at a time, a loss stalls the page in S as in H until the sender passes that response's
  end: S delivers another stream's bytes during a recovery only when the loss falls in the last window of a response. A
  response is about 54 packets; the loss-bound window is about 1.22 ÷ √p packets, 12 at 1 % and 7 at 3 % (Mathis et al.,
  **derived**), so about 22 % and 13 % of S's loss events overlap the next response (**derived**, an upper bound: it assumes
  the next response is queued and the window full).
* *Not a fix: `limit_rate`.* Pacing each response (nginx's `limit_rate`, "Limits the rate of response transmission to a
  client. ... The limit is set per a request", nginx.org `ngx_http_core_module`) does make sixteen responses share the link,
  per stream in both protocols (the write filter's `c = r->connection;` is the HTTP/2 stream's fake connection and the QUIC
  stream's own). But its budget is whole seconds: `limit = (off_t) r->limit_rate * (ngx_time() - r->start_sec + 1) - (c->sent
  - r->limit_rate_after);` (`ngx_http_write_filter_module.c`), so each response releases a second's bytes at once, its first
  at the start, and sixteen started together burst together once a second. The idle between bursts would read as stalls in
  both arms, and a rate low enough to spread a 77.6 kB response makes the cell rate-bound, not loss-bound. Not adopted.
* **K2's predictions, replacing the stall column's "H's ×3 or more of S's" and "none for S while another stream is
  delivering"** (**theory**): the last frame H ÷ S as the table gives (the stacks' loss recovery, not the protocol); the stall
  H ÷ S ×0.9-1.5 in `loss1-40`, `loss3-40` and `burst1-40` (S's ×0.8-0.9 of H's from the overlap above, the stacks' recovery
  times not read); both near 0 elsewhere, as the table says. S-stock's 64 KiB buffer lets each stream send only 64 KiB ahead of
  its acks, so it interleaves in part (the 77.6 kB responses' tails); it runs in `clean-40` only, where both stalls are near 0.
* *What K2 is now.* A reading of each stack's recovery on sixteen responses sent in turn, not of HOL. A reading near ×1 says
  nothing about HTTP/3's per-stream delivery: no cell here makes responses interleave. Testing that needs a server that
  interleaves them (nginx would need prioritisation it is not told here; whether W's fill does is not read here); not queued.
* *Corrected 2026-12-10 (H2-ARM-BUILD, by H2-ARM-DESIGN-FIX-REVIEW's M1; the two bullets above kept).* The stall H ÷ S
  ×0.9-1.5 left out where nginx puts a resend: `ngx_quic_resend_frames` sends a lost STREAM frame to the tail of
  `ctx->frames`, behind every response `ngx_quic_stream_flush` has already queued whole. So after a loss in response *k*, S's
  page receives nothing until the sender has passed the rest of *k* (its later packets arrive and wait behind the hole) and
  reached *k* + 1: a gap of (packets of *k* left) ÷ window, up to about 4.5 RTT at 1 % and 7.7 at 3 % (54 packets over
  windows of 12 and 7, **derived**). H's kernel resends before new data, about one recovery, 1-1.25 RTT. A constant-window
  model (sixteen responses × 54 packets, no CUBIC cut, no reordering; `claude/work-ledger:docs/queue/H2-ARM-DESIGN-FIX-REVIEW/k2_stall.txt`)
  gives the median stall H ÷ S 0.65 at 1 % and 0.43 at 3 %, and a CUBIC cut lengthens S's gap further. **K2's stall
  prediction, replacing ×0.9-1.5** (**theory**): H ÷ S ×0.3-0.9 in `loss1-40` and `burst1-40`, ×0.2-0.7 in `loss3-40`; the
  last frame as before. S's longer stall is nginx's send order, not HTTP/3's: a reader must not take it for the protocol, as
  the paragraph above says of a reading near ×1. *n1 extended*: K2's 1.24 MB is within slow start's reach as K1's is, so
  `tcp_no_ssthresh_metrics_save` at 0 voids H's K2 readings too.

Loss-bound times, for the host's budget: a loss-based sender's rate is about MSS ÷ RTT × 1.22 ÷ √p (Mathis et al., 1997;
**theory**, Reno's, a floor for CUBIC), 0.94 Mbit/s at 1 % and 0.54 at 3 % at 150 ms (**derived**), so 34 MB would take 5-8
minutes, 467 kB 4-7 s and 1.24 MB 10-18 s; slow start before the first loss shortens the small ones.

**Predictions**, written now. H ÷ S is in cubic blocks; "bbr ÷ cubic" is an arm's bbr blocks against its cubic blocks,
each check ÷ the S of its round:

| profile | K0 H ÷ S | K1 H ÷ S | K2 H ÷ S: last frame; stall | K3 H ÷ S | H: bbr ÷ cubic (K1) | why |
| --- | --- | --- | --- | --- | --- | --- |
| `clean-40` | ×1.4-1.6 (SC2) | ×0.90-1.20 | ×0.90-1.15; both near 0 | ×0.95-1.10 | ×0.85-1.10 | one extra round trip over about two in K0; a warm transfer has no protocol difference, and 10 segments against 12 000 B is under a round trip; the cap binds K3 in both. **S-stock ÷ S** (stock blocks, each ÷ W of its round): K1 ×1.1-1.6, K2 ×0.95-1.15 (one stream credited 64 KiB a round trip, 3.5 Mbit/s at 150 ms, §8.1's derivation; sixteen streams 1 MiB a round trip) |
| `loss1-40` | ×1.3-1.7 | ×0.80-1.25 | ×0.85-1.20; H's ×3 or more of S's | — | ×0.3-0.8 | both CUBIC, one response: their loss recovery alone; K2's stall is HOL, about one RTT a loss event for H, none for S while another stream is delivering |
| `loss3-40` | ×1.3-1.8 | ×0.80-1.30 | ×0.85-1.25; H's ×3 or more of S's | — | ×0.15-0.6 (SC5: ×0.7 or lower) | as `loss1-40`, more loss events; a lost handshake packet costs either one a timeout |
| `far-40` | ×1.3-1.5 | ×0.90-1.20 | ×0.90-1.15; both near 0 | — | ×0.85-1.10 | the extra round trip is 214-261 ms; slow start from 14.5 kB and from 12 000 B needs the same six round trips to 467 kB (**derived**) |
| `burst1-40` | ×1.3-1.7 | ×0.80-1.25 | ×0.85-1.20; H's ×2 or more of S's | — | ×0.4-0.9 | `loss1-40`'s average in runs of about 3.9: a quarter of the loss events, so CUBIC cuts less and the stalls are fewer (**theory**) |
| `policer-10` | ×1.3-1.6 | ×0.80-1.30 | ×0.85-1.25; not predicted | — | ×0.8-1.3 | a 32 kB bucket drops bursts: nginx's unpaced sends against the kernel's; BBR "may ... adjust the sending rate if it estimates there is a traffic policer" (`tcp_bbr.c`), its long-term sampling, where CUBIC cuts; not decided expected |
| `deep-18` | ×1.4-1.6 | ×0.90-1.20 | ×0.90-1.15; both near 0 | ×0.95-1.10 | K3 ×0.95-1.05 | the 18 Mbit/s cap binds every arm; the 800 ms queue costs a second transfer, not one (H's `srtt` under cubic rising toward a second and under bbr staying near `minrtt` is recorded, no verdict) |
| none | ×1.4-1.6 | ×0.85-1.20 | ×0.90-1.15; both near 0 | ×0.95-1.10 | ×0.85-1.10 | the path's own cap and burst drops (`host-ceiling.md`); H-cubic paced by `fq` only if the host's root is `fq` (printed) |

W's readings (W ÷ S, W ÷ H, W bbr ÷ cubic) are reported with the rule's verdicts and no prediction beyond §8.1's; the
relay predicts W bbr ÷ cubic well below 1 under loss.

**Order, n and the rule.** In a segment: one warm-up round (discarded), then blocks cubic, bbr, bbr, cubic of four rounds
each (in `clean-40`: cubic, bbr, stock, stock, bbr, cubic; the stock blocks run K0-K2 only); every cell every round,
`lab/order.mjs`'s order over each cell's arms; 8 rounds an arm and controller a run, two runs on two runners. The rule is
§8.1's (the median of R − 1, its 95 % bootstrap interval, 10 000 resamples of rounds, seed 1; the floor m = 2 % or the A/A
interval's larger end, here K1's H′ ÷ H, which K0, K2 and K3 also use; each run alone, a verdict held only if both runs give
it), with R = H ÷ S of the round. Across blocks, R = (X ÷ S of its round) in one block type against the same in the other,
the statistic the ratio of their medians − 1 with both resampled; S ÷ S across the block types is its A/A and floor.
*Corrected 2026-12-11 (H2-ARM-RUN-FIX, B1; the text above kept):* `h2_read.py` had judged every bbr ÷ cubic with K1's
H′ ÷ H floor; it now takes each reading's floor from S's own bbr ÷ cubic of the same reading, max(2 %, the larger end of
its interval in absolute value), as this paragraph says. S-stock ÷ S, which the paragraph does not name, is read as
(S ÷ W of its round) in stock blocks against cubic blocks, so W is its anchor: its floor is W's own stock ÷ cubic of the same
reading, by the same logic.

**Host time and egress** (**derived**, from H3-HOST-RUN's 643-784 ms C1f and 6.5-6.7 s C2r, **measured**, the loss-bound
times above and about 1 s a fresh context; each switch of W's server about 30 s): rounds of about 45 s (`clean-40`), 48 and
22 s (`loss1-40`, cubic and bbr), 78 and 22 s (`loss3-40`), 21 s (`far-40`); the core is about 55 min a run, 65 with the
deploy and set-up, **about 2 h 10 min for two runs**. The extension adds about 55 min a run (`deep-18` 21, none 15,
`burst1-40` 10, `policer-10` 8). Egress about 2.2 GB a run for the core (K3's 17 × 3 × 34.3 MB in `clean-40`, the small
cells' 0.4 GB), 1.75 GB more for each of `deep-18` and none. H2-ARM-RUN runs the core, then the extension in its order
while HOST-LOCK and its latest allow, and names what it left.

**What it decides.** Nothing is adopted. It answers the owner's question, HTTP/2 against HTTP/3 from the same server on
this path, profile by profile, with the controller held equal (cubic blocks) and then let go (bbr blocks); it checks the
setup by SC1-SC6, the first readings whose answer theory fixes; and it prices a fetch design's TCP fallback beside §8.2's
WS. A stall in K2 under loss is HOL's measured cost on several responses; a K1 or K3 difference is the stacks', never the
protocol's. *Corrected 2026-12-10 (H2-ARM-DESIGN-FIX, B1): K2's stall is each stack's recovery on responses sent in turn
(§Correction, K2), not HOL's cost; the HOL difference is untested here and never claimed.*

**Never claimed**: §8.1's list; a network that blocks or throttles UDP; HTTP/2 or HTTP/3 with prioritisation (neither
nginx path is told an order here); an ask during a running fill under HTTP/2 (§8.2's H3-ASK-FILL has S's); BBRv3; TCP Fast
Open or 0-RTT; a host-wide controller change; the profiles' realism past their sources (§10).

**Built 2026-12-10 (H2-ARM-BUILD, `claude/h2-arm-build`; nothing timed, nothing run against the host).** What the run
takes, and where it differs from the text above:

* *The host's job*, `lab/host/h2.sh warm_s=<s> <profile>=<slot_s>... <series>...` (`h2.py`): S's nginx for the whole job
  (§8.1's config, the log adding each request's peer and `$ssl_protocol` for SC1), and for each profile a segment: the
  profile applied, a warm-up in which the runner's address is the one peer nginx logs (any other peer, an IPv6 one, or none
  stops the run, exit 5), then the blocks in the order above, each switching W's servers (`arms.py`'s `Deploy`, `--congestion
  bbr` in bbr blocks), H's route (the helper's new `route-bbr`, below) and, around the stock blocks, S's config (nginx
  reloaded); a switch log (`switch.jsonl`: segment, profile, block, kind, start, end, W's command, the kernel's
  `tcp_available_congestion_control`), H's sockets on 4434 every 200 ms (`ss.jsonl`: controller, `rtt`, `minrtt`, the peer
  only "runner" or "other"), each segment's qdisc counters, and the access log with every peer written as runner or other.
  It prints the host's TCP settings (`tcp_no_ssthresh_metrics_save` among them), the default device's root qdisc, and S's
  first flight read once over TCP 4434 (the TLS 1.3 handshake's bytes up to the server's Finished, record headers included;
  QUIC carries the same messages, so it is read against RFC 9000 §8.1's three times the client's Initial). A plan over
  3 300 s (each block allowed 60 s for W's switch) is refused: the runner's timeout is 3 600 s, so the core is several jobs.
  The job serves `/h3/segment.json` (segment, profile, block kind) for the client.
* *The helper* gains `route-bbr <ipv4> <deadline_s>` and `route-clear` ([`../design/lab-host.md`](../design/lab-host.md)
  §10): one route, `proto 122`, `congctl lock bbr`, only to an address the host reaches by its default route, removed by
  its own deadline. Tested in two network namespaces on a GitHub-hosted runner (kernel's BBR loaded on first use: the runner
  listed `reno cubic` before; the routed peer's accepted socket `bbr`, another peer's `cubic`), 5 of 6 mutants killed, the
  survivor a loopback clause the route check already covers, dropped (`claude/work-ledger:docs/queue/H2-ARM-BUILD/`).
* *The client*, `lab/net-client/h3.mjs` with `"cells": ["K0", "K1", "K2", "K3"]`: arms W, S, H and HH (H′), H and HH from
  §8.2's QUIC-less browser. K0: S and H each a cold context and one GET of `/h3/k0.bin` (1 200 B), read from Resource Timing
  (`fetchStart` → `responseEnd`, `connectStart` → `connectEnd`); W's `new WebTransport` → `ready` beside. K1 and K3 are
  C1f's and C2r's readings, unchanged. K2: `usb_cine`'s frames 0-15, sixteen `fetch()`es together, every chunk's arrival kept
  (`arrivals`, ms after the ask) for the reader's stall; W's K2 the same frames as one fill. K3 is skipped where the job's
  `segment.json` names a profile other than `clean-40`, `deep-18` or none, or a stock block. SC6's HTTP/2 windows come from
  one GET in a QUIC-less browser writing the net log, before the rounds (`h2Session` in the settings line). A page check of
  K2's page function on loopback (HTTP/1.1, sixteen 77.6 kB bodies) returned every hash right and two chunks a body.
* *The reader*, `lab/net-client/h2_read.py JOB_DIR,ROWS ...`: each check placed in the block that served it, 1 s clear of
  its ends (the two clocks' offset), as `assign.py` does; K2's stall is the sum of the gaps between arrivals longer than half
  the segment's RTT (the median `minrtt` of the runner's H sockets); SC1-SC6 as above, each voiding what it says (SC2, SC3,
  SC4 the segment; SC5 every bbr reading of the run; SC6's windows H's K1-K3, its ssthresh H's K0-K2; SC1's TLS version every
  H ÷ S); then H ÷ S in cubic blocks by round, its floor 2 % or K1's HH ÷ H interval; each arm's bbr ÷ cubic (each ÷ S of its
  round, medians of the two sets, both resampled) beside S's own bbr ÷ cubic as its A/A; S-stock ÷ S (each ÷ W of its round).
  A K2 stall of none has no ratio: a round whose S stall is 0 is left out of H ÷ S, and a bbr ÷ cubic whose base holds a 0 is
  not read, so where both stalls are near 0, as predicted clean, the stall gives no verdict.
* *Tests*: `lab/host/h2_test.py`, `lab/net-client/h2_read_test.py`, the K cases of `lab/net-client/h3.test.mjs`, in the
  gate; 11, 14 and 8 mutants, all killed (`claude/work-ledger:docs/queue/H2-ARM-BUILD/`). The lab steps of the gate pass but
  two client-telemetry ones whose files are not on this branch; the whole gate not run here (no WASM toolchain).
* *For the run*: the coordinator reinstalls the helper from this branch's reviewed commit (its `route-bbr`), as §10 says. Not
  built: W's K0 reads the dial only (no verdict, as the table says); SC4's `far-40` bound needs `clean-40` in the same run.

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
them together, which is design work (**theory**). *Corrected 2026-12-10 (TRANSFER-ARMS-PLAN, from TRANSFER-OPTIONS-REVIEW m3):*
`fetch()`'s `priority` option ships in all three engines, so a G that honours RFC 9218 urgency could send an ask ahead of the
fill with no token (**theory**); a token is needed only to change the fill's own contents. nginx honours none, so S is unchanged. Otherwise the page aborts the fill and re-asks from where it stopped, which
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
on TCP 443 behind nginx through PR 510, under review). *Corrected 2026-12-10 (TRANSFER-ARMS-PLAN, from TRANSFER-OPTIONS-REVIEW m1):* PR 510 was merged into
`claude/release-v0` on 2026-12-08 (`30a70d337`), and the lab host deploys it (`WS_URL` through nginx's 443, `lab/host/deploy.sh`). The server orders it as today, so an ask jumps the fill. Any bytes TCP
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

**The arms plan** (TRANSFER-ARMS-PLAN, 2026-12-10, for the owner's word that day: try every way of receiving unless theory
clearly rules it out, and their variations). *Nothing built or timed. Every prediction, build estimate and host estimate here
is **theory** or **derived**; every measured number links its source.* Each way of the table above, and each variation of it,
is either an **arm** (what it alone shows, what it needs built, the host minutes) or **ruled out** with its reason. A layer that
leaves the bytes on the wire unchanged is placed where it would differ (the client's work, the cache), not as a transport arm.

| way, variation | arm or ruled out | what it alone shows | needs built | host | group |
| --- | --- | --- | --- | --- | --- |
| WebTransport, the shared stream | **W**, the baseline | — | — | — | — |
| WebTransport, its own shapes (per-frame, ranked streams, the send window, the controller) | arms of other rows | HOST-ASK-QUEUE, HOST-CC-POLICER, RANKED-DEEP-CAUSE | — | theirs | — |
| WebTransport datagrams | **ruled out** | — | — | — | — |
| `fetch()` one GET a frame, all 16 at once | **measured** (C2f) | — | — | — | — |
| `fetch()` one GET a frame, K = 1 and K = 4 in flight; a GET of a group (a range of g = 4 frames) | **arm** (variation of C2f and C2r) | how a fetch design's own lever, frames in flight or frames a GET, moves frame 0 and the fill, between C2f (g = 1, K = 16) and C2r (g = 16, K = 1) | client cells only | ~6 min a run | 1 |
| `fetch()` a byte range of frames 0-15 | **measured** (C2r) | — | — | — | — |
| `fetch()` the whole file | ultrasound **measured** (C1f); DBT's 107 MB **ruled out** | — | — | — | — |
| an ask during a running fill: abort the fill and re-GET the rest; a second GET beside the fill | **arm** | the case where the ways differ most and §8.1 never claims: how long an exact frame takes when asked mid-fill, against W, whose server puts it first | client cells only (S is built) | ~9 min a run | 1 |
| the element's `src`, a seek during its load | **arm** (variation of C1e) | which ranges the browser fetches on a jump and how long the frame takes to present: the element's own ask during a fill | a client cell (C1e's net log) | ~2 min a run | 1 |
| the WebSocket (built, deployed on TCP 443 behind nginx) | **arm** **WS** | TCP on the real path: the kernel's loss recovery and its restart after a silence (the relay's ×1.35-1.70 after 5 s, [`evidence/stacks.md`](evidence/stacks.md) §6.2), and T6's fallback cost | client cells only (`client/viewer/check.mjs` has the client) | ~15 min a run | 1 |
| `fetch()` over HTTP/2 (every fetch way's TCP fallback) | **arm** **S-h2** | what a fetch design costs where UDP is blocked, beside WS | client cells; S already listens on TCP 4434 with `http2 on` (`lab/host/h3.py`) | in WS's run | 1 |
| one GET whose body streams a fill in the server's order | **arm** **G** | the stack against the delivery's shape: G is quinn with W's controller and window behind a GET; with S it splits H3-HOST-RUN's untested lead | the server's lab GET path (below) | ~40 min a run | 2 |
| `fetch()`'s `priority` (the ask `high`, the fill `low`) | **arm**, on G only | whether a priority hint lets an ask pass a fill with no token (TRANSFER-OPTIONS-REVIEW m3) | G honouring RFC 9218 urgency | in G's run | 2 |
| Media Source Extensions fed by `fetch()` | a **client** cell, not a transport arm | the element's decode fed by our fetch: our order and our ask with the browser's decoder; the iPhone's `ManagedMediaSource` eviction | a goal-3 view cell, on a phone | none | 3 |
| a service worker with the Cache API | a **cache** cell, not a transport arm | a repeat view from Cache Storage against `cache.js`'s OPFS files | a cache cell in a container | none | 3 |
| a WebRTC data channel | **not built**: not ruled out by theory, last by return | SCTP's congestion control on the path | a server WebRTC stack and signalling | — | named |
| Media over QUIC | **ruled out** as a transport arm | — | — | — | — |

**What is ruled out, and why.**

* **WebTransport datagrams.** RFC 9221's abstract: "This document defines an extension to the QUIC transport protocol to add
  support for sending and receiving unreliable datagrams over a QUIC connection." (**source**, read 2026-12-10). An exact frame
  over them needs the application's own retransmission or FEC, and §6 finds FEC costs a long transfer its completion time. Not
  an exact path (**theory**).
* **DBT's whole file as one GET.** Its shape is C2r's, longer: one response in file order on one stream. C2r's 34 MB already
  runs ~~at about the cap for several seconds (C2r, a tie with W in both runs)~~ for several seconds, so 107 MB adds host egress, about 3.6 GB a run
  (**derived**), and no mechanism C2r lacks (**theory**). *Corrected 2026-12-10, on review (TRANSFER-ARMS-PLAN-REVIEW m6;
  H3-ASK-FILL-BUILD):* C2r was not decided in run 1 and a tie in run 2 (**measured**, [`evidence/h3-fetch.md`](evidence/h3-fetch.md)),
  its fill at about 41-42 Mbit/s, not the cap; the ruling holds, neither changes the shape. Ultrasound's whole file is C1f, measured.
* **Media over QUIC.** "A publish/subscribe protocol that runs over QUIC and WebTransport" (**source** [T10]): in a browser its
  wire is W's streams. What it adds is relays, fan-out and stale objects dropped (§7); an exact frame cannot be dropped. It
  would answer a many-viewer question, which nothing here asks (**theory**).

**What is not ruled out but is not built.** The **WebRTC data channel** carries exact bytes, reliable and ordered per
stream (RFC 8831 §5, **source** [T9]), so theory does not rule out its delivery. It is last by return: alone it would show
SCTP's congestion control on this path, a controller no product decision waits on; it brings no migration, no TCP fallback and
no cache (above); a 2.15 MB DBT frame is about 135 messages at RFC 8831 §6.6's 16 KB (**derived**); and the server needs ICE,
DTLS, SCTP and a signalling exchange, days of build (**theory**). Named, so it can be raised if a cell shows QUIC's own
controller is the bound.

**Layers, placed where they differ.** **Media Source Extensions** move no byte differently: the page fetches, then appends
to a `SourceBuffer`, so on the wire it is the `fetch()` row it rides on (**theory**). It differs in the client: the element
decodes, but our order and our ask feed it. Its cell belongs to goal 3's view decision (element playback), on a phone: first
frame presented and every frame presented after a jump, against `src` and WebCodecs, and on an iPhone whether
`ManagedMediaSource` evicts (F126, [`../decode/browser.md`](../decode/browser.md)). The **service worker with the Cache API**
differs at the cache: a repeat view from Cache Storage against `cache.js`'s OPFS files, in a container with no host. It can
hold only whole responses ("If innerResponse's status is 206, return a promise rejected with a TypeError.", **source** [T4]),
so it fits a GET-a-frame or GET-a-group design, not a `Range` one. Both wait until a GET way wins a transport cell: a cell
built for a layer over a wire that may never ship returns nothing (**theory**).

**The order, by expected return per build hour** (**theory**; build hours are estimates, host minutes derived from §8.1's
50 s round and about 47 Mbit/s of fill).

1. **An ask during a running fill** (group 1). It is the one cell where the ways split by who orders the bytes, and the one
   §8.1 never claims; on the relay, one GET a frame was ×1.67-1.80 slower there, and the fill-shaped arm's abort never took
   effect (**measured**, [`evidence/stacks.md`](evidence/stacks.md) §6.1, §6.3). If a fetch way loses here by far, no GET design
   follows, whatever the fills say. Cell: C2r's fill of frames 0-15, an ask for frame 40 at the fill's 2nd second (frame 40
   is outside the fill, so its bytes are new). Arms: W, W′; **S-abort** (abort the range GET, GET frame 40, GET the rest from
   where the fill stopped, the downloader's re-issue); **S-beside** (GET frame 40 beside the running fill); the element's seek
   on C1e's MP4 to its last group at the load's 2nd second (each request's `Range` from the net log; first frame presented
   after the seek, no verdict, as C1e). Reading: the ask → frame 40 in hand, and the fill's end. Variations K and g: the
   C2r/C2f fill by K = 1, K = 4 and a GET of g = 4 frames. Predictions, written now: S-beside ×1.3-2.0 of W's ask (two
   responses share the path, nginx with no priorities; the relay's ×1.67-1.80), S-abort ×1.1-1.5 (one round trip for the
   abort, the aborted bytes in flight spent); the fill's end ×1.00-1.10 for S-abort; K = 1 frame 0 ×0.85-1.00 and the fill
   ×1.05-1.30 (a round trip of silence a frame at 114-197 ms, 16 frames); K = 4 and g = 4 a tie with C2f. Build: the cells in
   `lab/net-client/h3.mjs` and `h3-cells.mjs` beside §8.1's, each tested and mutated, about half a day; nothing on the
   server. Host: about 17 min a run (the ask cell 9, K and g 6, the seek 2), two runs and set-up about an hour; egress about
   4.0 GB a run (**derived**: 17 rounds × seven 34 MB fills, the ask's 2.1 MB beside).
2. **The TCP ways** (group 1): WS and S-h2 on C0, C1f, C2r and C2a, with C2a's ask at 1 s and at 5 s after the fill (the
   kernel's restart after a silence halves its window once per RTO, `tcp_cwnd_restart()`, quoted in
   [`evidence/stacks.md`](evidence/stacks.md) §6.2). It feeds T6 (the WebSocket as default, fallback or race), which today has
   only a reading on the host, no comparison (`docs/lines/transport.md` T6). Predictions: fills ×0.95-1.10 of W (the cap
   binds both; TCP's loss recovery differs only under the host's burst drops); C2a at 1 s ×0.95-1.05, at 5 s ×1.2-1.7 for
   WS and S-h2 (the relay's AA cell); C0 ×0.9-1.1 (TCP and TLS 1.3 against QUIC's dial plus CONNECT; the relay's first frame
   tied within one RTT). Build: about 3 h, both clients exist (`client/viewer/check.mjs`'s WebSocket, `fetch()` with the
   force-QUIC switch left off and Chromium's `--disable-quic` switch, which the build checks at the runner's tag; every S-h2
   request's `nextHopProtocol` must read `h2`, else void). Host: about 15 min a run, an hour with set-up; egress about
   2.3 GB a run (**derived**, as §8.1).
3. **G, and the priority hint on it** (group 2, after group 1's runs). H3-HOST-RUN found S faster on C1f (×0.81 and ×0.79)
   with the cause untested (§8.1, *Corrected* line). G holds W's stack (quinn, its pacer, `cubic-restart`, 12 000 B) behind a
   GET, so S against G against W splits the lead: G near W says the lead is nginx's stack, a lever on our server's sending
   (pacing, ACK handling, the slow-start exit); G near S says it is the delivery's shape (**theory**; the relay predicts G near
   W: its H3-fill tied W on CLEAN, ×1.000-1.002, [`evidence/stacks.md`](evidence/stacks.md) §6.1). G also carries the two
   things S cannot: a fill in the server's order with an ask that jumps it inside the server, and RFC 9218 urgency, which
   nginx lacks; RFC 9218 itself says "Expressing priority is only a suggestion." (§10, **source**, read 2026-12-10), so the cell
   reads whether ours honours it. Build: the lab GET path (`claude/transport-arms:server/src/transport/lab_get.rs`, 303 lines,
   and 67 in `server.rs`, 2026-11-19) carried onto `claude/release-v0` behind a lab feature, in the lab image's `-stats` tag
   only; urgency read from the request's `priority` header; the fetch carrier exists (`claude/transport-arms:lab/transport-arms/fetch-session.ts`),
   §8.1's harness reused. About a day and a half with its review (**theory**). **A port is needed first**: G is a quinn
   endpoint of its own (stacks.md §5.7 item 1), and the host opens UDP 4433 (W) and 4434 (S) only; so G alternates with S on
   4434 in ABBA blocks (`lab/host/arms.sh`, the host's clock) or a third UDP port is opened at the provider, which is the
   owner's. Host: about 40 min a run.
4. **The layers** (group 3), after a GET way wins a transport cell: the MSE cell (goal 3, a phone) and the cache cell (a
   container).
5. **Named**: the WebRTC data channel.

**The first group** is rows 1 and 2: client cells on servers the host already runs, no server build. Its rows, to be appended
with their reviews once this plan's review passes: H3-ASK-FILL-BUILD (row 1's cells, tested and mutated, nothing timed), its
review, H3-ASK-FILL-RUN (holds HOST-LOCK; rows on `lab-host/results`, the verdict by §8.1's rule with the A/A floor) and its
review; then TCP-WAYS-BUILD, its review, TCP-WAYS-RUN (holds HOST-LOCK) and its review. The two builds can run at once; the
runs hold the host one at a time. Together about two host hours and 12.6 GB of egress (**derived**), inside the queue's host time
to 12-11 18:00 only if both builds land by 12-11 morning; otherwise the second run waits for the next queue (said so, not
squeezed).

**Never claimed by this plan's arms**: a phone, a radio, migration and 0-RTT (no cell changes network), Firefox or Safari,
anything past the host's about 53 Mbit/s, several viewers, a CDN.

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

**An ask during a fill, and the fill's own levers** (protocol, H3-ASK-FILL-BUILD, 2026-12-10; *pre-registered before any
code of its cells, by the session that builds them and runs none of them (H3-ASK-FILL-RUN). Nothing here is measured; every
prediction is **theory**, every host estimate **derived**.*) The plan's item 1, with TRANSFER-ARMS-PLAN-REVIEW's M1, m1, m2 and
m8. The servers, the harness page, the fresh context a check, the ready transport before every clock, the delivery boundary,
the content and the void rules are §8.1's, unchanged; what follows adds three cells.

| cell | series | arms | readings |
| --- | --- | --- | --- |
| **C3** an ask during a fill | `dbts_b1`, the fill frames 0-15 (34.3 MB), the ask frame 40 (about 2.1 MB) at **T = the fill's ask + 2 000 ms** | **W**, **W′**: `stream_frames 0-15` on the ready session; at T `request_frame 40`; when frame 40 lands, `stream_frames` from the first frame of 0-15 not in hand to 15, as the product's downloader re-asks the rest (the server ends a fill at any message, [`../WIRE.md`](../WIRE.md) §An ask during a fill; the re-ask after the asked frame lands, measured by `claude/work-ledger:docs/queue/MESSAGES-REVIEW-REVIEW/jump-out.txt`); a frame of the old fill landing late counts. **S-abort** (`Sa`): C2r's range GET, read as a stream; at T its `AbortController` aborts it, then one GET of frame 40's file; when that response's headers arrive, one range GET of the rest, from the first byte of the fill not read to frame 15's end (the bytes already read are kept). **S-beside** (`Sb`): C2r's range GET; at T one GET of frame 40's file beside it, on the same connection | **ask**: T → frame 40 in hand; **fill**: the fill's ask → frames 0-15 all in hand; **fill frame 0** |
| **C4** the fill by frames in flight and frames a GET | `dbts_b1`, frames 0-15, no ask | **W** (C2r's W, a clean fill), **Sf** (C2f: 16 GETs a frame at once, K = 16), **K1** (one GET a frame, the next issued when the last body ends), **K4** (four GETs a frame in flight, the next in frame order issued when one ends), **g4** (four range GETs of the whole file, frames 0-3, 4-7, 8-11, 12-15, issued together) | **fill**, **fill frame 0** |
| **C1s** the element's seek during its load | `usb_cine-q8-g8`'s MP4 as C1e's `src` (`preload="auto"`, a browser of its own writing the net log) | **Sk** | **seek → `seeked`**; seek → first frame presented (`requestVideoFrameCallback`, where it fires); each media request's `Range`, `Content-Range` and status from the net log; whether the file's last byte was read before the seek |

**C1s's moment, changed from the plan, with its reason.** The plan seeks "at the load's 2nd second"; C1e's load of the
whole 472 941 B MP4 took 618-643 ms (**measured**, [`evidence/h3-fetch.md`](evidence/h3-fetch.md)), so at 2 s nothing is
loading. The seek is set at `loadedmetadata` instead (the `moov` sits at byte 28, so metadata comes with the first bytes,
§8.1's m1), to the last group's first frame: frame 56 of 64 at G 8, its time from the manifest's samples. A check whose
net log shows the file's last byte read before the seek is labelled **after the load**, not void. C1s decides nothing.

**C3's void rules, beside §8.1's.** A check is void when all 16 fill frames were in hand before T (the ask came after the
fill); in Sa, when any byte of the aborted body is read after `abort()` returned (m8: the relay's fill-shaped arm never
aborted, [`evidence/stacks.md`](evidence/stacks.md) §6.3), or when the rest's GET is answered other than 206 with the
asked `Content-Range`; in every S arm, when a request expected is not on `h3` or not on the page's connection (§8.1).
**m8's test**: on a fake link that delivers bytes in the order they were asked (a queue, the case where an abort matters),
frame 40 lands before the aborted fill's frame 15, and the arm reads no fill byte after the abort; a mutant that skips the
abort fails both.

**The rule** is §8.1's, unchanged: per round R = X ÷ base, the median of R − 1, its 95 % bootstrap interval (10 000
resamples, seed 1), the floor m = 2 % or the A/A interval's larger end where larger, each run alone, a verdict held only if
both runs give it, an arm with more than 2 of 16 rounds void without a verdict. The base and the floor of each reading,
named (m2):

| reading | X ÷ base | floor from | predicted (theory) | why |
| --- | --- | --- | --- | --- |
| C3 ask | Sa ÷ W | C3 ask's W′ ÷ W | ×1.1-1.5 | one round trip for the abort and the new GET; the aborted bytes already in flight are spent, nginx still sends what it queued |
| C3 ask | Sb ÷ W | C3 ask's W′ ÷ W | ×1.3-2.0 | two responses share the path and nginx has no priorities (§8.1 *Why nginx*); the relay measured ×1.67-1.80 ([`evidence/stacks.md`](evidence/stacks.md) §6.1). Against it: W's ask waits behind the fill already written to quinn, up to Chromium's 6 MiB of credit (§An ask during a fill in [`../WIRE.md`](../WIRE.md)), about 1.2 s at 41 Mbit/s (**derived**), so Sb may tie or win |
| C3 fill | Sa ÷ W | C3 fill's W′ ÷ W | ×1.00-1.10 | both re-ask the rest; Sa's abort drops what nginx had queued, W's re-ask re-sends what quinn had written |
| C3 fill | Sb ÷ W | C3 fill's W′ ÷ W | ×0.95-1.10 | the same 36.4 MB cross the path in both; Sb never idles the fill |
| C3 fill frame 0 | Sa, Sb ÷ W | C3 frame 0's W′ ÷ W | ×0.85-0.90 | before T, so C2r's frame 0 again (×0.86 and ×0.87, measured) |
| C4 fill | Sf ÷ W | C3 fill's W′ ÷ W | ×0.97-1.10 | C2f again (measured ×0.96, ×0.96) |
| C4 fill | K1 ÷ Sf | C3 fill's W′ ÷ W | ×1.27-1.40 | one round trip of silence between frames, 15 gaps, at the measured 117-178 ms against the measured 6.5-6.7 s fill (**derived**, m1), if the window survives a gap far shorter than an RTO |
| C4 fill | K4 ÷ Sf, g4 ÷ Sf | C3 fill's W′ ÷ W | a tie | four responses keep the path busy through each gap: a 2.1 MB frame is about 400 ms at 41 Mbit/s, two to three round trips (**derived**) |
| C4 frame 0 | K1 ÷ Sf | C3 frame 0's W′ ÷ W | ×0.95-1.05 | frame 0 alone on the path, as Sr's; C2f's frame 0 already measured as Sr's (×0.88 and ×0.85 against ×0.86 and ×0.87), so sharing with 15 did not slow it |
| C4 frame 0 | K1 ÷ W | C3 frame 0's W′ ÷ W | ×0.85-1.00 | as C2r's frame 0 (m2: this is the plan's band, its base W) |
| C4 frame 0 | K4 ÷ Sf, g4 ÷ Sf | C3 frame 0's W′ ÷ W | a tie | as K1 |

C3's W and W′ make the A/A of the ask, the fill and frame 0; C4 has no W′ of its own (M1 asks for C2f and a clean W in the
rounds, not a second clean W), so its floor is C3's fill A/A, wider than a clean fill's would be: conservative.

**What it decides.** Nothing is adopted (§8). If Sa or Sb is worse than W on C3's ask in both runs, no GET design
follows on this path whatever the fills say (the plan's item 1); if both tie or win, the next question is G (item 3).
K1, K4 and g4 say how a GET design must keep its fill busy; C1s says what the element asks for after a jump.

**Order and host.** Every cell every round, `lab/order.mjs`'s order over each cell's arms; 17 rounds a run (one warm-up),
two runs on two runners. A round is about 85 s (**derived**: nine fills of 34.3 MB at about 41 Mbit/s, 60 s, K1's gaps
2 s more, and eleven fresh contexts at about 1 s, plus each ask's 2.1 MB), so a run is about 24 min; the host's egress
about 5.4 GB a run (17 × 9 × 34.3 MB plus 17 × 4 × 2.1 MB, **derived**). ask.json:
`{"check": "h3", "cells": ["C3", "C4", "C1s"], "rounds": 17}`.

**Never claimed**: as §8.1's list, less "an ask during a running fill"; one ask a fill, at one moment (2 s), of one frame
outside the fill; the server's other answer to an ask (row 249's one queue, not built) is not an arm.

**Built 2026-12-10** (H3-ASK-FILL-BUILD, `claude/h3-ask-fill`; nothing timed on the host). Where the build had to choose:

* **S's arms live in `lab/net-client/h3/ask.js`**, imported by the harness page, so a fake `fetch` tests them in Node
  (`h3-ask.test.mjs`, in the gate): on a link that sends bytes in the order asked, Sa's frame 40 lands before the aborted
  fill's frame 15 and no aborted byte is read after the abort; a browser that hands over aborted bytes late has them counted
  (the check void) and never stitched into the fill (m8). `h3.sh`'s `page()` copies the whole page directory, so the host
  serves `ask.js` with no change; C0's local route serves it too.
* **C4's Sf is read through the same code as K1, K4 and g4** (`fillBy`, each frame stamped at its last byte as it streams),
  not C2f's `sFrames` (stamped at the body's end), so the levers and their base differ only in requests in flight.
* **W's re-ask comes when frame 40 lands**, as the product's downloader does it (above); frames of the old fill that land
  after it count once, a second copy is dropped.
* **C1s seeks to `duration × 56 ⁄ 64`**: the MP4's manifest carries no time, its writer a constant 25 frames a second
  (`claude/h3-host-data:lab/host/h3-data/usb_cine-q8-g8.mp4.json`). Its `afterTheLoad` compares the net log's last byte
  with the page's seek stamp, two clocks as C1e's (H3-HOST-RUN-REVIEW m2).
* **Not exercised by Resource Timing**: whether Chromium records the aborted range GET; Sa's expected set names the file once,
  and the rest's GET to the same URL answers it.
* **Checked** (2026-12-10, Chromium 158.0.8127.88): Sa, Sb, K1, K4, Sf and g4 through the real page against a local HTTP/2
  server pacing each response at about 6.5 Mbit/s, synthetic frames of about 200 kB: none void, every frame on its hash; Sa's
  abort took effect (the server saw the range's stream closed at 1 622 016 B of 3 211 640, 16 384 B past what the page had
  read; the rest asked from byte 1 605 632, answered 206 with that `Content-Range`), no byte after it; K1, K4 and Sf held
  1, 4 and 16 requests. A function check: not HTTP/3, not the host, each response paced alone, so no number.
  **Not checked here**: W's `wAskFill` against a server and C1s's seek (no series server, nginx or Docker daemon in the
  build's container); the review or the run's first round is their first exercise.

**The TCP ways: the WebSocket and `fetch()` over HTTP/2** (protocol, TCP-WAYS-BUILD, 2026-12-10; *pre-registered before any
code of its cells, by the session that builds them and runs none of them (TCP-WAYS-RUN). Nothing here is measured; every
prediction is **theory**, every host estimate **derived**.*) The plan's item 2, with TRANSFER-ARMS-PLAN-REVIEW's m3. The
harness page, the fresh context a check, the ready transport before every clock but C0's, the delivery boundary, the content,
the void rules and the rule are §8.1's, unchanged; what follows adds two arms and one reading.

| arm | server | client | settings printed |
| --- | --- | --- | --- |
| **W**, **W′** | §8.1's | §8.1's | §8.1's |
| **WS** | the product's WebSocket as deployed: the server's `--websocket` listener behind nginx's TCP 443 (`deploy/nginx/websocket.conf`), the transport file's `ws_url` | the product's WebSocket client, `client/transport/ts/ws-session.ts` (m3), in the same harness page, read at the same boundary as W (`FrameResult.timing.lastChunkMs`); no decode, not `client/viewer/check.mjs` | the `ws_url` form used (the transport file's, or the server's own TCP listener where the file names none: then the row is not nginx's 443, said so) |
| **H2** (the plan's S-h2) | §8.1's S, the same nginx, over its `listen 4434 ssl; http2 on;` | `fetch()` in the same page, from a second Chromium launched with `--disable-quic` ("Disables the QUIC protocol.", `network_switch_list.h` at `141.0.7390.37`, **source**) and without §8.1's forcing flag | the browser's arguments; every request's `nextHopProtocol` |

Both TCP arms send with the host's kernel TCP, so the build prints the host's `tcp_congestion_control`,
`tcp_slow_start_after_idle`, `tcp_wmem` and `default_qdisc` beside §8.1's settings, and the runner's `tcp_rmem`.

**Cells**, §8.1's three shapes with the TCP arms, under their own names so §8.1's cells stay as they ran:

| cell | as §8.1's | arms | readings |
| --- | --- | --- | --- |
| **T0** | C0 (cold, frame 0 of `dbts_b1`, the dial inside the clock) | W, WS, H2 | C0 |
| **T1** | C1 (the ultrasound fill, then 1 s after its end the exact frame) | W, W′, WS, H2 | C1f, C1x |
| **T2** | C2 (frames 0-15 of `dbts_b1` as one fill, then 1 s after its end frame 40) and **5 s after that ask's end, frame 40 again** | W, W′, WS, H2 | C2r, C2r frame 0, C2a, **C2a5** |

**The 5 s ask, placed with its reason.** The plan asks at 1 s and at 5 s after the fill. A second fill for the 5 s ask would
add 17 × 4 × 34.3 MB, about 2.3 GB a run (**derived**), so it follows the 1 s ask on the same transport instead: the kernel's
restart halves the window once per RTO elapsed, down to the initial window (`tcp_cwnd_restart()`, quoted in
[`evidence/stacks.md`](evidence/stacks.md) §6.2), so after 5 s idle at an RTO of about 0.3-0.5 s (the relay's sockets read
406-454 ms; **theory** for this path) the TCP arms start from the initial window whatever the 1 s ask left; W keeps its
window through a silence (stacks.md §5.0). The same frame, 40, so C2a and C2a5 carry the same bytes; H2's second GET carries
its own `?check=` value, so Resource Timing reads each.

**Void rules, beside §8.1's.** An H2 check is void unless every request it expects has a `nextHopProtocol` of `h2` and,
after T0, on the page's connection (`connectEnd` = `connectStart`); a WS check is void when the dial fails, the socket closes
before the reading, or a frame is off its hash.

**Named, not removed.** WS's T1 exact frame asks on a second WebSocket, to `usb_cine`, dialled first and never used (a session
serves one series), as W's does; so C1x compares two never-used transports for WS, and a warm one for H2. WS's T2 frame 0
leaves a connection that carried only its upgrade; H2's, the page's connection (a few tens of kB, as §8.1's B1 names for S).
With `ws_url` through nginx's 443, W runs in the same deploy, `published` mode (`lab/host/deploy.sh`), so W's UDP 4433 is
published from Docker's bridge, not the host's network as in H3-HOST-RUN: the ratios are within a round, the deploy is named.

**The rule** is §8.1's: per round R = X ÷ W, the median of R − 1, its 95 % bootstrap interval (10 000 resamples, seed 1),
the floor m = 2 % or the A/A interval's larger end where larger, each run alone, a verdict held only if both runs give it.
The floors: C1f's from T1's W′ ÷ W; C2r frame 0's from its own; every other reading's from T2's C2r W′ ÷ W, as §8.1 does
for C0, C1x and C2a; C2a5's from T2's C2a W′ ÷ W where that is wider. Predictions, for WS and H2 alike unless named (RTT 117-178 ms and fills of 6.5-6.8 s
at about 41-42 Mbit/s, **measured** by H3-HOST-RUN, [`evidence/h3-fetch.md`](evidence/h3-fetch.md); the window at a fill's end
at least the path's product, about 0.6-0.9 MB, **derived**):

| reading | X ÷ W | predicted (theory) | why |
| --- | --- | --- | --- |
| T0 C0 | WS, H2 | ×0.9-1.1 | three round trips to the first byte in each (TCP, TLS 1.3, the upgrade or the GET; W's 3.03 to a ready session), then 2.1 MB from 10 segments (14.5 kB) against 12 000 B; the relay's TCP first frames tied W within one RTT (stacks.md §6.2) |
| T1 C1f | WS, H2 | ×0.75-1.05 | the 467 kB transfer nginx's HTTP/3 led by ×0.79-0.81, its cause untested (§8.1); a kernel TCP sender is unpaced unless the host's qdisc paces it (printed), so it may share nginx's lead; a tie if pacing is not the cause |
| T1 C1x | WS | ×0.9-1.1 | both ask on a never-used transport: 77.6 kB from 14.5 kB against 12 000 B, about three round trips each |
| T1 C1x | H2 | ×0.25-0.45 | H2 asks on the connection that carried C1f; after 1 s (two or three RTOs) a quarter or an eighth of its window is left, still above 77.6 kB: one round trip, as S's ×0.28 |
| T2 C2r | WS, H2 | ×0.95-1.10 | the cap binds both; TCP's loss recovery differs only under the host's burst drops ([`evidence/host-ceiling.md`](evidence/host-ceiling.md)) |
| T2 C2r frame 0 | WS | ×0.9-1.1 | a connection that carried only its upgrade: slow start from about the same window |
| T2 C2r frame 0 | H2 | ×0.80-1.00 | the page's connection, as S's frame 0 (×0.86, ×0.87, measured) |
| T2 C2a | WS, H2 | ×1.00-1.40 | W keeps its window (measured C2a 491-540 ms); TCP halves it two or three times in about 1.1 s idle (the server's last send is about half an RTT before the fill's end on the client), leaving a quarter or an eighth of at least the path's product, so 2.15 MB (about 1 485 segments) takes zero to two more round trips. The plan's ×0.95-1.05 is the relay's, whose window (about 1 600 segments, read by `ss -tin`) left a quarter above the frame's need |
| T2 C2a5 | WS, H2 | ×1.8-2.8 | TCP from the initial window: about seven round trips of slow start to reach the path's product and two more to finish, plus the ask's, about 1.0-1.5 s, against W's 1 RTT + 0.41 s at 41 Mbit/s, 0.53-0.59 s (**derived**); the plan's ×1.2-1.7 is the relay's, at 20-56 ms RTT, where each round trip costs less. If the host prints `tcp_slow_start_after_idle` 0, TCP keeps its window too and the prediction is a tie |

**What it decides.** T6 (`docs/lines/transport.md`): the WebSocket as the default, the fallback or a race. WS tying W on T0,
C1f and C2r in both runs says the fallback costs a viewer nothing on a fill on this path, and C2a and C2a5 then price its idle
restarts, the one cost theory names; WS worse on a fill says where UDP passes, WebTransport stays the default. H2 prices a fetch
design's own fallback beside it (§8.2's plan, item 2). Nothing is adopted: the transport's default is the owner's.

**Order and host.** Every cell every round, `lab/order.mjs`'s order over each cell's arms; 17 rounds a run (one warm-up), two
runs on two runners. A round is about 85 s (**derived**: T2's four fills of 34.3 MB at about 41 Mbit/s, 27 s, with each
check's 1 s and 5 s silences and two 2.1 MB asks, about 8 s more a check; T1's four, about 3 s each; eleven fresh contexts at
about 1 s), so a run is about 24 min, about an hour of the host with the redeploy to `published` and back; the host's egress
about 2.6 GB a run (17 × 4 × 34.3 MB plus 17 × 4 × 2 × 2.15 MB, **derived**), more than the plan's 15 min and 2.3 GB by W′ and
the 5 s ask. ask.json: `{"check": "h3", "cells": ["T0", "T1", "T2"], "rounds": 17}`.

**Never claimed**: as §8.1's list; a network that blocks UDP (both arms ran beside a working W); the race between the two
(T6's third option, not an arm); WebSocket over HTTP/2 or HTTP/3 (RFC 8441, 9220; Chromium's use unconfirmed, §8.2);
`WebSocketStream`; the host's kernel settings other than the printed ones.

**Built 2026-12-10** (TCP-WAYS-BUILD, `claude/tcp-ways`, from `claude/h3-ask-fill`, which carries `claude/h3-host-build`'s tree
and the arms plan, so the two first-group builds share one harness; nothing timed on the host). Where the build had to choose:

* **WS loads the product's `ws-session.ts` lazily** (`index.html`'s `client()`), so §8.1's cells and C3, C4, C1s load nothing
  new. `dist/ws-session.js` is not committed (`client/transport/ts/build.sh`); `check.sh` builds it on the runner
  (`build.sh --product`) when `ask.json` names a T cell, and the harness serves it to every page by Playwright's route, so the
  host's `h3.sh` needs no change. Without the file, a WS check is void (its import fails), never silently W.
* **WS dials the transport file's `ws_url`** (`deploy/README.md` §The WebSocket on 443); where the file names none, the
  client's own default, the server's TCP listener on W's port. The settings line says which (`wsUrl`), so a row not through
  nginx's 443 says so.
* **H2 runs in a second Chromium**, `--disable-quic` and no forcing flag; its page, its GETs and its T0 page are over TCP.
  Its checks reuse S's code (`sMp4`, `sRange`, the cold GET) with the expected protocol `h2` (`resourcesVoid`).
* **The 5 s ask** is frame 40 again, timed from the 1 s ask's last byte; H2's carries `?check=<id>-idle`, so Resource Timing
  reads it apart.
* **Printed**: the host's `tcp_congestion_control`, `tcp_slow_start_after_idle`, `tcp_wmem` and `default_qdisc` (`h3.py`'s
  settings, on the host); the runner's `tcp_rmem` and `rmem_max` (the harness's settings line). `H3_W`, the loopback's stand-in
  for the transport files, now holds each series' file (`{"<id>": {"wt_url", "ws_url"}}`), not its `wt_url` alone.
* **Tested**: `h3.test.mjs` (H2's protocol rule, the cells' arms and shapes) and `h3_read_test.py` (WS and H2 against W of the
  round on every reading, C2a5's wider floor, T1's own C1f floor), in the gate; 11 mutants killed
  (`claude/work-ledger:docs/queue/TCP-WAYS-BUILD/mutants.txt`); the gate's lab, budget and link steps pass, the whole gate not run here (no WASM toolchain).
* **Checked on loopback** (2026-12-10; Chromium 158.0.8127.88, Playwright 1.63.0; this tree's `series-server --websocket` on
  TCP and UDP 4433 over a synthetic 48-frame series, 150-244 kB a frame, random bytes; a Node HTTP/2 server standing in for
  S's TCP 4434; a self-signed certificate passed by its SPKI): T0 and T2, 3 rounds, 21 checks, none void, every frame on its
  hash, every H2 request on `h2`; with `ws_url` pointed at a closed port only WS failed ("the WebSocket dial failed"), so
  the arm dials it. W and WS ran through a scratch copy of `h3.mjs` whose main-browser pages Playwright served, as C0's are,
  since no HTTP/3 server could run here; H2 through the harness unchanged. A function check: loopback numbers are no
  reading. **Not checked here**: T1 (no MP4 for the synthetic series), nginx's 443 tunnel and nginx's HTTP/2, the runners'
  Chromium 141; the run's first round is their first exercise.

How TCP-WAYS-RUN runs it: HOST-LOCK; the deploy moved to `published` mode (`lab/host/deploy.sh <commit> published`, the
commit deployed, named) and back to `host` mode at the end; a job `h3.sh <seconds> dbts_b1 usb_cine-q8-g8 usb_cine` at
`claude/h3-host-data`'s tip with this build merged; at once `ask.json` `{"check": "h3", "cells": ["T0", "T1", "T2"],
"rounds": 17}` on `claude/net-check`; twice, on two runners; `read.sh` each run into its own file; `h3_read.py RUN1 RUN2`.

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
