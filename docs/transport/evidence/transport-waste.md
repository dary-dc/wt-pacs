# What the transport spends above the least a reading session needs

*Pre-registered 2026-12-22 (the protocol, §1–§5) before any counted run; results, when they land, in §6 and later, dated.
Labels: **source** (quoted, with where), **theory**, **derived** (arithmetic on named numbers), **measured**.*

## 1 · The decision

Which of the transport's costs above their floor get a fix (at most three, each a row and its review), and why a
WebTransport MB costs the server 5.7–7.9 times a stock HTTP/2 MB of process CPU
([`../../server/session-cost.md`](../../server/session-cost.md) §5, *derived* there from CLEAN rows).

| outcome | leads to |
| --- | --- |
| a count above 1.2× its floor, traced to a function, with a fix that changes no wire and no client | a fix row and its review, adopted only by an interleaved run |
| above 1.2×, needed (the protocol, the client, a decided trade-off) | the reason, here; no row |
| WebTransport's CPU a MB ≥ 4× the same server's WebSocket on the same session | the gap is QUIC carried in user space (per packet, per ACK), not the server above it: "why" answered at the packet |
| ≤ 1.5× | the gap to HTTP/2 lies above the transport or in the reference's rig, not in QUIC: a row to find where |
| between | both, in the shares §6 can attribute |

Out of the area by the brief: the sender's excess on a lossy link (its own study, `sent-bytes.md`), the disk, the client.

## 2 · Theory: the least one session needs

A session moves *B* bytes of frames the reader asked, each frame once. Per MB (10⁶ bytes of frame) on the server:

| resource | floor (QUIC) | how (theory unless marked) |
| --- | --- | --- |
| bytes on the wire | 1.015–1.029 × *B* (UDP payload) | a 1452-byte UDP payload (quinn's MTU discovery bound, *source*: `quinn-proto` 0.11.19 `MtuDiscoveryConfig::default`, `upper_bound: 1452`) carries 1411–1430 bytes of stream: short header 1 + CID 0–8 + packet number 1–4, STREAM frame 4–12, AEAD tag 16 (*corrected 2026-12-22*: the sum was given as 1412–1422) |
| datagrams | 699–709 a MB | 10⁶ ÷ 1411–1430 (*corrected 2026-12-22*: was 704–708) |
| `sendmsg` | 29.1–29.5 a MB | datagrams ÷ 24 segments a call (quinn 0.11.11 `src/connection.rs` with `patches/quinn-0.11.11-mtu-gso.patch`, `MAX_TRANSMIT_SEGMENTS = 24`, `65 527 ÷ 1452` = 45 capped at 24) |
| ACKs received (`recvmsg`, AEAD opens) | none needed per byte; RFC 9000 §13.2.2 has the receiver "send an ACK frame after receiving at least two ack-eliciting packets": 350–354 a MB (*corrected 2026-12-22*: was 350–355; half of 699.3–708.7 is 349.7–354.4) | the client's choice; the ACK-frequency extension that would let the server ask for fewer is not offered by a browser ([`../../CLIENTS.md`](../../CLIENTS.md) §ACK frequency, by browser) |
| AEAD seals, header protections | 699–709 each a MB | one each a packet |
| copies of a frame's bytes in the process | 1 | into the datagram, sealed in place; the reader's buffer is handed to quinn as `Bytes` ([`../transport-conclusions.md`](../transport-conclusions.md) §3, §4); the kernel's copy on `sendmsg` is the second, outside the process |
| wake-ups | one a `sendmsg` batch | an ACK opens the window, one task runs, one batch leaves |
| memory held a session | a bandwidth-delay product of unacknowledged bytes | loopback: under 0.1 MB; a phone's 50 Mbit at 100 ms: 0.63 MB (derived) |

The same bytes over TCP and TLS 1.3 (the WebSocket the server also speaks, and HTTP/2's carrier): 61 TLS records a MB
(16 384 bytes a record), so 61 seals against 699–709; segmentation, ACKs and retransmission in the kernel; one `write`
a record or fewer. **Theory: per MB, QUIC does in user space about 11.5–11.6× as many AEAD calls and handles every ACK
the kernel handles for TCP, while AES-GCM's work per byte is the same on both.** That is the predicted cause of the gap.

Already explained and cited, not redone: the send path's copies and GSO's ceiling (`transport-conclusions.md` §4),
`ring` against `aws-lc-rs`, ACK frequency, socket buffers and the initial MTU (≤ 3 % or nil, §3), the 180 kB a stalled
reader holds (§3), and the sender's excess under loss (`sent-bytes.md`).

## 3 · The session, the arms, the fixtures

**The session** (`lab/transport-waste/session.js`), one dial, one close: **open** frame 0; **scroll** frames 1–15, one
ask at a time, each asked when the last has arrived and no sooner than 100 ms after it; **jump** to 25, then to 12;
**fill** every frame (`want`, 0–49) until each has arrived; **stop** (`close`). The client is the product's downloader
(`client/transport/consumer.js`, `downloader.js`, `decode: false`) in headless Chromium: the product's client and server,
not its viewer. *What it lacks:* the viewer's own ordering of asks, decode and paint, and the view worker's window, so its
asks are a script's, not a reader's (the CLIENT area counts those).

**Arms**, one release build (`cargo build --release -p series-server`, the product's flags but `--websocket`, `--bind
127.0.0.1`):

* **WT**: the product's WebTransport session, its default controller.
* **WS**: the same server's WebSocket over TCP and rustls (`transport=ws`): the same pipeline, reader and envelope above
  a kernel transport. It stands in for HTTP/2's class of carrier; it is not a stock HTTP/2 server (none in this
  container), so a ratio to it is not the ratio to `session-cost.md`'s reference.

**Fixtures**: two synthetic series of random bytes, each frame the size of `dbts_b1`'s
(`claude/delivery:lab/delivery/inputs.json`): **exact**, 50 frames, 107 407 602 bytes (2.08–2.20 MB a frame), and
**view**, 50 frames, 23 206 924 bytes (449–485 kB). Random bytes cost AEAD what coded frames do. Loopback, MTU 65 536, on a
4-core cloud container with no GPU: loopback carries TCP in 64 kB segments with no NIC, which flatters the WS arm's
kernel side only where a NIC's TSO would not; no loss, no delay, so no recovery and a tiny window. (*Corrected
2026-12-22*: loopback did lose. WT's server declared packets lost in 6 of 24 `counted.jsonl` visits (88–576) and in 17
of 36 QUIC visits of `split.jsonl` (44–15 889), every split-exact WT visit among them; those visits sent up to 1.40×
the datagram floor (L-on view round 1, 983 a MB). Where the drops happened is not measured; *theory*: the browser's
socket, as amendment 3 says of its received count.)

## 4 · Counted, and how

Every visit is one session on a fresh browser context against a server started once per series. Per visit, from the
server's process (`/proc/<pid>/stat` utime + stime, `task/*/status` context switches, `status` VmHWM after `clear_refs`
5), and its own `session path` log line (datagrams, `sendmsg`, packets sent and lost, MTU). A separate **traced**
visit of each arm runs under `strace -f -c` attached for the visit only: the syscall mix (`sendmsg`, `recvmsg`,
`write`, `epoll_wait`, `futex`, reads). strace slows the server, so a count that depends on timing (`recvmsg` batches,
wake-ups) is labelled *under strace* and only its order of magnitude is used; CPU comes from untraced visits only.
Bytes delivered and frames delivered from the page.

Order: the arms in a Williams square by round (`lab/order.mjs`), the traced visit last in each round, 6 rounds a series,
exact first. Medians over rounds; every visit's row in `lab/transport-waste/rows/`. A visit that does not deliver every
frame it asked is a miss, reported, and kept out of the medians.

## 5 · Predictions, and what refutes each

| count (WT unless named) | prediction | refuted by |
| --- | --- | --- |
| bytes delivered ÷ series | 1.00–1.01 on both arms (each frame once; open and jump asks answered from the downloader's cache or counted as asked twice) | above 1.05 |
| datagrams a MB | 1.00–1.08× the floor (the first packets at 1200 bytes until discovery) | above 1.2× |
| `sendmsg` a MB | 2–6× its floor: the window and pacing, not 24, bound most batches | 1.2× or less |
| `recvmsg` a MB (under strace) | 70–360 | outside it |
| CPU a MB, WT ÷ WS | 3–7 | below 1.5 (then the gap is not QUIC's) |
| context switches a MB, WT ÷ WS | above 3 | under 1.5 |
| VmHWM rise a session, exact | 2–25 MB on both arms (frames in flight and the fill's reads ahead) | above 30 MB on either |
| frames delivered | every frame asked, both arms, every visit | a miss |

Every ratio above 1.2 that lands is explained from the code in §6, to the function: needed, or waste with its fix.

## Amendment 1 · 2026-12-22, from the smoke, before any counted row

The smoke (`lab/transport-waste/rows/smoke.jsonl`, one round a series, not counted) showed:

* `want(0–49)` after the scroll re-sent the 18 frames already delivered (68 frames for 50, view): the fill now wants the
  frames not yet delivered, as a viewer holding them would. Whether the viewer's want re-asks what it holds is the client's
  question, not this page's.
* The jump to 12, a frame the scroll delivered, is asked again and served again: 51 frames for 50. Kept as written (the
  asking trace jumps to ⌊n/4⌋ = 12 too); bytes are read against the 51 frames asked as well as the 50 unique, and the
  bytes prediction of §5 stands as written: it will miss by this one frame (1.02), as the smoke already shows.
* Added to every visit: the threads' time on CPU from `task/*/schedstat` (ns, beside the 10 ms ticks), and the host's UDP
  `InDatagrams` from `/proc/net/snmp`, whose rise less the server's `datagrams_tx` is the datagrams the server received
  (the browser's ACKs: no other UDP runs on the container's loopback; the WS arm's rise is the check, 0 in the smoke).

## Amendment 2 · 2026-12-22, after the first counted run, before its rows

The first run (`rows/counted.jsonl`, 6 rounds, at `a28b16173`) gives CPU as one number; with no `perf` in the container,
where it goes is split by counts instead. A second run, `rows/split.jsonl`, plain visits only, 6 rounds a series, four arms
in a Williams square: **WT**, **WS** (as before) and **L-on**, **L-off**: the lab-levers build
(`--features series-server/lab-levers`, its own target directory), GSO on, and off (`--segmentation-offload false`, one
`sendmsg` a datagram). L-on against L-off prices a `sendmsg` call: (CPU L-off − CPU L-on) ÷ (their `sendmsg` difference),
*derived*. Every visit now records user ticks beside the total, so the kernel's share is read too. On loopback the kernel's
share includes the receiving socket's side, run in the sender's context, on both arms alike.

Predictions: L-off's CPU a MB above L-on's by at least 15 % (the GSO ceiling's −16 to −21 %,
`transport-conclusions.md` §4); the kernel's share of WT's ticks at least 40 %; WT ÷ WS as in the first run, within ±25 %.

A limit of the first run: a compile ran beside it for about 20 s, over the exact series' round 4 (its four rows end
15:37:00–15:37:14 UTC); §6 gives the exact medians with and without that round.

## Amendment 3 · 2026-12-22, after the split run, before its rows

Both runs fit CPU = *a* + *b* × MB across the two series with *a*, a session's fixed cost, 29–47 ms on WT against about
5 ms on WS (*derived*, §6). To see whether a session costs CPU while nothing is asked, `rows/idle.jsonl`: WT and WS, a
session that asks frame 0 (2.1 MB, exact series), then holds 3 s with nothing asked, then stops (`IDLE=3000`), 6 rounds in
a Williams square, plain visits only. Prediction: WT's ticks for such a session under 5 (50 ms) and within 3 of WS's;
refuted by more. Also from here: the received-datagram count is read only on visits where the server lost none, since
the host's `InDatagrams` leaves out what the browser's socket dropped.

## Amendment 4 · 2026-12-22, memory held a session on a slow link, before its rows

On loopback a session's memory is hidden: the allocator keeps what the first session took (§6), and the window drains at
once. (*Corrected 2026-12-22*: "drains at once" was not measured, and the loopback rows refute it as a reason: a fresh
server's first loopback session rises as much as a session through the relay, §6 *Memory held*.) quinn lets a
connection hold up to `send_window` bytes written and not yet acknowledged (*source*: `quinn-proto` 0.11.19
`config/transport.rs`, `TransportConfig::send_window`: "Maximum number of bytes retained from application writes across
all streams of a connection", and further: "Slices of larger allocations can retain more memory than this limit accounts
for."; default `8 * STREAM_RWND`, 10 MB; *corrected 2026-12-22*: the first sentence was misquoted as "Maximum number of
bytes to transmit to a peer without acknowledgment"), and the pipeline writes each frame whole as soon as quinn takes
it, so on a link slower than the reader a fill can sit in the server up to that bound (*theory*). Its floor is the path's
bandwidth-delay product plus the frame being written: at 20 Mbit/s and 40 ms, 0.1 MB plus one frame.

`rows/memory.jsonl`: a server started for each visit (`FRESH=1`), its peak RSS above its RSS before the visit; the UDP
plane through `lab/scripts/link_impair.py --rate-kbit 20000 --delay-ms 20` (the relay's defaults otherwise, its queue
included, so it drops: retransmissions are `sent-bytes.md`'s subject, not counted here; *corrected 2026-12-22*: how
much it dropped is the fixture, §6 *Memory held*). Arms in a Williams square: **WT**;
**L-on**, the lab-levers build as it is (the control for the build); **L-cwnd**, the same with
`--send-window-follows-cwnd` (the window before each frame is cwnd plus the series' two largest frames,
`docs/transport/link-conditions.md`, the send window that follows the congestion window). 6 rounds on view, then 6 on exact. Predictions: WT and L-on hold 8–12 MB
above their start on both series (*theory*: the 10 MB bound reached by a fill longer than it); L-cwnd under 6 MB on exact
and under 4 MB on view. Refuted by WT under 5 MB, or L-cwnd within 25 % of L-on. The fill's time is recorded and not
quoted (a relay on a shared container; `ms` beside each row only to say no arm was starved).

## 6 · Results, 2026-12-22 (measured unless labelled)

**Rows** (`lab/transport-waste/rows/`): `counted.jsonl` (48 visits, rig at `a28b16173`), `split.jsonl` (48, `508389a3f`),
`idle.jsonl` (12, `5bcd5d601`), `memory.jsonl` (36, `b2f0a814f`); `summary.py` recomputes every median below from
them. **Misses:** none: every visit delivered every frame it asked. **Where the host saturates:** nowhere the counts
depend on: on loopback a session's 1.6–2.3 s are the browser's, the server is on CPU 0.1–0.4 s of them on one of four
cores; through the relay the relay's 20 Mbit/s binds. **Fixtures:** §3, with their limits; the exact series' round 4 of
`counted.jsonl` overlapped a compile, and its medians move by under 1.2 % without it (WT 3.53 → 3.57, WS 0.831 → 0.834).

**The table**, per MB of frames delivered (10⁶ bytes), medians over six rounds, exact series (view in brackets):

| resource | floor (§2) | WT counted | ratio | WS counted | needed or waste |
| --- | --- | --- | --- | --- | --- |
| frames delivered | 50 | 51 (51) | 1.02 | 51 (51) | the session's own repeat ask of frame 12, served again by the downloader: the client's question |
| datagrams | 699–709 | 701.4 (701.8) | 1.00 | — | at the floor: 1 426 bytes of frame a datagram (*derived*), under the 1 430 at most (§2); `counted.jsonl`, whose loopback lost little; `split.jsonl`'s WT 759.7 (706.5), up to 1.22× (1.27×), with loss (§3) |
| `sendmsg` | 29.1–29.5 | 54.4–60.4 (56.7–59.3) | 1.9–2.1 | 23 `writev` (*strace*) | needed: below |
| datagrams received | none needed; 350–354 by RFC 9000's every second (*corrected 2026-12-22*: was 350–355) | 71.4 (70.5–74.5) | 0.2 of the RFC's | 0 | the browser's: one ACK per 9.4–9.8 datagrams sent |
| context switches | one a batch: 54–60 | 54–66 (60–105) | 1.0–1.1 (1.0–1.8) | 1.9 (2.8) | needed: one wake an ACK-clocked batch |
| syscalls (*under strace*) | — | 149 (182) | — | 27 (32) | futex 35 (48), `epoll_wait` 40 (43), eventfd `write` 9.3–9.6: the runtime's hand-offs, below |
| CPU, ms (schedstat) | — | 3.34–3.53 (4.30–5.07) | — | 0.81–0.83 (0.96–0.98) | WT ÷ WS 4.1–4.3 (4.4–5.3): below |
| of it, user ms | — | 1.69 (2.05) | — | 0.36 (0.33) | split run, user ticks ÷ all; 10 ms ticks: WS has 8–9 a visit on exact, 2–3 on view (user 0–1, a share of 0–0.5), so its split is coarse |
| of it, kernel ms | — | 1.65 (2.25) | — | 0.45 (0.65) | on loopback, the receiving socket's side included, both arms |
| memory held a session, a fresh server | one frame plus the path's bandwidth-delay product: 2.3 (0.6) | 16.9 (11.8) MB through the relay; 16.0–17.1 (9.2–11.4) MB on loopback (*corrected 2026-12-22*: these were MiB quoted as MB, 16.1 (11.3) and 15.3–16.3 (8.8–10.9)) | 7× (20×) through the relay; 7–8× (16–24×) on loopback, against its own floor of one frame plus under 0.1 MB (*corrected 2026-12-22*: was 7× (15–19×), the relay's floor set under both paths) | — | **waste**, on both paths: below |

**`sendmsg` at twice its floor: needed.** *Theory, from the code:* `quinn::Connection`'s driver (quinn 0.11.11
`src/connection.rs` with `patches/quinn-0.11.11-mtu-gso.patch`) asks `poll_transmit` for up to 24 datagrams a call, and
`quinn_proto::Connection::poll_transmit` stops where the congestion window is full. The window opens by what an ACK acknowledges, and the browser acknowledges every 9.4–9.8 datagrams, so a
batch averages 11.7–13.8 (`segments/sendmsg`). The cause arm prices a call: GSO off (701 calls a MB) against on costs
2.98 µs a call more on exact, 3.81 on view (*derived*, L-off − L-on ÷ their calls), so the calls above the floor cost
0.08–0.11 ms a MB, 2–3 % of WT's CPU. Filling every batch to 24 would hold each one up to an ACK's interval: no fix.

**Why WebTransport costs 4–5 times the same server's WebSocket a MB.** Above the transport both arms run the same
pipeline, reader and envelope. In user space WT spends 1.33–1.73 ms a MB more than WS, 1.9–2.5 µs a datagram (*derived*; WS's user ms
rests on 2–9 ticks of 10 ms a visit, so the difference carries a tick's error). Where it goes is *theory*, from the
code, not profiled: `quinn_proto::Connection::poll_transmit` builds, seals and header-protects each 1 452-byte packet (701 a MB, against 61
TLS records a MB on WS: §2), records each sent packet, and for each ACK walks its ranges and retires each packet it names,
telling the controller. In the kernel WT spends 1.2–1.6 ms a MB more, 1.7–2.3 µs a datagram (*derived*); *theory*: each datagram is cut from its
GSO batch in software and carried through UDP to the browser's socket, where loopback's TCP moves 64 kB segments. The
crypto's work per byte is in both arms. **The ratio is QUIC's per-packet work at the path's MTU, in user space and through
UDP, against TCP's large segments: needed by the choice of WebTransport.** The WS arm's 0.81–0.98 ms a MB sits beside
`session-cost.md`'s 0.84 for its HTTP/2 reference (another rig, CLEAN, *derived*): order only, not a ratio. What this
rig cannot show: a NIC's TSO gives TCP its large segments on a real path too, and its receive side moves to the client;
a NIC's UDP segmentation offload would move WT's GSO cut; neither is measured here.

**A session's start.** A session that moves one frame and stays idle costs WT 20–33 ms and WS 3 ms; 1 s or 10 s idle cost
the same, so nothing runs while a session idles. The start is the handshake and the first frame's slow start (1 490
datagrams in 211 calls, seven a call, one ACK per 5.8 datagrams: `idle.jsonl`, and two uncounted probes at 1 s and 10 s
idle, `rows/probes/`): the protocol's, needed.

**Wake-ups.** Under strace WT makes 45–57 futex and eventfd calls a MB that WS does not; *theory*, from the code: tokio's multi-thread runtime
hands each batch of ACKs from the endpoint's task to the connection's and on to the frame's writer, often across
threads. One endpoint a core removed them and won every single-session CPU cell, and is parked because 12 of 16 NAT
rebinds killed its sessions ([`../transport-conclusions.md`](../transport-conclusions.md) §6): needed by that decision.

**Memory held: waste, with a fix measured on one path.** A server started for each visit, through the relay at 20 Mbit/s and 40 ms
(`memory.jsonl`, peak RSS above the RSS before the visit): WT holds 11.3 MiB (11.1–12.0), L-on 11.2 MiB (11.1–11.8),
L-cwnd 3.7 MiB (3.6–5.7) on view, the fill done in the same 11.0–11.1 s (medians); on exact WT 16.1 MiB (15.9–16.4; *corrected 2026-12-22*: first 16.0–16.4, the smallest row is 16 328 KiB = 15.95 MiB), L-on 16.2 (15.8–18.1),
L-cwnd 12.0 (11.8–12.2), the fill 46.1–46.2 s on all three (*corrected 2026-12-22*: `hwm_rise_kb` is `/proc` `VmHWM` in KiB, so these are MiB, first quoted as MB; in MB the medians are 11.8, 11.7, 3.9 on view and 16.9, 16.9, 12.5 on exact; *corrected 2026-12-22*: L-on's first given as 17.0, rounded twice, its median 16 552 KiB = 16.949 MB). The fill times are quoted only to say no arm was starved.
*The relay's fixture* (*corrected 2026-12-22*, it was named only by its rate and delay): `link_impair.py` at its defaults
but those two dropped much of what the server sent. The server declared lost 46–77 % of the datagrams it sent on view and
58–64 % on exact (exact: 118 571–159 937 of 206 347–251 528 datagrams), sending 2 101–2 205 datagrams a MB on exact
(medians by arm; 3× the floor) and 1 473–1 665 on view (up to 3 357), at MTU 1 200 in 33 of 36 visits (1 452 only in
L-cwnd view rounds 0, 3, 5). The memory below is this lossy path's, not a clean 20 Mbit/s link's.

*Theory*: the default lets `ProductPipeline::write` (`server/src/transport/link.rs`, `Link::send_frame`) hand quinn whole
frames until its 10 MB `send_window` is full, so wherever the server writes faster than the reader takes, a fill sits in
the server's memory up to that bound, and more where slices of larger allocations are retained (§Amendment 4's source;
why exact holds above 10 MB plus a frame is not attributed). *Corrected 2026-12-22*: this paragraph said "on any link
slower than the server", as if the slow link caused it. The loopback rows refute that scope: a fresh server's first
loopback session rises as much, 15.5, 16.3, 15.5, 15.3 MiB on exact (WT in `counted.jsonl`; WT, L-off, L-on in
`split.jsonl`, round 0) and 10.8, 10.9, 8.8, 10.1 on view, against 16.1 and 11.3 through the relay; a one-frame session
rises 2.6 (`idle.jsonl`, round 0; *corrected 2026-12-22*: MiB, first quoted as MB), so the rise is not a fixed start cost (*measured*). On loopback the reader is the
headless browser, slower than the server (a session's 1.6–2.3 s are the browser's, above), so the same theory covers it;
that it is the send window there is not shown. The held memory is a fresh server's on both paths measured: in MB, 7× (20×) the relay's floor of one frame plus its
bandwidth-delay product, and 7–8× (16–24×) loopback's of one frame plus under 0.1 MB. At 5 000 sessions it would be 85 GB
against 63 GB on exact, 59 GB against 19 GB on view, with the window following cwnd (*corrected 2026-12-22*: the ratios were 7× (15–19×) on
the relay's floor for both paths, and the products 81, 60, 56 and 19 GB, from MiB taken as MB; *derived*, on the assumption, not measured, that
each of 5 000 concurrent sessions holds what one session held alone through the relay). What the lever leaves on exact,
12.5 MB (12.0 MiB; *corrected 2026-12-22*: was 12 MB), is its own two frames ahead (4.4 MB) and the window, and buffers the read path holds, which the disk's own count
owns: not attributed here. The fix, built as a lab lever (`link-conditions.md`, the send window that follows the
congestion window) and measured there for the ask (×0.32–0.90) and the fill (up to +45 ms in one cell), is the window
following cwnd: its memory is measured here for the first time, through the relay only; **on loopback or any fast link
its effect on memory is not measured**. A fix and its review are queued; its adoption is an interleaved run, on a fast
link as well as a slow one, and the default waits on the owner's word on T3 ([`../design.md`](../design.md)).

**The predictions** (§5 and the amendments), each against its row: bytes 1.00–1.01 **missed** (1.02, as amendment 1
foretold); datagrams 1.00–1.08× the floor hit (1.00); `sendmsg` 2–6× **missed at its edge** (1.84–2.08 against §2's corrected floor; two of four medians
under 2, none at the 1.2 that refutes); `recvmsg` 70–360 a MB **missed**: the calls are `recvmmsg`, 34–42 a MB under
strace, each taking about two of the 70–75 datagrams; CPU WT ÷ WS 3–7 hit (4.1–5.3); switches WT ÷ WS above 3 hit (21–37);
VmHWM rise 2–25 MB **missed** on both arms (≈ 0 after a server's first session: the allocator keeps what that session
took, 8.8–16.3 MiB on WT and the lab-levers build, 0.1–0.2 on WS; *corrected 2026-12-22*: was 10.8–15.5 on WT, and MiB
were quoted as MB), which is
what amendment 4 then measured; every frame delivered hit. Amendment 2:
L-off above L-on by 15 % hit (+59 % exact, +59 % view); the kernel's share of WT at least 40 % hit (49–52 %); WT ÷ WS
within 25 % of the first run hit (4.12 against 4.25 exact, 4.41 against 5.26 view). Amendment 3: an idle WT session under
5 ticks and within 3 of WS hit (2–3 against 0–1). Amendment 4: WT and L-on 8–12 MB **missed on exact** (16.9, 16.9:
the bound and more; *corrected 2026-12-22*: L-on's first given as 17.0, its median 16 552 KiB = 16.949 MB), hit on view (11.8, 11.7); L-cwnd under 4 MB on view hit (3.9), under 6 MB on exact **missed** (12.5;
*corrected 2026-12-22*: these were quoted in MiB, 16.1, 16.2, 11.3, 11.2, 3.7, 12.0; no verdict moves);
neither refutation met (WT above 5 MB; L-cwnd 26 % under L-on on exact, 67 % on view).

**In plain words, for the owner.** On a fast link the server sends almost exactly the packets the frames need, and it is
not wasting CPU on anything a fix could remove: a WebTransport MB costs four to five times a WebSocket MB because QUIC
handles every 1.4 kB packet in the server's own code, where TCP hands the kernel 64 kB at a time. That is the price of
WebTransport itself, already trimmed by earlier work (GSO, the uncopied send path), and the remaining levers were decided
earlier for good reasons (one runtime per core kills sessions on NAT rebinds; the browser decides how often it
acknowledges). The one real waste is memory: a fresh server's session holds 9 to 17 MB of memory in the server, where about
one frame would keep the link just as busy (corrected 2026-12-22: it said "a session parks 9 to 16 MB of frames"; the
numbers were MiB, that the memory is frames is theory, and on a fast link only a server's first session shows it). This page first said that happens on a slow link; it was corrected the same day,
because the fast in-machine runs hold just as much, so it is not the slow link's doing, and it likely happens on every
link where the browser reads slower than the server writes. A lever that already exists cut it to a third on the
smaller frames and by a quarter on the large ones on one lossy, slow test link, with the fill no slower there; whether it
does the same on a fast link is not measured. A fix row measures it on both and makes it the default if it holds, once
you say yes to it under T3. Not every number here is the real thing: the client is the product's downloader, not its
viewer, the series are synthetic, and the slow link lost half or more of what was sent.
