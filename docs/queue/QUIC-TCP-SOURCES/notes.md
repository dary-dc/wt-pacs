# QUIC against TCP for our series: what the sources say

*Row QUIC-TCP-SOURCES, `docs/queue-2026-11-30.md`. Research only: nothing built, nothing timed. Every quote is the
source's text, fetched 2026-12-02 (UTC) with its URL; a number is labelled **source** (quoted), **measured here** (this
repository's own runs, with the document and commit), **derived** (arithmetic on those) or **theory**. Code read at
`claude/eval-release` `014822c5e`.*

**The owner's hypothesis**, as the brief states it: "on a stable link with little loss, a TCP-based WebSocket could even
beat QUIC/WebTransport, because QUIC costs CPU on server and client from its user-space implementation, while TCP
benefits from OS optimizations and possibly hardware offloads; also WebTransport cannot yet fully use QUIC in major
browsers".

**What we already had, so nothing is searched twice.** `docs/ingest/link.md` (row 154 LINKTCP, 2026-10-11: QUIC's CPU
per byte against TCP for the upload link), `docs/native/quic.md` (rows 124, 135: fifteen QUIC stacks, receive CPU per
MB measured), `docs/rig-limits.md` §1 (Chromium's receive cost, measured), `docs/ARCHITECTURE.md` §Session survival and
§Resumption and 0-RTT (migration and 0-RTT in Chrome's WebTransport, read from source and measured), and
`docs/transport/transport-conclusions.md` §5 *The ask's loss sensitivity, QUIC against kernel TCP* (row ASKL: our
WebSocket fallback against QUIC under loss, measured). This file quotes the primary sources afresh and reads the
hypothesis against those results.

## The answer on one screen

| part | the claim it tests | verdict | why, in one line |
| --- | --- | --- | --- |
| 1 CPU and throughput | user-space QUIC costs more CPU; TCP has kernel and card offloads | **partly** | CPU ~2× TCP's per byte (source, and measured here); throughput ties below ~500-600 Mbit/s, QUIC up to 45 % slower at 1 Gbit/s (source) |
| 2 Head-of-line blocking | — (QUIC's usual advantage) | **supported** (no QUIC edge for us) | our frames share one stream, so a loss blocks them on QUIC as on TCP; measured here as a tie at 1 % loss |
| 3 Setup round trips | — (QUIC's usual advantage) | **not supported** | WebTransport is ready in ~2.1 round trips (measured), a WebSocket in 3 (derived); 0-RTT is unavailable to both |
| 4 WebTransport in browsers | browsers cannot fully use QUIC | **partly** | all three ship it on real QUIC; the page gets no 0-RTT, migration or pooling, and the controller hint is off by default in Chrome |
| 5 Migration | — (QUIC's usual advantage on phones) | **supported** (no QUIC edge for us) | Chrome's WebTransport has no migration code (source); a handover ends the session on either carrier |
| 6 WebSocket's costs, UDP | — | **partly** | masking and framing cost our frames nothing; UDP is blocked on 3-5 % of networks (2016 studies): a fallback reason, not a speed one |

**Overall: plausible, unmeasured, and only on fast links.** On a stable, low-loss link QUIC's two usual advantages (no
head-of-line blocking across streams, migration) are ones our page does not use, its handshake advantage is one round
trip a session, and its CPU cost is real. So a WebSocket could match WebTransport on such a link, and beat it only
where the browser's QUIC receive path binds: above ~500 Mbit/s on desktops in the published tests, at an unknown rate
on a phone (ours received at least ~490 Mbit/s over QUIC). Under loss the two carriers tied in our one measurement
with the same controller. **The comparison that would decide it** (proposed, not queued, the predictions first): one
series filled over `?client=ws` and over WebTransport, interleaved, the same congestion controller on both (Cubic;
then BBR), on a clean link at 100, 300 and 600 Mbit/s and on the phone over the home Wi-Fi; measured fill time, first
picture, and the client's and server's CPU per MB. Predicted: a tie at 100 and 300 Mbit/s, WebTransport faster to the
first picture by one round trip, the WebSocket ahead at 600 Mbit/s only where the browser's network thread is at a
full core.

---

## Part 1. CPU and throughput: QUIC in user space against TCP in the kernel

**In plain words.** Sending or receiving a byte costs the processor work: copying, encrypting, building and reading
packets, acknowledging them. For TCP that work has had decades of kernel tuning, and much of it is handed to the
network card: the sender gives the card one large chunk and the card cuts it into packets (TSO), the receiver's kernel
glues arriving packets back into large chunks (GRO), the card checks checksums, and TLS encryption can run in the
kernel or even on the card (kTLS). QUIC runs inside the application, over UDP, and encrypts each packet itself;
UDP had none of those batching tricks until 2018, and they are still optional. So QUIC costs more processor per byte:
about twice TCP's at Google after much work, and on a fast link a browser's QUIC receiver can run out of processor
before the link runs out of bandwidth. **Below a few hundred megabits a second the published throughputs tie**; the
gap opens above ~500 Mbit/s.

**The sources.** The kernel's offloads (docs.kernel.org):

> "TCP segmentation allows a device to segment a single frame into multiple frames with a data payload size specified
> in skb_shinfo() ->gso_size."

> "Generic receive offload is the complement to GSO."

— https://docs.kernel.org/networking/segmentation-offloads.html, accessed 2026-12-02

> "Software crypto mode ( TLS_SW ) - CPU handles the cryptography."

> "Packet-based NIC offload mode ( TLS_HW ) - the NIC handles crypto on a packet by packet basis, provided the packets
> arrive in order."

— https://docs.kernel.org/networking/tls-offload.html, accessed 2026-12-02

UDP's batching, added in 2018 (the patch cover letters, as LWN and the netdev archive carry them):

> "A process can concatenate and submit multiple datagrams to the same destination in one send call by setting socket
> option SOL_UDP/UDP_SEGMENT with the segment size"

> "udp 876 MB/s 14873 msg/s 624666 calls/s 11,205,777,429 cycles udp gso 2139 MB/s 36282 msg/s 36282 calls/s
> 11,204,374,561 cycles"

— https://lwn.net/Articles/752184/, accessed 2026-12-02

> "Initial benchmark numbers: Before: udp rx: 1079 MB/s 769065 calls/s After: udp rx: 1466 MB/s 24877 calls/s"

— https://lists.openwall.net/netdev/2018/11/07/90, accessed 2026-12-02

> "But while a lot of work has gone into optimizing TCP implementations as much as possible over the years, including
> building offloading capabilities in both software (like in operating systems) and hardware (like in network
> interfaces), UDP hasn't received quite as much attention as TCP"

— https://blog.cloudflare.com/accelerating-udp-packet-transmission-for-quic/, accessed 2026-12-02

Google's deployment, Langley et al., SIGCOMM 2017, §6.7 (the authors' copy):

> "we found that QUIC’s server CPU-utilization was about 3.5 times higher than TLS/TCP. The three major sources of
> QUIC’s CPU cost were: cryptography, sending and receiving of UDP packets, and maintaining internal QUIC state."

> "With these optimizations, we decreased the CPU cost of serving web traffic over QUIC to approximately twice that of
> TLS/TCP"

> "benefits are greater in networks and regions that have higher average RTT and higher network loss."

— https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/46403.pdf, accessed 2026-12-02

Zhang et al., "QUIC is not Quick Enough over Fast Internet", WWW 2024 (two hosts on 1 Gbit/s Ethernet, two hops):

> "We find that over fast Internet, the UDP+QUIC+HTTP/3 stack suffers a data rate reduction of up to 45.2% compared to
> the TCP+TLS+HTTP/2 counterpart. Moreover, the performance gap between QUIC and HTTP/2 grows as the underlying
> bandwidth increases. We observe this issue on lightweight data transfer clients and major web browsers (Chrome, Edge,
> Firefox, Opera)"

> "we identify the root cause to be high receiver-side processing overhead, in particular, excessive data packets and
> QUIC's user-space ACKs."

— https://arxiv.org/abs/2310.09423, accessed 2026-12-02

> "When the bandwidth reaches 1 Gbps, QUIC becomes 45.2% slower than HTTP/2."

> "This is because none of the QUIC implementations we examine uses UDP generic receive offload (GRO)"

— https://arxiv.org/html/2310.09423, accessed 2026-12-02

> "The results show that QUIC and HTTP/2 exhibit similar performance when the network bandwidth is relatively low
> (below"

[~600 Mbps, for their lightweight clients], and in the browser test:

> "on Chrome, QUIC begins to fall behind when the bandwidth exceeds"

[~500 Mbps] — https://arxiv.org/html/2310.09423, accessed 2026-12-02 (the bracketed numbers are the page's own, whose
HTML renders the tilde as `∼ \sim`, so they are given outside the quotes).

QUIC in the kernel, not yet in Linux. The series' v11 cover letter (24 March 2026), iperf on a 100G card, QUIC then
kTLS, at MTU 1500 and 65 536 B writes:

> "mtu:1500 2.27 | 3.26 3.02 | 6.97 3.36 | 9.74 3.48 | 10.8"

> "This implementation is organized into five parts and submitted across two patchsets for review. This patchset
> includes Parts 1–2, while Parts 3–5 will be submitted in a subsequent patchset."

— https://lwn.net/Articles/1064665/, accessed 2026-12-02 (no `quic` entry in `net/Makefile` of mainline at 7.4-rc5,
https://raw.githubusercontent.com/torvalds/linux/master/net/Makefile, accessed 2026-12-02; lore.kernel.org refused the
fetch, so the v12 posting and net-next were not read)

> "The kernel mode version, msquic.sys, ships in Windows (Server 2022 and Windows 11)."

— https://github.com/microsoft/msquic/blob/main/docs/FAQ.md, accessed 2026-12-02

**What we measured.** *Measured here*, on the cloud rig (desktop-class CPU, loopback or the relay; no phone):

* The browser's receive side is the cost: Chromium's network-service IO thread spends **~9.8 ms of CPU per MB**
  received, "one datagram per system call, no GRO", which "caps a fill near 100 MB/s on this box whatever the server
  does" (`docs/rig-limits.md` §1, 2026-09-11; 6.6 ms per MB on another CPU).
* Client CPU per MB on loopback (`docs/native/quic.md` §6 N1, row 135): quinn with GRO **2.05-2.16**, without
  **3.07-3.14**, Chromium 141 **6.4-12.4** whole, **4.0-4.3** for its network service alone. The server spent
  **2.3-2.6 ms per MB** sending to Chromium against 1.3-1.5 to quinn with GRO.
* Our server already batches: quinn sends with UDP GSO, capped at 24 segments in the default build (row 192), which cut
  server CPU per MB to ×0.791-0.864 (`docs/transport/transport-conclusions.md` §4, row FASTCLOCK).
* Never measured here: kernel TCP's receive cost in the same browser, and a fill over our WebSocket at a fast clean
  rate against QUIC.

**Derived, for the owner's links.** At the round's ~600 Mbit/s home Wi-Fi (75 MB/s), Chromium at the rig's 9.8 ms per
MB would spend ~0.74 of a core on receive alone; a phone's core is slower, so its ceiling is lower (no phone
receive cost is measured). The phone's exact fill of `dbts_b1` (107 MB in 1.74 s, `phone-decode-route.md` §3 on
`claude/reviews-2026-11-28`) moved ≥ ~61 MB/s (~490 Mbit/s) through Chrome's QUIC on that phone, so its receive path
reaches at least that. On 5G and LTE at the 27-103 Mbit/s our link docs carry (`docs/transport/link-conditions.md`),
receive costs ~3-13 % of a desktop core at the rig's 9.8 ms per MB: CPU does not bind there.

