# What does a native QUIC client give a computer on Wi-Fi that a browser's QUIC does not?

*Theory from what is on file, 2026-12-25, by a session that ran nothing. Every number is labelled **source** (quoted
verbatim at a named version or tag, read 2026-12-25), **measured** (a row on file, cited with its fixture), **derived**
(arithmetic shown, on the sources or the rows) or **theory**. Base: `claude/release-v0` at `851d5130c`. Sources read:
Chromium `158.0.8127.88` (the version of the CI rows on file) and the QUICHE it pins (`132bfd90ea37`, its `DEPS`);
quinn-proto 0.11.19 and quinn-udp 0.5.16 (`Cargo.lock`), from their `.crate` files.*

## 1 · The decision

A computer seldom changes network, but on Wi-Fi QUIC may still be better, and a browser may not show all of it.

| outcome | leads to |
| --- | --- |
| a named mechanism gives a native QUIC client on Wi-Fi a gain a browser's cannot have, sized above the bar (5 %, `aa_rule.py`) | a cell to measure it, written as a row |
| none | the browser's QUIC already has what matters on a computer; a native part there is not worth its cost |

**The answer (§6): one mechanism passes the bar, and only on paper: the cost of receiving at about 1 Gbit/s and
above, on Windows and macOS.** It has a published size above the bar and is unmeasured on those two systems, so it
gets a cell (§7). Nothing else reaches the bar on what is on file. QUIC against TCP turns on the congestion controller,
not on who the client is. The receive window does not bind at these rates. The two clients' ACK policies differ, but
at its defaults the native client is the one that would lose on Wi-Fi. A laptop's network changes are rare, and at each
one the page already re-dials.

## 2 · QUIC against TCP on wireless, whoever the client is (what is on file)

| link form | metric | where each wins | controller | where measured, scope |
| --- | --- | --- | --- | --- |
| 20 Mbit/s · 40 ms · clean, 1 % random, 1 % bursty, policed; 50 Mbit/s · 60 ms · 1 % | fill F, worst gap G, jump J | F follows the controller (CUBIC ×2.6–20.8 of BBR on the lossy forms). Under one controller the transports sit at ×0.81–1.07 of each other, and no crossed pair comes near its controller pair | held alike, both families | [`tcp-controllers.md`](../../transport/evidence/tcp-controllers.md) §10, **measured**, GitHub runners, 1 440 visits, Chrome 158 |
| 20 Mbit/s · 40 and 150 ms · 1–3 % loss | F, J, G | WS ×1.01–1.14 of WT on F (WT better); WS better on J (×0.49–0.94), which is WT's release, fixed since | both `bbr` | [`exact-frames-under-loss.md`](../../transport/evidence/exact-frames-under-loss.md) §11, **measured**, the relay |
| 90 Mbit/s · 4 ms · 10 ms uniform jitter that reorders ("enterprise Wi-Fi" model) | F | WS ×0.842 of WT; cut at 42 of 64 visits, unbalanced | as built (11-18) | [`stacks.md`](../../transport/evidence/stacks.md) §6.1, **measured**, a jitter model, not a radio; cause (*theory*): quinn's fixed reorder thresholds, a server setting |
| home Wi-Fi measured (≥ 600 Mbit/s, 2 ms), median (218, 10 ms), public (~101) | F | ties, all four stacks | same family | [`stacks.md`](../../transport/evidence/stacks.md) §3, **theory** |
| 100–1 000 Mbit/s · 5–150 ms · clean | F | link-bound to 300 Mbit/s for every arm; at 1 Gbit/s the browser's QUIC receive path does not bind on the runner (1.5–2.4 Gbit/s of capacity, **derived** from 3.4–5.2 ms of IO-thread CPU per 10⁶ B); WT's start is bimodal | quinn `bbr`, kernel `bbr` | [`fast-link.md`](../../transport/evidence/fast-link.md) §7, **measured**, GitHub runner, veth, Chrome 158 |
| a phone on home Wi-Fi, the server wired | F | `cubic-restart` ×1.084 faster than `bbr`; every one of the 89 losses was congestive | quinn's two | [`congestion-controller.md`](../../client/evidence/congestion-controller.md) §2, **measured**, one phone, one link |

