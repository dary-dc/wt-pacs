# What is a short drop, how common is it, and what does each browser do with one?

*2026-12-23. Asked by the owner (2026-12-23): "what is a drop, how does it happen, is it common, and what do other
browsers do?" This page pre-registered its run 2026-12-23, before the first counted run, by the session that runs it
(the queue's rule: the page pushed first, its commit cited in the result). Labels: **source** (a paper, a standard or
pinned code, quoted verbatim, fetched 2026-12-23), **measured** (a row saw it, the rows named), **derived** (a step
written out from those), **theory** (follows from sources, not checked). It extends the Safari cell of
[`apple-network-change.md`](apple-network-change.md) §2 to Chrome and Firefox, and repeats none of it.*

## 1. The kinds of drop, and how often each is reported

Three kinds, by what the reader's device keeps:

| kind | what happens | what the browser's socket sees (*theory*) |
| --- | --- | --- |
| **packets lost, address kept** | a weak signal, a lift, a crowded cell, a stalled radio bearer: the interface and its address stay, packets stop | nothing: no send fails; only silence and the transport's own timers |
| **address lost, the same back** | Wi-Fi drops and re-joins the same network, a cellular data session torn down and set up again | a send fails while the address is gone; the same 4-tuple works again once it is back |
| **a new address** | another network, another access point on another subnet, Wi-Fi to mobile | the old 4-tuple is dead for good; only a move or a re-dial gets through (network-change.md) |

**How often, and how long (*source*).**