**What it means for the hypothesis.** The CPU half is right: QUIC costs more processor per byte than kernel TCP, on
both ends, by about 2× at best at Google's scale and 2-3× in today's kernel QUIC. Whether that makes a WebSocket
*faster* depends on which side binds. On the server, it means fewer sessions per core, not a slower session at our
rates (2.6-4.0 % of a core a fill at 103 Mbit/s, `link-conditions.md`). On the client, it binds only where the link is
faster than the browser's QUIC receive path: the published crossover is ~500-600 Mbit/s on desktops (Zhang et al.), our
own phone moved ~490 Mbit/s, so a fast Wi-Fi link to a phone is the one place the hypothesis could hold, and 5G
mmWave the other. Battery is the same CPU, on the phone: unmeasured.

**Verdict, part 1: partly supported.** CPU per byte: supported (sources, and our measurements). Throughput: supported
only above ~500 Mbit/s on desktops; on a phone the crossover is unknown and could be lower. Not measured anywhere:
WebSocket against WebTransport in one browser on one link.

---

## Part 2. Head-of-line blocking

**In plain words.** A reliable transport hands bytes over in order. When one packet is lost, every byte after it
waits for the retransmission, even if it has already arrived: that wait is head-of-line (HOL) blocking. TCP has one
byte sequence per connection, so one loss holds everything. QUIC has many streams in one connection; a loss holds only
the streams whose bytes were in the lost packet. **But inside one QUIC stream the rule is TCP's**: the stream is an
ordered byte sequence, so a loss holds every later byte of that stream. Our server sends every frame of a session on
**one shared stream** (`docs/adr/stream-shape.md`), so for the frames QUIC's advantage is not used: a loss holds every
frame behind it, exactly as on a TCP WebSocket.