**Reading** (*derived* from the rows): on every wireless form on file, what separates QUIC from TCP is the sender (its
controller, its reorder thresholds, its release of a frame), and our server decides all of it. The one
receiver-independent gain QUIC has on a computer is a NAT's port-only rebind, which a QUIC connection survives (16 of
16, [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Session survival) and a TCP connection does not (*theory*). The
one real Wi-Fi row on file shows only congestive loss.

## 3 · Native QUIC against a browser's QUIC: who decides what

**Decided by the sender, our server, and the same for both clients:** loss recovery (RFC 9002 thresholds; quinn's
`packet_threshold` 3, `time_threshold`), pacing, the congestion controller, the initial window, the send window
(10 MB, [`fast-link.md`](../../transport/evidence/fast-link.md) §2), and how the frames are put on streams. A native
client changes none of these. The exceptions are the two the server can ask *of* the receiver, ACK frequency and the
MTU bound (§3.1 b, e).

### 3.1 The receiver's knobs, each against Chromium 158

| knob | Chromium `158.0.8127.88` (source, verbatim) | a native quinn client (source) | at its best |
| --- | --- | --- | --- |
| **a. receive window** | `const int32_t kQuicStreamMaxRecvWindowSize = 6 * 1024 * 1024;    // 6 MB` and the session's `15 * 1024 * 1024` (`net/quic/quic_context.cc` 21–22), sent by `InitializeQuicConfig` (95–97), which WebTransport uses too (`net/quic/dedicated_web_transport_http3_client.cc` 852). A client never auto-tunes (QUICHE `quic_session.cc` 184, `quic_stream.cc` 149). An update goes out once "(receive window offset - consumed bytes) < (max window / 2)" (`quic_flow_controller.cc` 198–199) | `STREAM_RWND = MAX_STREAM_BANDWIDTH / 1000 * EXPECTED_RTT` with "12500 * 1000" B/s and "100" ms, so 1.25 MB a stream; `receive_window: VarInt::MAX` (`config/transport.rs` 366–378) | any value up to 2⁶² − 1 |
| **b. ACK policy** | after 100 packets, one ACK every `kMaxRetransmittablePacketsBeforeAck = 10` packets, delay min(25 ms, min RTT × 0.25) (`quic_constants.h` 297–305; `quic_received_packet_manager.cc` 251–276). It obeys an `ACK_FREQUENCY` frame (460–466) but advertises `min_ack_delay` only on the `kAFIA` connection option (QUICHE `quic_session.cc` 233–236), so our server cannot send one ([`../quic-compared.md`](../quic-compared.md) §4.1) | `ack_eliciting_threshold: 1` (`connection/spaces.rs` 651), "Once the count _exceeds_ `ack_eliciting_threshold`, an immediate ACK is required" (618), so an ACK every 2 packets; `max_ack_delay` 25 ms (`transport_parameters.rs` 60). It obeys the server's `ACK_FREQUENCY`, which the server does not send today (the flag was removed 2026-10-03, `CLIENTS.md`) | whatever the server asks: the server chooses |
| **c. batched receive** | Linux: `recvmmsg` (`kQuicUseReadMultiple`, "Only Linux, ChromeOS, and Android implement batched recvmmsg()", on by default there); GRO `BASE_FEATURE(kEnableUdpGro, base::FEATURE_DISABLED_BY_DEFAULT)` (`net/base/features.cc` 910–923). Windows and macOS: one datagram a call (`udp_socket_win.cc` has no coalesced receive) | Linux `recvmmsg` × 32 and `UDP_GRO` (`quinn-udp` `unix.rs` 129, 806); Windows `UDP_RECV_MAX_COALESCED_SIZE`, "UDP Receive Segment Coalescing Offload (URO)" (`windows.rs` 124–133), **opt-in**: "Disabled by default on Windows due to <https://github.com/quinn-rs/quinn/issues/2041>." (128; the issue below §3.2 c); macOS one a call unless built with `fast-apple-datapath` (`unix.rs` 809, `Cargo.toml` 42) | the same, by OS |
| **d. socket buffer** | `kQuicSocketReceiveBufferSize = 1024 * 1024;  // 1MB`, "for now, we'll use a size that seems large enough to receive data at line rate for most connections" (`quic_context.h` 101–105, set at `dedicated_web_transport_http3_client.cc` 910) | the application's | the application's |
| **e. packet size** | sends `kDefaultMaxPacketSize = 1250` (`quic_constants.h` 33); advertises 1 472 to receive ([`../../adr/disk-access.md`](../../adr/disk-access.md) §8) | advertises 1 472 | the server's discovery caps both at quinn's 1 452 upper bound ([`quic-part-levers.md`](quic-part-levers.md) §1.1): the same packets |
| **f. hops** | socket → the network service's IO thread → a 256 KiB Mojo pipe a stream → the renderer's worker ([`../../client/evidence/receive-loop-beside-paint.md`](../../client/evidence/receive-loop-beside-paint.md)); the network service reads QUIC only while the pipe has room | socket → the app's thread; then, for the route the owner wants (our page kept whole), across the app's link into the page: the hop the link's study counts (in flight, not on file) | — |