* *Mobile, 70 million Android phones, Jan.–Aug. 2020* (Li et al., "A Nationwide Study on Cellular Reliability:
  Measurement, Analysis, and Enhancements", SIGCOMM '21, <https://tianyin.github.io/pub/cellular_reliability.pdf>):
  "on different models of phones the prevalence varies from 0.15% to 45% and averages at 23%. More notably, as many as 33
  cellular failures occur to a phone on average during our 8-month measurement"; "the average duration of cellular
  failures is as long as 188 seconds (= 3.1 minutes). … the duration distribution is highly skewed—while 70.8% cellular
  failures last for less than 30 seconds, the maximum duration can reach 91,770 seconds (= 25.5 hours)". Its kinds include
  Android's own packets-lost detector: "when there have been over 10 outbound TCP segments but not a single inbound TCP
  segment during the last minute … a Data_Stall failure is reported", and "most (94%) failure duration is owing to
  Data_Stall failures". So on mobile the packets-lost kind is the bulk of the time lost, and Android's own detector cannot
  see one shorter than a minute.
* *Wi-Fi between access points* (Mishra, Shin, Arbaugh, "An Empirical Analysis of the IEEE 802.11 MAC Layer Handoff
  Process", 2003, <https://cs.uwaterloo.ca/~brecht/courses/856/readings/handoff/empirical-analysis-of-handoff.pdf>):
  "the latency is significant enough to affect the quality of service for many applications"; "There are large
  variations in the handoff latency … from one handoff to another within the same configuration". A roam to an access
  point of the same network keeps the address: the packets-lost kind, for the length of the handoff.
* *Wi-Fi by signal* (the LiveLab traces, <https://arxiv.org/pdf/1012.3071>): "We define a Wi-Fi connection as disconnected if all
  ping tests over a period of 5 seconds are lost, regardless of the reported signal strength … Wi-Fi starts to become unreliable starting
  at approximately -82 dBm on iPhone 3GS"; "Using 1120 hours of interactive usage traces with WiFi enabled, for web usage,
  the users were expected to experience 213 disruptions" (a model over the traces, not counted drops).
* *The transport's own bound* (RFC 9000 §10.1): "the connection is silently closed and its state is discarded when it
  remains idle for longer than the minimum of the max_idle_timeout value advertised by both endpoints". A drop shorter than
  that, with nothing sent into it, needs nothing from either end.

**Not known.** No source here splits Wi-Fi drops by kind (address kept against lost), or gives how often a reader's
phone loses its address and gets the same one back; the cellular study's numbers are one vendor's Android phones in one
country in 2020; none is about a browser. A drop's length below 5 s (Wi-Fi) or a minute (Android's stall) is below what
these detectors report.

**What our visit reports could count, with no new field.** A report holds the reader's steps (`[atMs, frame, waitMs]`)
and its errors by kind (`client/viewer/telemetry.js`, `reportOf`). A drop the reader paid for shows as a step whose wait
is a re-dial's or a frame timeout's long, so the count of steps waiting over a bound (say 3 s, the client's `stallMs`) is
the one count the reports give today; it does not separate a drop from a slow server or tell the kinds apart (*theory*).
A re-dial itself is not in the report; the server's log has each session's end (`timed out` against `closed by peer`),
which counts sessions left behind by a drop on the server's side.

## 2. By a run: Safari, Chrome and Firefox on macOS runners across a short drop

### What the engines' sources predict (*source* quoted, the step to each prediction *theory*)

Pinned: Chromium `377fd6196474e78398ebbc2d1985a116ecf8d55d`, QUICHE `75bf985b3ffda84c45c55404beea3616b07d27be`,
Firefox `df822cb60455a413cd43656a042d6e27d1c55bf0`, neqo `08a0013113246cc5634e90079b462544e4bc70f5` (each the
default branch's tip, 2026-12-23; a runner's browser is a release, older).

* **Chrome's WebTransport is not pooled and does not migrate.** `net/quic/dedicated_web_transport_http3_client.cc` makes
  its own connection with `new QuicChromiumPacketWriter(socket_.get(), task_runner_)` and sets no delegate on it;
  `quic_chromium_packet_writer.cc`: "If write error, then call delegate's HandleWriteError, which may be able to migrate
  and rewrite packet on a new socket" runs only `if (rv < 0 && rv != ERR_IO_PENDING && delegate_ != nullptr)`, else
  `status = quic::WRITE_STATUS_ERROR`; QUICHE `QuicConnection::OnWriteError`: "We can't send an error as the socket is
  presumably borked. … CloseConnection(QUIC_PACKET_WRITE_ERROR, error_details, ConnectionCloseBehavior::SILENT_CLOSE)".
  So a send that fails ends the session at once, with nothing told to the server.
* **Chrome sends a keep-alive while a stream is open.** `CreateConnection`: `connection->set_keep_alive_ping_timeout(…
  ping_timeout …)`, `quic_context.h`: "the keep-alive ping timeout used while a session has open streams",
  `ping_timeout = base::Seconds(quic::kPingTimeoutSecs)`, `kPingTimeoutSecs = 15`. WebTransport's CONNECT stream stays
  open, so a quiet session sends a PING 15 s after its last packet.
* **Chrome's HTTP/3 pool on a desktop does nothing on an address change by default.** `QuicSessionPool::OnIPAddressChanged`
  closes or drains sessions only `if (params_.close_sessions_on_ip_change)` / `else if
  (params_.goaway_sessions_on_ip_change)`, both `= false` in `quic_context.h`; migration
  (`kMigrateSessionsOnNetworkChangeV2`) is `FEATURE_ENABLED_BY_DEFAULT` on Android only, `FEATURE_DISABLED_BY_DEFAULT`
  elsewhere. So `fetch`'s HTTP/3 connection meets a removed address only at a send, and ends there as the WebTransport
  one does; an idle pooled connection has no open stream and sends no PING.
* **Firefox on macOS hears of no change from a loopback alias.** `netwerk/system/mac/nsNetworkLinkService.mm` watches
  the keys "State:/Network/Service/[^/]+/IPv4" (and IPv6, DNS) and the reachability of the default route; an alias on
  `lo0` is no network service (*theory*). Its sockets learn at a send: `Http3Session::ProcessOutput` sets
  `self->mSocketError = rv` on any send error but `NS_ERROR_OUT_OF_MEMORY` ("On macOS/BSD, ENOBUFS means the NIC transmit
  queue is momentarily full"), "because we will close the connection". WebTransport and `fetch` share that session.
* **Firefox sends a keep-alive while a stream is kept alive.** neqo `connection.rs`: a new request or session stream gets
  `conn.stream_keep_alive(id, true)`; `idle.rs`: `self.start(now) + max(self.timeout / 2, pto)`; Firefox's
  `network.http.http3.idle_timeout` is `30`. So a quiet WebTransport session sends a PING 15 s after its last packet; an
  idle `fetch` connection with no request open sends none.
* **Safari**: apple-network-change.md §1 and §2 (measured): its WebTransport ends at the first send into a removed
  address and rides 20 s with nothing sent; its WebSocket rides 3 s.
* **TCP (every WebSocket, and `fetch` where it is not HTTP/3)** is the kernel's, the same for all three browsers on one
  runner: Safari's WebSocket rows are the prediction for the other two (*theory*).

### Protocol

**Decides.** (a) Whether "a session ends at a send into a short drop" is Safari's alone or every browser's, and so
whether the product's handling of a drop can be one rule on the web; (b) whether a drop that keeps the address (the
bulk of mobile's lost time, §1) costs a re-dial at all; (c) part 3's question, whether the client should hold its asks
until the network is back.

**Outcomes and what each leads to.**

* All three end WebTransport at a send into a removed address and keep it when nothing is sent: one rule on the web; a
  short address loss costs a re-dial exactly when the reader asks into it; holding asks is worth weighing (§3).
* Chrome or Firefox ride a removed address through a send: the ending is Safari's (Network.framework's), and the
  product's re-dial need only be quick on Safari.
* Any browser ends a session in a dropped cut (address kept): a packets-lost drop of 3 s costs a re-dial there, and the
  product's 3 s `stallMs` is not the only clock to fear.
* A quiet 20 s removed cut ends Chrome's and Firefox's WebTransport at about 15 s (their keep-alive) and not Safari's:
  "nothing sent" is not "nothing sent by the browser", and a held ask does not save a session past 15 s there.

**Cells.** `cut`: `none` (the control), `removed-3s` and `removed-20s` (the session's `lo0` alias removed, then restored,
as apple-network-change.md's `blip` and `lost`), `dropped-3s` (the address kept, every packet to or from ports 4433 and
4434 on `lo0` dropped by `pf`, `lab/short-drops/drop.conf`, the states flushed at each change). `arm`: `wt` (the
product's WebTransport client), `ws` (its WebSocket client), `h3` (`fetch` of the same frames from a stock HTTP/3 server,
Caddy, on port 4434: each ask its own request, the browser's pooled connection under it; `nextHopProtocol` and the
connect time recorded per ask). Mode: **asking** (the page asks every 500 ms from the cut, as apple-network-change.md's
cell) and **quiet** (nothing from the cut until 1 s after the restore; no `none` cut). Three rounds a cell an arm: 36
asking and 27 quiet rounds a browser a runner, each mode in an order shuffled with seed 1223. Browsers: Safari, Chrome
(`--origin-to-force-quic-on`, the leaf's SPKI trusted by flag), Firefox (`security.enterprise_roots.enabled`, HTTP/3
mapped to port 4434 by `network.http.http3.alt-svc-mapping-for-testing`), each by its WebDriver, as a job of its own on
`macos-15` and `macos-26` (`.github/workflows/short-drops.yml`). A round is apple-network-change.md §2's, but that an
`h3` ask that fails tries once more as soon as the path is back (it has no close to wait for).

**Reads.** Per round: the session `closed` (and when, from the cut), each ask's outcome and time, and the next frame's
wait after the restore (from `restoredAt`). Times are the host's one wall clock. Behaviour only: no time from a runner is
a phone's.

**Predictions (*theory*, from the sources above).**

* P1 (`none`): every round serves 3 frames after the cut, every browser and arm; a miss voids that job's other cells.
* P2 (`removed-*`, asking, `wt`): all three browsers close the session within 0.3 s of the cut (the page's first send),
  never served again.
* P3 (`removed-3s`, quiet, `wt`): the same session serves the first ask after the restore, all three.
* P4 (`removed-20s`, quiet, `wt`): Chrome and Firefox close the session 14–17 s after the cut (their keep-alive meeting
  the removed address); Safari keeps it (its quiet cell, 12 of 12).
* P5 (`dropped-3s`, `wt`, both modes): no browser closes the session; the ask pending across the drop is served within
  3 s of the restore (a retransmission timer's backoff).
* P6 (`ws`): every browser as Safari's rows: rides `removed-3s` and `dropped-3s`, served within 3 s of the restore;
  `removed-20s` asking ends in the client's 15 s frame timeout.
* P7 (`h3`, Chrome and Firefox): asking into a removed address fails that `fetch` within 0.3 s; the ask after the restore
  is served on a new connection (connect time above 0). Quiet: served on the old connection (connect time 0), 3 s and
  20 s. `dropped-3s`: served after the restore, no failure. Safari: whether it uses HTTP/3 for this origin at all is read
  from `nextHopProtocol`; on HTTP/3, as Chrome; on HTTP/2, as P6.

**Refutes.** A Chrome or Firefox `wt` session served after an asking `removed-*` cut refutes P2 for that browser; a
`closed` in any `dropped-3s` round refutes P5; a quiet `removed-20s` Chrome or Firefox session alive after the restore
refutes P4 (its keep-alive did not fail, or did not fire).

### Runs

**Setup** (not counted; the control cut only, one round an arm): run 51255107350 at `f91cccf2e`. Chrome 159.0.8154.59 and
Safari 27.2 served every ask on both runners; Chrome's `h3` asks went over `h3`, **Safari's over `h2`** (`nextHopProtocol`,
6 of 6 a runner): Safari did not take the Alt-Svc for this origin, so its `h3` arm is `fetch` over HTTP/2 and reads as P6,
not P7. Firefox 162.0 armed but never saw the cut: the driver's script set the page's global and the page did not see it;
the rig now passes the cut through the root element's data attributes, every browser alike. The `pf` filter checked in
`where.txt`: a request during it timed out with the address present, one after it served. A second setup run
(51256934065, `1d4d978cd`): every browser served every control ask on both runners, Firefox's `h3` over `h3`.

**Counted**: the workflow's run line set to the full protocol at the commit after `1d4d978cd`; this page and its
predictions unchanged since `f91cccf2e` but for this section.

## 3. Should the client hold its asks while the network is away?

*(Answered from §2's rows.)*

## Fixtures and limits

GitHub-hosted macOS runners (loopback, both ends on one host, one address removed from an interface that stays up, or a
`pf` filter); the browsers each image ships; frames of 128 KiB, 40 a series; three rounds a cell. Not a real radio, not
an interface going down, not a new address, not iOS or Android, not a drop the browser is told of by the system. The
HTTP/3 arm is a stock server, not the product.