**The sources.**

RFC 9000 §13 (Packetization and Reliability) states the benefit and its limit:

> "One of the benefits of QUIC is avoidance of head-of-line blocking across multiple streams. When a packet loss
> occurs, only streams with data in that packet are blocked waiting for a retransmission to be received, while other
> streams can continue making progress. Note that when data from multiple streams is included in a single QUIC
> packet, loss of that packet blocks all those streams from making progress."

— https://www.rfc-editor.org/rfc/rfc9000.txt, accessed 2026-12-02

RFC 9000 §2 and §2.2: a stream is ordered, and the receiver must buffer what arrives out of order:

> "Streams in QUIC provide a lightweight, ordered byte-stream abstraction to an application."

> "Endpoints MUST be able to deliver stream data to an application as an ordered byte stream. Delivering an ordered
> byte stream requires that an endpoint buffer any data that is received out of order, up to the advertised flow
> control limit."

— https://www.rfc-editor.org/rfc/rfc9000.txt, accessed 2026-12-02

RFC 9308 §4 (Applicability of QUIC) gives the design rule that follows:

> "A single stream provides ordering. If the application requires certain data to be received in order, that data
> should be sent on the same stream. There is no guarantee of transmission, reception, or delivery order across
> streams."

> "Multiple streams provide concurrency. Data that can be processed independently, and therefore would suffer from
> head-of-line blocking if forced to be received in order, should be transmitted over separate streams."