### 3.2 What each is worth, by arithmetic

`R` is the link's rate and `RTT` the round trip. A 1 452-byte packet gives `R ÷ 11 616` packets a second.

**a. The window** (*derived*: `W × 8 ÷ RTT`, and `W × 8 ÷ (2 × RTT)` for the half-window update at its worst):

| RTT | 5 ms | 10 ms | 20 ms | 40 ms |
| --- | ---: | ---: | ---: | ---: |
| the link's BDP at 1 000 Mbit/s | 0.62 MB | 1.25 MB | 2.5 MB | 5.0 MB |
| Chromium's 6 MiB, Mbit/s: `W ÷ RTT` · `W ÷ 2RTT` | 10 066 · 5 033 | 5 033 · 2 517 | 2 517 · 1 258 | 1 258 · **629** |
| quinn's default 1.25 MB, `W ÷ RTT` | 2 000 | 1 000 | **500** | **250** |

Chromium's window binds at none of 100 or 300 Mbit/s, and at 1 000 Mbit/s only where the RTT reaches 40 ms. There its
rate lies between 629 and 1 258 Mbit/s depending on when the update lands (*derived*), and the fill on file at
1 000 · 40 is ruled by WT's bimodal start, not shown to be window-bound (`fast-link.md` §7). A native client gains here
only on a single flow faster than ~630 Mbit/s over 40 ms, which a laptop on Wi-Fi seldom gets (*theory*). **At its
defaults the native client loses**, at 300 · 40 and at 1 000 from 10 ms up. At its best it sets the window to the BDP.

**b. The ACK policy** (*derived*): a 1 000 Mbit/s fill sends 86 088 packets a second. quinn at its defaults returns
43 044 ACKs a second, and Chromium after its first 100 packets 8 609; at 300 Mbit/s the counts are 12 913 and 2 583.
On Wi-Fi each ACK needs its own access to the shared medium unless the radio aggregates it. Published: "The shared
nature of the wireless medium induces contention between data transport and backward signaling", and "TCP-TACK reduces
over 90% of ACKs and also obtains an improvement of ~ 28% on good-put" (Li et al., *TACK*, SIGCOMM 2020, abstract, read
through a fetch tool's excerpt of `par.nsf.gov/biblio/10186617`; TCP that ACKs every 2 packets against about 4 ACKs a
round trip, on their testbed). The QUIC form of the idea stayed a draft: "This Internet-Draft will expire on 24 May
2024." (`draft-li-quic-optimizing-ack-in-wlan-07`). *Theory:* Chromium already sends a fifth of quinn's default ACKs,
so most of that ~28 % is Chromium's already, and how much of it is left between one ACK in 10 and four a round trip
depends on the radio's aggregation, which no source sizes. A native client's real lever here is that **the server
chooses its ACK rate** (§3.1 b). Without `ACK_FREQUENCY` the native client sends five times Chromium's ACKs and
stands on the losing side of TACK's comparison.

**c, d. The receive CPU** (*derived*: rate in MB/s × CPU per MB measured on file):

| | 100 Mbit/s | 300 Mbit/s | 1 000 Mbit/s |
| --- | ---: | ---: | ---: |
| Chromium's network service, 3.4–5.2 ms/MB (Chrome 158, runner, `fast-link.md` §7; at 1 Gbit/s measured, not derived: "at most 0.48 of a core", and "its cost per MB at saturation is not measured") | 0.04–0.07 core | 0.13–0.20 | **≤ 0.48** (measured) |
| Chromium, every process, 6.4–12.4 ms/MB (Chromium 141, loopback, container, [`../quic.md`](../quic.md) §6 N1) | 0.08–0.16 | 0.24–0.47 | **0.80–1.55** |
| quinn, GRO, 2.05–2.16 ms/MB (the same run) | 0.03 | 0.08 | 0.27 |
| quinn, no GRO, 3.07–3.14 ms/MB (the same run) | 0.04 | 0.12 | 0.39 |

