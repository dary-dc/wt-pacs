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

Out of the area by the brief: the sender's excess on a lossy link (SENT-BYTES' `sent-bytes.md`), the disk, the client.

## 2 · Theory: the least one session needs

A session moves *B* bytes of frames the reader asked, each frame once. Per MB (10⁶ bytes of frame) on the server:

| resource | floor (QUIC) | how (theory unless marked) |
| --- | --- | --- |
| bytes on the wire | 1.021–1.028 × *B* (UDP payload) | a 1452-byte UDP payload (quinn's MTU discovery bound, *source*: `quinn-proto` 0.11.19 `MtuDiscoveryConfig::default`, `upper_bound: 1452`) carries 1412–1422 bytes of stream: short header 1 + CID 0–8 + packet number 1–4, STREAM frame 4–12, AEAD tag 16 |
| datagrams | 704–708 a MB | 10⁶ ÷ 1412–1422 |
| `sendmsg` | 29.3–29.5 a MB | datagrams ÷ 24 segments a call (`patched/quinn/src/connection.rs`, `MAX_TRANSMIT_SEGMENTS = 24`, `65 527 ÷ 1452` = 45 capped at 24) |
| ACKs received (`recvmsg`, AEAD opens) | none needed per byte; RFC 9000 §13.2.2 has the receiver "send an ACK frame after receiving at least two ack-eliciting packets": 352–354 a MB | the client's choice; the ACK-frequency extension that would let the server ask for fewer is not offered by a browser ([`../../CLIENTS.md`](../../CLIENTS.md) §ACK frequency, by browser) |
| AEAD seals, header protections | 704–708 each a MB | one each a packet |
| copies of a frame's bytes in the process | 1 | into the datagram, sealed in place; the reader's buffer is handed to quinn as `Bytes` ([`../transport-conclusions.md`](../transport-conclusions.md) §3, §4); the kernel's copy on `sendmsg` is the second, outside the process |
| wake-ups | one a `sendmsg` batch | an ACK opens the window, one task runs, one batch leaves |
| memory held a session | a bandwidth-delay product of unacknowledged bytes | loopback: under 0.1 MB; a phone's 50 Mbit at 100 ms: 0.63 MB (derived) |

The same bytes over TCP and TLS 1.3 (the WebSocket the server also speaks, and HTTP/2's carrier): 61 TLS records a MB
(16 384 bytes a record), so 61 seals against 704–708; segmentation, ACKs and retransmission in the kernel; one `write`
a record or fewer. **Theory: per MB, QUIC does in user space about 11.6× as many AEAD calls and handles every ACK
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
kernel side only where a NIC's TSO would not; no loss, no delay, so no recovery and a tiny window.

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
  question (WASTE-CLIENT), not this row's.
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
once. quinn lets a connection hold up to `send_window` bytes written and not yet acknowledged (*source*: `quinn-proto`
0.11.19 `TransportConfig::send_window`, "Maximum number of bytes to transmit to a peer without acknowledgment", default
`8 * STREAM_RWND`, 10 MB), and the pipeline writes each frame whole as soon as quinn takes it, so on a link slower than
the reader a fill can sit in the server up to that bound (*theory*). Its floor is the path's bandwidth-delay product plus
the frame being written: at 20 Mbit/s and 40 ms, 0.1 MB plus one frame.

`rows/memory.jsonl`: a server started for each visit (`FRESH=1`), its peak RSS above its RSS before the visit; the UDP
plane through `lab/scripts/link_impair.py --rate-kbit 20000 --delay-ms 20` (the relay's defaults otherwise, its queue
included, so it drops: retransmissions are SENT-BYTES' subject, not counted here). Arms in a Williams square: **WT**;
**L-on**, the lab-levers build as it is (the control for the build); **L-cwnd**, the same with
`--send-window-follows-cwnd` (the window before each frame is cwnd plus the series' two largest frames,
`docs/transport/link-conditions.md` §ASKAHEAD). 6 rounds on view, then 6 on exact. Predictions: WT and L-on hold 8–12 MB
above their start on both series (*theory*: the 10 MB bound reached by a fill longer than it); L-cwnd under 6 MB on exact
and under 4 MB on view. Refuted by WT under 5 MB, or L-cwnd within 25 % of L-on. The fill's time is recorded and not
quoted (a relay on a shared container; `ms` beside each row only to say no arm was starved).