— https://www.rfc-editor.org/rfc/rfc9308.txt, accessed 2026-12-02

Where QUIC's loss recovery still differs from TCP's on one stream, RFC 9002 §4 (QUIC Loss Detection and Congestion
Control):

> "QUIC separates transmission order from delivery order: packet numbers indicate transmission order, and delivery
> order is determined by the stream offsets in STREAM frames."

> "QUIC supports many ACK ranges, as opposed to TCP's three SACK ranges. In high-loss environments, this speeds
> recovery, reduces spurious retransmits, and ensures forward progress without relying on timeouts."

— https://www.rfc-editor.org/rfc/rfc9002.txt, accessed 2026-12-02

**What we measured.** *Measured here*, `docs/transport/transport-conclusions.md` §5 *The ask's loss sensitivity, QUIC
against kernel TCP* (row ASKL, 2026-10-02, `6c681d1`; headless Chromium, the packet-layer relay at 80 ms with a 24 /
12 Mbit step trace and Gilbert–Elliott loss, 256 000 B asks, 9 rounds): with the same congestion controller, an ask's
median grew alike on both carriers, Cubic +339 ms (QUIC) against +354 ms (kernel TCP) a percent of loss, BBR +1
against +18; and "During a 40-frame fill at 1 % the fallback's head-of-line cost ties QUIC's shared stream (frame gap
p99 1 522 against 1 368 ms, 9 rounds)". The same section retracts a first campaign that read QUIC 20× steeper: its
WebSocket arm ran a different controller, "so it compared controllers, not transports". Why we stay on one stream
(per-frame streams lost 5.76× at 250 KB on a real path, from quinn's retransmit order) is `docs/adr/stream-shape.md`.

**What it means for the hypothesis** (theory, with the measurement above). On our wire shape QUIC buys no HOL
advantage for the frames: both carriers block the frames behind a loss. QUIC keeps two smaller differences: the
client's asks and the control messages travel on their own streams (a downstream loss does not hold them; on a
WebSocket the asks go upstream on the same TCP connection, whose other direction a downstream loss does not hold
either, so this is close to a tie in theory), and QUIC's loss recovery has RFC 9002's unambiguous packet numbers and
more ACK ranges, which matter at high loss, not on a stable link. **A comparison of the two carriers must run the
same congestion controller on both**, or it measures the controllers (our own retraction above). Our QUIC default is
`cubic-restart` in quinn; the WebSocket uses the server host's kernel controller (Linux defaults to Cubic) unless set.