These costs per MB come from Linux cloud cores. Published, on a desktop (Zhang et al., *QUIC is not Quick Enough over
Fast Internet*, WWW '24, arXiv 2310.09423, the PDF, read 2026-12-26), **source**:

* what the 45.2 % compares: "the UDP+QUIC+HTTP/3 stack suffers a data rate reduction of up to 45.2% compared to the
  TCP+TLS+HTTP/2 counterpart" (abstract); "When the bandwidth reaches 1 Gbps, QUIC becomes 45.2% slower than HTTP/2"
  (§1, Chrome). It is QUIC against HTTP/2, **not** a browser against a native QUIC client;
* the native QUIC clients lost too: "the throughput of cURL running QUIC and that of quic_client is 7-16% and 8-12%
  lower, respectively, compared to cURL with HTTP/2" (§3.2); Chrome's "QUIC's average throughput can barely hit 478
  Mbps", and "Chrome with QUIC approaches 100% CPU usage when the throughput is only 200 Mbps" (§3.3); the root cause
  named "high receiver-side processing overhead … in particular, excessive data packets and QUIC's user-space ACKs"
  (abstract);
* the fixture: "a client desktop featuring an Intel Core i7-6700 CPU", "Both machines run Ubuntu 18.04", an
  OpenLiteSpeed server "built based on a mainstream QUIC library, LSQUIC", over "a 1-Gbps Ethernet" (§3.1); 2023's
  Chrome. Of other systems only: "We repeat the above experiments on Mac OS and Windows for the receiver, and observe
  similar results" (§5.1, among the factors it rules out), with no figures.

*Derived*, the browser against native clients on that one desktop: Chrome's HTTP/2 at 1 Gbps is 478 ÷ (1 − 0.452) ≈ 872
Mbit/s; taking cURL's HTTP/2 between that and the link's 1 000, the native QUIC clients' 84–93 % of it is 730–930
Mbit/s, **×1.5–1.95** Chrome's 478. Across clients (cURL's HTTP/2 against Chrome's), so a size, not a measurement. It is
still far above the bar. But it is 2023's Chrome on Linux, which the paper's Mac and Windows runs call "similar": it does
not size the one-datagram-a-call path of Windows and macOS this page names, and today's Chrome 158 on a Linux runner held
its IO thread at "at most 0.48 of a core" at 1 Gbit/s (`fast-link.md` §7), which a Chrome "near 100% CPU" at 200 Mbps
does not describe. The paper's browser is not today's, on Linux at least.

*Theory:* up to 300 Mbit/s every arm uses under half a core, so nothing binds. At 1 Gbit/s Chromium's IO thread is up to
half a cloud core on Linux and has no batching at all on Windows and macOS. A laptop core on battery is slower than a
cloud core (not measured here). There the browser's receive path can bind before the link. Within one run
(`quic.md` §6 N1) quinn with GRO cost 0.17–0.34 of Chromium's every-process CPU per MB (*derived*, 2.05–2.16 against
6.36–12.43 ms); on Windows URO is that GRO's counterpart, off by default in quinn-udp and turned on by the application
(§3.1 c). The issue it is off for, read through a fetch tool's excerpt (not quoted whole): "Potential bug in GRO code for
Windows?", open since 2024-11-14, "quinn-udp gives us packets larger than the configured MTU" on one Windows machine,
the reporter suspecting the `UDP_COALESCED_INFO` control message does not fit its buffer, "not been able to reproduce
this on my own hardware"; no maintainer's reason for the default was found in it. On macOS quinn reads one datagram a
call as Chromium does, so the gain there is the user-space stack's and the hop's, not batching's. **But** on the route
the owner wants, the native client's bytes still cross into the web view (row f): that link's cost comes off the gain,
and the link's study, in flight, counts it.

