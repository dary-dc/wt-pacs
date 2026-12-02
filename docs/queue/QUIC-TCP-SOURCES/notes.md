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

*Parts 1, 4 and 5 follow below parts 2, 3 and 6 as they land.*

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