**Verdict, part 2: supported** for our shape. On a low-loss link HOL blocking does not separate the two carriers, and
under loss our one shared stream gives up QUIC's stream independence; measured here as a tie at 1 % loss.

---

## Part 3. Setup round trips

**In plain words.** Before the first frame moves, both carriers spend round trips agreeing to talk. A TCP WebSocket
over TLS 1.3 spends one for TCP's handshake, one for TLS, and one for the HTTP Upgrade that turns the connection into
a WebSocket: three. WebTransport spends one for QUIC's handshake (TLS is inside it), then one for the HTTP/3 CONNECT
that opens the session: about two. "0-RTT" lets a client that talked to the server before send its request in its
very first packet, saving one more, but it needs a remembered ticket, and Chrome does not keep one for WebTransport.

**The sources.**

TCP's handshake, RFC 9293 §3.4.1:

> "Because steps 2 and 3 can be combined in a single message this is called the three-way (or three message)
> handshake (3WHS)."

— https://www.rfc-editor.org/rfc/rfc9293.txt, accessed 2026-12-02

TLS 1.3, RFC 8446 §1.2 and §2.3:

> "A zero round-trip time (0-RTT) mode was added, saving a round trip at connection setup for some application data,
> at the cost of certain security properties."

> "When clients and servers share a PSK (either obtained externally or via a previous handshake), TLS 1.3 allows
> clients to send data on the first flight ("early data")."

> "IMPORTANT NOTE: The security properties for 0-RTT data are weaker than those for other kinds of TLS data."

— https://www.rfc-editor.org/rfc/rfc8446.txt, accessed 2026-12-02

QUIC, RFC 9000 §1 and §5: the TLS handshake is folded into QUIC's, and 0-RTT needs earlier contact:

> "The QUIC handshake combines negotiation of cryptographic and transport parameters. QUIC integrates the TLS handshake
> [TLS13], although using a customized framing for protecting packets."

> "The handshake is structured to permit the exchange of application data as soon as possible. This includes an
> option for clients to send data immediately (0-RTT), which requires some form of prior communication or
> configuration to enable."

> "0-RTT allows application data to be sent by a client before receiving a response from the server. However, 0-RTT
> provides no protection against replay attacks; see Section 9.2 of [QUIC-TLS]."

— https://www.rfc-editor.org/rfc/rfc9000.txt, accessed 2026-12-02

The WebSocket's own handshake, RFC 6455 §1.2, comes after TCP and TLS:

> "Once the client and server have both sent their handshakes, and if the handshake was successful, then the data
> transfer part starts."

— https://www.rfc-editor.org/rfc/rfc6455.txt, accessed 2026-12-02

**What we measured.** *Measured here*, `docs/ARCHITECTURE.md` §Other clients: our server's session is ready in **2.12
round trips** for the native client with the server's early-SETTINGS lever (3.18 without), at 40 ms. *Measured here*,
§Resumption and 0-RTT there: "Chrome never offers a PSK on a WebTransport dial: none of 216 dials in Chromium 141";
the server resumes TLS but sends no early data, so **every WebTransport dial from Chrome is a full one**.

**Derived.** Our WebSocket is HTTP/1.1 over rustls (`docs/WIRE.md` §The WebSocket mapping: "ALPN `http/1.1`"), so a
cold dial is 1 (TCP) + 1 (TLS 1.3) + 1 (Upgrade) = **3 round trips** before the first frame can be asked, against
WebTransport's measured ~2.1: about one round trip more, 40-80 ms on a 40-80 ms link, paid once a session (and again
on every reconnect). TLS 1.3 resumption does not remove a round trip (the PSK replaces the certificate, not a flight);
TLS early data over TCP would, and Chrome's support for it on a WebSocket was not read (**unknown**). Whether Chrome's
WebTransport could ever send 0-RTT: part 4.

**Verdict, part 3: not supported** in the direction of the hypothesis. On setup QUIC wins by about one round trip a
dial; on a long fill it is noise, on the first picture and on every reconnect it is not.

---

## Part 6. WebSocket's own costs, and UDP on the way

**In plain words.** A WebSocket client must scramble ("mask") every byte it sends with a random key, so that a confused
proxy cannot be tricked into caching it. The server must *not* mask what it sends. Our frames travel server to client,
so masking touches only the client's small asks: its cost on the frames is zero. The WebSocket adds a 2-to-10-byte
header a message; ours splits a frame every 64 KiB, so that is a few bytes in 64 KiB. On the other side of the ledger,
some networks block or slow UDP, which QUIC rides on; then only a TCP carrier gets through.