**e.** Nothing (the same 1 452-byte packets). **f.** On the page-kept-whole route the hop moves (from Chromium's
network service and Mojo to the app's link); it is not removed. Whether the app's link is cheaper than Chromium's own
is the link's study's question, not this page's.

### 3.3 Measured on file, native against the browser

* **Clean link:** at 20 Mbit/s · 80 ms the native window's fill after the first frame was ×1.005–1.073 of the
  browser's, so no gain, and its first frame 161–206 ms earlier
  ([`../../client/evidence/native-window-against-browser.md`](../../client/evidence/native-window-against-browser.md),
  one 4-vCPU container, Chrome for Testing 153, software paint). On loopback the browser saturated its two cores at 0.98
  and nothing is claimed. **It does not cover this question:** one clean 20 Mbit/s link, no loss, nothing above 20
  Mbit/s, no Wi-Fi, no Windows or macOS. Its first-frame gain is the page's load and dial, not the transport.
* **Under loss** ([`../quic.md`](../quic.md) §6 N1, Chromium 141, the relay, 20 ms each way): clean, every arm within
  0.6 %. Under 2 % random loss Chromium was slower in 7 of 7 rounds, **×1.089** of the quinn clients at 20 Mbit/s and
  **×1.054** at 50. The cause was not separated. *Theory:* the receivers' ACK policies (§3.1 b): Chromium's one ACK in
  10 tells the sender of a loss later. This is above the bar, but random 2 % loss is not what the only Wi-Fi row on file
  shows (congestive losses only, §2), and quinn's clients there ran at their default ACK rate.

## 4 · What a Wi-Fi laptop meets

| event | the address | how often | what each client does (*theory* unless cited) |
| --- | --- | --- | --- |
| a roam between access points of one network | kept within one subnet. Across subnets it changes: a campus survey found its 188 covered buildings spanning 115 subnets, "so a wireless client roaming from one building to another will often be forced to obtain a new IP address" (Kotz and Essien, Dartmouth, as a search tool quoted it; the paper did not load) | **not found** for a laptop's day | same subnet: both keep the connection through the pause, and the sender recovers the burst of loss. New subnet: as a dock. |
| sleep and wake | often kept on the same network; a NAT's mapping may go: "A NAT UDP mapping timer MUST NOT expire in less than two minutes" (RFC 4787 REQ-5), and a sleep longer than the idle timeout ends the connection anyway | **not found**; for hosts in general, "almost 65% of the agents have a single IP address" (arXiv 1011.2324, not laptops) | both re-dial. A native client could resume in 0-RTT, which our server refuses today ([`quic-part-levers.md`](quic-part-levers.md) §1.2) and a browser's WebTransport never offers. That would save about one RTT, 5–40 ms, once per wake |
| a dock's cable pulled (Ethernet → Wi-Fi) | changes: a new interface, usually a new address | **not found** | desktop Chromium's WebTransport has no migration ([`../../transport/evidence/connection-migration.md`](../../transport/evidence/connection-migration.md), source); the page hears `navigator.connection` `change` on desktop Chrome from 61 ([`../../transport/evidence/migration-mechanics.md`](../../transport/evidence/migration-mechanics.md)) and re-dials. A native quinn client can `rebind` on the OS's event and keep its streams ([`../../transport/evidence/migration-mechanics.md`](../../transport/evidence/migration-mechanics.md), quinn row) |
| a VPN starting | the source address becomes the tunnel's | **not found** | as a dock, for both |
| a NAT's port-only rebind | the port only | **not found** | both survive it: QUIC follows the peer's new port (measured 16 of 16, `ARCHITECTURE.md` §Session survival), browser or native |

*Theory, sizing:* an address change on a computer happens a few times a day at most. At each one the native client
saves the gap between the OS's event and the page's `change` event, plus a half-received frame. Neither is measured on
a desktop; on Android the page's re-dial wait is 0.19–0.29 s since PR 873
([`../../transport/evidence/redial-after-a-drop.md`](../../transport/evidence/redial-after-a-drop.md) §5, one emulator,
behaviour only). Below the bar on any per-session metric, by theory.

## 5 · Fixtures and limits

Nothing run. Chromium's values were read at `158.0.8127.88`; on another version, re-read the constants of §3.1.
The CPU costs per MB come from Linux cloud cores (Chromium 141 in a container on loopback; Chrome 158 on a 4-core
runner). None were taken on a laptop, on Windows or macOS, or on battery. TACK and the WWW '24 paper are other
people's testbeds; their figures are quoted, not reproduced. There is no Wi-Fi row but one phone's home link, and no
field data on how often laptops change network.

## 6 · Verdict, with its scope

**A named mechanism, above the bar on paper and unmeasured here: the receive CPU at about 1 Gbit/s and above on
Windows and macOS** (§3.2 c). The published size is a browser at ×1.5–1.95 below native QUIC clients (*derived*, from a
paper's one Ubuntu 18.04 desktop and 2023's Chrome, its Mac and Windows runs "similar" without figures); it sizes
neither today's Chrome nor the Windows and macOS path. There Chromium 158 reads one datagram a call, and its IO thread
was at most 0.48 of a cloud core at 1 Gbit/s on Linux, where it does batch. A native client on Windows gets URO only by
turning it on (off by default in quinn-udp 0.5.16, for an open issue, §3.2 c); on macOS it gets nothing more than
Chromium unless built with `fast-apple-datapath`. *Corrected 2026-12-26:* this verdict first sized the mechanism by the
paper's "up to 45.2%", which compares QUIC with HTTP/2, not a browser with a native client; the direction stands. The gain reaches a reader only where the Wi-Fi gives one
flow more than a few hundred Mbit/s, and only after the app's link to the page has paid its own cost. **Provisional:**
the studies that size that link and the native control arms (the system's own HTTP/3, HTTP/2 and WebSocket
clients) are in flight, not on file.

**No other gain above the bar, by what is on file:** QUIC against TCP turns on the controller, which our server sets
(§2). The window binds only past ~630 Mbit/s at 40 ms (§3.2 a). Packet size is the same for both clients (e). The loss
recovery and pacing are the server's. Network changes are rare and the page re-dials (§4).

**What a native client must set not to lose on Wi-Fi** (*derived*): a stream window of at least the BDP (quinn's
1.25 MB loses at 300 · 40), and an ACK rate the server asks for with `ACK_FREQUENCY`, at most Chromium's one in 10.
Without them it sends five times the ACKs on a shared medium. Neither is a defect of today's product, which has no
native client: no fix row. Both go into the native part's design if it is built
([`../design.md`](../design.md) §Open 7).

## 7 · The cell, written as a row

Queued in the work ledger with its review. It decides whether a native client's receive
path beats Chromium's on a computer by more than the bar on the systems where Chromium does not batch. Arms
interleaved on one runner: Chrome 158 (the product's page reading the shared stream), and a quinn client at its best
(window ≥ BDP; URO turned on on Windows, GRO on Linux, `fast-apple-datapath` on and off on macOS; the server's `ACK_FREQUENCY`
at one in 10). Cells: loopback on `windows-latest`, `macos-latest` and `ubuntu-24.04`, CPU per 10⁶ B and the fill's
ceiling; on Linux the 2 % random-loss form of `quic.md` N1 with both ACK rates, which splits that result's cause.
Metric: client CPU per MB (every process), and the fill time on the shaped cell. Outcomes: on a system where the
native client's ceiling is above Chromium's by more than 5 % and Chromium's is under 1 Gbit/s, the native part has a
computer case there, sized by the app's link next; otherwise none, and computers stay with the browser. No time is
quoted across runners.

## 8 · For the owner, in plain words

You asked whether a laptop on Wi-Fi would do better with our own QUIC than with the browser's, even though it rarely
changes network. On what is on file: mostly no. Whether QUIC beats an ordinary TCP connection depends on how our server
paces and recovers from loss, and that is the same whoever receives. The browser's receive settings, its window and its
packet size, are large enough at the speeds a laptop on Wi-Fi gets. A native client at its default settings would
actually do worse: it acknowledges five times as often, and on Wi-Fi those acknowledgements compete with the data for
the air. Laptops change address only on a dock, a VPN, sleep or a new building, and at each the page already
reconnects.

One thing is left open. Above roughly a gigabit, Chrome on Windows and macOS spends a lot of processor time receiving,
one packet at a time. A published study from 2023, on one Linux desktop, found Chrome's QUIC at about half the speed
of a gigabit link, where simpler QUIC programs on the same machine reached roughly 1.5 to 2 times as much; it says Mac
and Windows looked similar but gives no figures. That study's 45 % is QUIC against ordinary HTTPS, not the browser
against a native client. Today's Chrome on our Linux test machines did not come near that limit. A native client on
Windows can take packets in batches if it turns that on (it is off by default, for a bug report still open), so it
might win there. But on the route you want, its bytes still have to cross into the page, which costs something too. I
have written one test for GitHub's Windows, macOS and Linux machines that measures it. Until it runs, the advice stays:
on computers, the browser's QUIC has what matters.