**The sources.**

RFC 6455 §5.1, masking is one-way:

> "a client MUST mask all frames that it sends to the server (see Section 5.3 for further details). (Note that masking
> is done whether or not the WebSocket Protocol is running over TLS.)"

> "A server MUST NOT mask any frames that it sends to the client."

RFC 6455 §5.2, the header:

> "Payload length: 7 bits, 7+16 bits, or 7+64 bits"

— https://www.rfc-editor.org/rfc/rfc6455.txt, accessed 2026-12-02

UDP blocked, RFC 9308 §2 (The Necessity of Fallback):

> "Measurement studies have shown between 3% [Trammell16] and 5% [Swett16] of networks block all UDP traffic, though
> there is little evidence of other forms of systematic disadvantage to UDP traffic compared to TCP [Edeline16]. This
> blocking implies that all applications running on top of QUIC must either be prepared to accept connectivity failure
> on such networks or be engineered to fall back to some other transport protocol."

— https://www.rfc-editor.org/rfc/rfc9308.txt, accessed 2026-12-02

UDP throttled, RFC 9312 §4.6 (Manageability of QUIC):

> "One possible response to this threat is to throttle UDP traffic on the network, allocating a fixed portion of the
> network capacity to UDP and blocking UDP datagrams over that cap."

> "However, blocking a random fraction of QUIC packets across 4-tuples will allow many QUIC handshakes to complete,
> preventing TCP fallback, but these connections will suffer from severe packet loss (see also Section 4.5)."

— https://www.rfc-editor.org/rfc/rfc9312.txt, accessed 2026-12-02

UDP state on middleboxes expires sooner, RFC 9308 §3.2:

> "According to a 2010 study ([Hatonen10]), UDP applications can assume that any NAT binding or other state entry can
> expire after just thirty seconds of inactivity."

— https://www.rfc-editor.org/rfc/rfc9308.txt, accessed 2026-12-02

**What it means for the hypothesis** (theory). Masking and framing cost our frames nothing that matters (masking:
zero on server-to-client bytes; header: ≤ 10 B a 64 KiB message, under 0.02 %, derived). The stronger point is
reachability, not speed: on the 3-5 % of networks that block UDP (source; dated 2016 studies, no hospital or 5G
operator figure found, **unknown** for our targets) WebTransport does not connect at all, and on a network that
throttles UDP per packet it connects and then loses. That argues for keeping the WebSocket as the fallback the
release already builds (RELEASE-WS-SWITCH, PR 464), not for making it the default.

**Verdict, part 6: partly supported.** The WebSocket's own costs are negligible for our direction of traffic
(supported); UDP blocking and throttling are real but measured in old, general studies, and they make TCP a fallback
for reachability, not a faster carrier (not a speed argument).

---

## Part 4. WebTransport in the browsers today, and what a page can control

**In plain words.** All three browser engines now ship WebTransport over HTTP/3, so "cannot use QUIC" is no longer
true: every session is real QUIC. What is true is that a page sees only a thin slice of it. It cannot choose the
congestion controller (only a three-way hint, which the browser may ignore), cannot turn on 0-RTT, cannot ask for
migration, cannot pool, and in two of three browsers cannot read connection statistics. The server side, which is
ours, controls everything that matters for the fill: the controller, pacing, GSO, windows.

**The sources.** Shipping:

Chrome: chromestatus feature 4854144902889472 lists Chrome's status as `Enabled by default` at milestone `97` (fields of
its JSON, not a sentence; https://chromestatus.com/api/v0/features/4854144902889472, accessed 2026-12-02).

> "The [WebTransport API](/en-US/docs/Web/API/WebTransport_API) is now supported"

— https://raw.githubusercontent.com/mdn/content/main/files/en-us/mozilla/firefox/releases/114/index.md (Firefox 114), accessed 2026-12-02

> "Safari 26.4 adds support for WebTransport , a modern API for low-latency, bidirectional communication between
> clients and servers."

> "When the underlying network environment doesn’t support QUIC, WebTransport can run over HTTP/2 and TCP as a
> fallback with the same API."

— https://webkit.org/blog/17862/webkit-features-for-safari-26-4/, accessed 2026-12-02

> "W3C Candidate Recommendation Snapshot, 30 July 2026"

— https://www.w3.org/TR/webtransport/, accessed 2026-12-02

The congestion controller, a hint only (W3C Editor's Draft, 2 December 2026):

> "enum WebTransportCongestionControl { "default", "throughput", "low-latency", };"

> "If congestionControl is not "default", and the user agent does not support any congestion control algorithms that
> optimize for congestionControl, as allowed by [RFC9002] Section 7, then set congestionControl to "default"."

— https://w3c.github.io/webtransport/, accessed 2026-12-02

In Chromium's source (`main`, not pinned) the hint is behind a feature that is off by default, and both non-default
values pick BBRv2:

> "BASE_FEATURE(kWebTransportCongestionControl, base::FEATURE_DISABLED_BY_DEFAULT);"

— https://raw.githubusercontent.com/chromium/chromium/main/net/quic/dedicated_web_transport_http3_client.cc, accessed 2026-12-02

MDN's compatibility data marks the constructor options `congestionControl`, `allowPooling` and `requireUnreliable`
`"version_added": false` for Chrome (Firefox 114, Safari 26.4 for each), and `getStats()` as `"preview"` in Chrome and,
for Firefox:

> "Method is defined but throws a not-implemented error."

— https://raw.githubusercontent.com/mdn/browser-compat-data/main/api/WebTransport.json, accessed 2026-12-02

The pinned certificate (`serverCertificateHashes`, our development path):

> "the total length of the validity period MUST NOT exceed two weeks"

— https://w3c.github.io/webtransport/, accessed 2026-12-02

Chromium has no HTTP/2 path for WebTransport; Firefox's is off:

> "return std::make_unique<DedicatedWebTransportHttp3Client>("

— https://raw.githubusercontent.com/chromium/chromium/main/net/quic/web_transport_client.cc, accessed 2026-12-02

> "# WebTransport over HTTP/2. Not fully implemented yet, so a WebTransport session # is only accepted over HTTP/3
> unless this is enabled."

— https://raw.githubusercontent.com/mozilla-firefox/firefox/main/modules/libpref/init/StaticPrefList.yaml, accessed 2026-12-02

**0-RTT (the rest of part 3).** The W3C draft and TR contain neither "0-RTT" nor "early data" (searched, 0 matches).
The IETF draft forbids opening a session in 0-RTT:

> "Clients cannot initiate WebTransport sessions in 0-RTT packets, as the CONNECT method is not considered safe (see
> Section 10.9 of [HTTP3])."

— https://datatracker.ietf.org/doc/html/draft-ietf-webtrans-http3 (draft 17), accessed 2026-12-02

Chromium's WebTransport client builds its TLS configuration with no session cache (read from source; it agrees with
our measurement of 0 PSKs in 216 dials, `docs/ARCHITECTURE.md` §Resumption and 0-RTT):

> "/* session_cache */ nullptr) {"

— https://raw.githubusercontent.com/chromium/chromium/main/net/quic/dedicated_web_transport_http3_client.cc, accessed 2026-12-02

So the CONNECT itself can never ride 0-RTT (the draft), and Chrome does not even resume (its source, our dials).

**What it means for the hypothesis.** The phrase "cannot yet fully use QUIC" is right about the *page's* reach and
wrong about the wire. Our fill is sent by our server, whose controller (`cubic-restart`, BBR opt-in), GSO cap and
windows are ours whatever the browser; the browser decides only its receive path (part 1), its ACKs and flow-control
windows, and the three things above that it does not expose: 0-RTT, migration (part 5), statistics. A WebSocket page
has even less: no hint, no statistics, no streams; its controller is the server host kernel's.

**Verdict, part 4: partly supported.** Every major browser runs WebTransport on real QUIC (Chrome 97, Firefox 114,
Safari 26.4, source); the page cannot use 0-RTT, migration, pooling or (in Chrome by default) the controller hint, and
statistics are missing in two browsers. None of those gaps makes TCP faster on a stable link; they remove QUIC
advantages that would otherwise count on handover (part 5) and reconnect (part 3).

---

## Part 5. Connection migration on a phone

**In plain words.** A QUIC connection is named by an ID, not by the phone's address, so in principle it can survive a
phone moving from Wi-Fi to cellular, where a TCP connection always dies. In the protocol only the client moves, and the
server must allow it (ours does). But in Chrome the code that moves connections belongs to its ordinary HTTP/3
sessions, runs by default only on Android, and is not in the WebTransport client at all. So for our page a handover
most likely ends the session on either carrier, and our downloader reconnects: TCP's main disadvantage on a phone is
not one we would lose by moving to it.

**The sources.** RFC 9000 §5.1 and §9:

> "The use of a connection ID allows connections to survive changes to endpoint addresses (IP address and port), such
> as those caused by an endpoint migrating to a new network."

> "Only clients are able to migrate in this version of QUIC."

> "An endpoint MUST NOT initiate connection migration before the handshake is confirmed"

— https://www.rfc-editor.org/rfc/rfc9000.txt, accessed 2026-12-02

Our server's stack allows it (quinn's `ServerConfig::migration`, quinn 0.11.12 docs; the server runs 0.11.11):

> "Whether to allow clients to migrate to new addresses Improves behavior for clients that move between different
> internet connections or suffer NAT rebinding. Enabled by default."

— https://docs.rs/quinn/latest/quinn/struct.ServerConfig.html, accessed 2026-12-02

Chromium, by platform and by session class:

> "// Network-change migration requires NetworkHandle support, which are currently // only supported on Android"

— https://raw.githubusercontent.com/chromium/chromium/main/net/base/features.cc, accessed 2026-12-02

> "// (which currently has a lot of code specific to QuicChromiumClientSession)."

— https://raw.githubusercontent.com/chromium/chromium/main/net/quic/dedicated_web_transport_http3_client.cc, accessed
2026-12-02 (the WebTransport client's session derives from `quic::QuicSpdyClientSession`; the file has no migration code,
`grep -i migrat` 0 hits)

**What we had.** `docs/ARCHITECTURE.md` §Session survival read the same from source earlier ("Absence of a code path,
not a device result: **no phone has been tried**") and measured our server's single endpoint surviving a port-only
rebind 16 of 16; the downloader resumes a dead session on the records it keeps.

**Verdict, part 5: supported, inferred from source.** Chrome's WebTransport does not migrate on a network change; a
phone's handover ends the session on QUIC as on TCP, and our reconnect is cold either way (part 3). No device test;
Safari's and Firefox's behaviour not read (**unknown**).

---

## Sources not reached, and gaps

lore.kernel.org refused automated fetches (the in-kernel QUIC v12 posting and net-next not read; LWN's copies to v11
used). Cloudflare's GSO figures exist only as charts. No primary source measures NIC TLS offload's CPU saving. Not read:
Firefox's and Safari's WebTransport 0-RTT, controller hint and migration; which `getStats()` fields each browser fills;
the WebTransport-over-HTTP/2 draft (its URL returned 404). No study found compares a WebSocket with WebTransport
directly; every published comparison is HTTP/2 against HTTP/3 or a bulk transfer. No UDP-blocking rate for hospital,
enterprise or 5G networks was found.

**Fixtures and limits.** This is a reading of sources, not a measurement. The repository's numbers quoted here come
from the cloud rig (desktop-class CPU, loopback or the packet relay, headless Chromium 141), one phone fill of
`dbts_b1` (107 MB exact, our largest fixture), and one loss campaign at 80 ms with 256 000 B asks; no phone CPU, no
real 5G or Wi-Fi link, and no WebSocket fill at a fast clean rate.

## For the owner, in plain words

Your intuition is right about the processor and about the browser, and it lands on the fast end of the links.
QUIC runs inside the program and encrypts every packet itself, so each megabyte costs about twice the processor that
TCP costs, whose work the kernel and the network card share; Google measured that, and our own rig shows the browser's
network thread is where the cost lands (about 10 ms of processor per megabyte received). That only slows a download
when the link is faster than the processor can keep up with: published tests put the turning point around 500-600
megabits a second on a desktop, and below it both carriers deliver the same. Your second point is right too, in a
specific way: browsers do run real QUIC now (Chrome, Firefox and Safari), but a web page cannot use the parts that
would give QUIC its edge for us. It cannot resume a connection without a round trip, cannot keep a connection alive
across a Wi-Fi-to-cellular switch, and our frames ride one ordered stream, so a lost packet holds them back exactly as
on TCP. What QUIC still wins is about one round trip at the start of each session (roughly 2 against 3), and it is
reachable through networks that let UDP through, which TCP always is. So on a stable home Wi-Fi or 5G link the
WebSocket switch built in this release (`?client=ws`) is a fair candidate to measure against WebTransport, with the same
congestion controller on both; we expect a tie at ordinary rates and a possible WebSocket win only on very fast links,
especially on a phone. Nothing here changes the release's default.
