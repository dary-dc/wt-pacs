# Today against the ordered list, in theory

LIST-IN-THEORY, 2026-12-31. **Question:** by theory alone, where is the ordered list (`docs/queue/LIST-DESIGN/page.md`,
draft 6) better than today, where worse, and what decides each? **Decides:** whether the design stands without the
trial, and W's size (spec §4).

**Rule of evidence (the brief):** specifications, the QUIC library's documentation and source, our code as read, and
arithmetic shown. No figure from a model, a row or the trial supports a claim here; ORDERED-LIST-TRIAL's rows were not
opened. Labels: **quoted** (a source, verbatim), **read** (our code or the library's), **derived** (arithmetic shown
here, `regions.py`), **theory** (reasoning not reduced to a source or to arithmetic), **assumed** (a value chosen to
compute with, named where used).

**Sources.** RFC 9000 and RFC 9002 (rfc-editor.org text). quinn-proto 0.11.19 and quinn 0.11.11 from crates.io, the
versions `Cargo.lock` pins (the tree patches both; no patch touches what is read here but the build's own
`unsent-stream-bytes`). Today: `claude/release-v0` at `8f4e57e668` (`client/transport/downloader.js`,
`server/src/transport/link.rs`, `docs/WIRE.md`). The list: `claude/ordered-list` at `2b7c5af0da`
(`server/src/transport/tuning.rs`, `docs/WIRE.md` §The list). Arithmetic: [`regions.py`](regions.py), its output
[`regions.txt`](regions.txt).

## 1 · The two designs as quantities

| symbol | meaning | today | the list |
| --- | --- | --- | --- |
| R | the link's rate at its slowest hop | | |
| m | the shortest round trip | | |
| a | the receiver's acknowledgement delay, ≤ max_ack_delay | 25 ms bound (quoted below) | same |
| F | one frame's bytes | 50 KB to 5 MB | same |
| k | frames asked at once by the page | **4** (`askDepth`, read) | none: the whole list, at most D |
| D | the window the page keeps decoded | 15 for `dbts_b1` (spec §6) | same |
| L | unsent bytes under which the server writes the next frame | none | **64 KiB** (`SHALLOW_SEND_BUFFER`, read) |
| W | quinn's send window: bytes written and not yet freed, all streams | **10 MB** (quinn's default, read) | **2 MiB** (`UNDER_WAY`, read) |
| C | the congestion controller's window | the controller's | same |
| Q | the network queue: bytes sent and waiting at the slowest hop | ≤ what the controller and W leave | same |
| t_r | the server's time to wake and read the next frame | | 1 ms poll (read); the read **assumed** ahead |

**Read, quinn-proto `config/transport.rs`:** `send_window: (8 * STREAM_RWND).into()`, with
`STREAM_RWND = MAX_STREAM_BANDWIDTH / 1000 * EXPECTED_RTT` = 12 500 000 B/s ÷ 1000 × 100 ms = 1.25 MB, so 10 MB.
Its documentation, **quoted**: "Maximum number of bytes retained from application writes across all streams of a
connection. Acknowledged data continues to count against this limit until its storage is released." The release's
server sets none (`main.rs` `send_window: None`, read), so today's W is 10 MB.

**Today is two modes (read, `downloader.js` `serveWant`).** *Asks:* while anything is owed, the page keeps at most
four `request_frame`s owed (`unsent.slice(0, askDepth - owed)`); a fifth is sent only when one has landed whole. The
server ranks asks in the order they came (`take_ask_priority`, "earlier asks above later ones"), so the four are
sent one after another. *Fill:* when nothing is owed and the window's next unsent frames ascend four or more, the page
sends one `stream_frames`, and the server writes the run as fast as W lets it. An ask during a fill ends the fill at
the next frame (WIRE.md §An ask during a fill) and **outranks every fill byte not yet sent** (`link.rs`
`take_ask_priority`: "Above every fill's rank (≤ 0)"). quinn's `set_priority`, **quoted**: "Locally buffered data from
streams with higher priority will be transmitted before data from streams with lower priority."

**The list (read, spec §4 and the build).** The page sends the whole list at every change; the server writes, whole,
the first listed frame not written, while unsent < L and under way < W, each frame's body handed in 64 KiB pieces;
every frame ranks below the last written.

**Who paces, and who answers for what.** RFC 9002 §7.7, **quoted**: "A sender SHOULD pace sending of all in-flight
packets based on input from the congestion controller." In both designs the only pacer in that sense is quinn's
("A simple token-bucket pacer", `connection/pacing.rs`, read), fed by the controller. What differs is who decides
*what is written and when*:

| | decides what is under way | answers for |
| --- | --- | --- |
| today, asks | the page: four frames | the order (it asks in order), the bound on what is ahead of a new frame (four frames) |
| today, fill | the server, up to W = 10 MB | order by rank; nothing bounds what is ahead but W and the controller |
| the list | the server: L in its buffer, W under way | order (rule 1), a full link (2), once (3), the wait after a jump (4) |
| the controller, both | how fast written bytes leave, so the network queue Q | rate and loss; not order, not what the page wants |

**Are today's four asks pacing or flow control? Neither, by the specifications' words (theory).** Pacing is the
sender spreading packets in time from the controller's input (§7.7 above); the asks space nothing in time and see no
controller. Flow control is, RFC 9000 §4, **quoted**: "Receivers need to limit the amount of data that they are
required to buffer, in order to prevent a fast sender from overwhelming them or a malicious sender from consuming a
large amount of memory." The asks do limit what the server sends unasked, which is flow control's purpose, but they
count frames, not bytes, are released only when the page's code has the whole frame, and what the design relies on
them for is not the page's memory but a bound on what is ahead of the next ask. They are **a request window**: a
pipelining depth of four, as an application keeps when it can only ask and wait. The QUIC flow control proper (the
browser's MAX_DATA and MAX_STREAM_DATA) is the same in both designs; the browser's values are **not read** here.

## 2 · Formulas

All waits are from the reader's gesture at the page to the new frame's last byte at the page, the link busy from
gesture to arrival, the frame being written when the gesture comes half sent (its remainder uniform in [0, F], so F/2
on average). R_t = min(R, W_t ÷ (m + a)) and R_l = min(R, (W_l − 2 × 64 KiB) ÷ (m + a), L ÷ t_r) are the rates each
can hold (§2.5). Q_t and Q_l are the network queues each leaves (§2.8). **Derived** unless marked.

1. **A jump right after a move, and the stop after a scroll that outruns the link** (today in its asks mode, four owed):
   * today: F/2 ÷ R_t + max(3F ÷ R_t, m + t_r) + F ÷ R_t. The new frame is asked when the first owed lands, then waits
     behind the other three, or for its ask's round trip if they are shorter.
   * the list: m + t_r + (F/2 + max(L, Q_l)) ÷ R_l + F ÷ R_l. The list goes at once; ahead of its frame are the rest of
     the frame being written and L in the buffer, or, under a controller that fills the network queue, that queue
     (then bytes leave the buffer at once and the buffer is near empty).
   * **The list wins by about 3F ÷ R − m** wherever three frames outlast a round trip; where they do not, today's
     asks wait only their round trip and the two tie, the list behind by L ÷ R.
2. **A jump at rest, while the window fills** (today in its fill mode):
   * today: m + t_r + Q_t ÷ R_t + F ÷ R_t: the ask passes every unsent fill byte and waits only for what has left quinn.
   * the list: as in 1.
   * **The list loses (F/2 + L) ÷ R** under a controller that keeps no queue: it finishes the frame it writes, where
     today's ask passes it. That is the spec's "what finishing costs" (§4), paid against today's fill, not against
     today's asks. Under a controller that fills the network queue the list gains (Q_t − Q_l) ÷ R against it.
3. **A turn back.** Both deliver in order (today: asks ranked by arrival, fills by sequence; the list: first written,
   first sent), so a frame passed after it landed is a paint from memory in both. **Tie.** One case differs: after a
   scroll that outran the link, today's four owed frames are served whatever the reader does, and they are the
   frames just passed; a turn back onto one of them finds it landed. The list wrote none of them, so that turn back is
   a jump, m + t_r + (F/2 + L + F) ÷ R_l. It comes after a stop the list won by about 3F ÷ R, so the gesture as a whole
   still favours the list wherever 1 does.
4. **The opening fill**, D frames: today D·F ÷ R_t + m, the list D·F ÷ R_l + m (the same slow start in both, left
   out). **Tie wherever R_l = R_t = R**; the list slower where its W binds (2.5). A scroll *during* the opening fill is
   case 2 at its first step (the list behind by (F/2 + L) ÷ R) and case 1 from its second (today's four owed asks).
5. **The link's idle time** (a fraction of R left unused):
   * today, asks: idle when 3F < R (m + t_r): the rate is k F ÷ (F ÷ R + m + t_r).
   * today, fill: idle when R (m + a) > W_t: a ceiling of 10 MB ÷ (m + a).
   * the list: idle when R (m + a) > W_l − 2 × 64 KiB (quinn frees a written chunk only when it is acknowledged whole, and
     L may be in the buffer), or when R t_r > L. Ceilings: (W_l − 128 KiB) ÷ (m + a) and L ÷ t_r = 524 Mbit/s at t_r = 1 ms.
   * RFC 9000 §18.2 for a, **quoted**: "If this value is absent, a default of 25 milliseconds is assumed." And §13.2.2,
     **quoted**: "A receiver SHOULD send an ACK frame after receiving at least two ack-eliciting packets." So at any
     rate that fills two packets in under 25 ms the acknowledgement comes sooner; a = 25 ms is the bound, used
     throughout as the worst case.
6. **Bytes never looked at, per jump, at most:** today's asks 4F (the owed frames, served whatever follows); today's
   fill every fill byte written and not yet sent, up to W_t = 10 MB (the fill ends, but no frame written is taken back:
   `CancelFrames` was removed, WIRE.md, read); the list F + max(L, Q_l) ≤ F + W_l. Today's fill also **sends frames
   twice**: a frame the ended fill had written and the page re-asks (`ended.delete(head)` then `ask`, read) crosses
   twice; the list cannot (rule 3, the server's bit per frame, read).
7. **What a session commits the server to (read and derived).** Memory: quinn retains up to W of written bytes
   (quoted above), and each frame's body is one pooled buffer held until acknowledged (WIRE.md §The send path), so a
   session holds about W plus the frames being read. Today ≤ 10 MB + the reads in hand (up to `TILE_SLOTS` 4 at once,
   WIRE.md); the list ≤ 2 MiB + the frame being written and the one read ahead. **A thousand sessions**, every one full,
   2 MB frames: today ≤ 10 GB + 8 GB, the list ≤ 2.1 GB + 4 GB. State: today a planner holding up to `ASKS_AHEAD` 8
   asks; the list the newest list (a few ranges, 35 to 91 bytes a message at D = 15, spec §3) and one bit per frame of
   the series (2 000 frames: 250 bytes). Reads from disk: today's fill reads up to W ahead of the reader; the list one
   frame ahead.
8. **The controller.** The network queue a controller builds, with W the only other bound, is
   Q = min(B, W − R m), B the network's buffer.
   * **Cubic with a long network queue** fills B until loss. Today's fill: Q_t = min(B, 10 MB − R m), so W_t binds
     only above R = 10 MB ÷ (m + b) when B holds b seconds; today's asks: the owed frames are ahead wherever they sit,
     so the queue adds nothing to formula 1. The list: Q_l = min(B, 2 MiB − R m). **What is lost:** Q_l ÷ R at every
     jump: with b = 725 ms (the spec's c725), up to 725 ms below 22 Mbit/s at m = 40 ms, where B and not W binds;
     above, (2 MiB − R m) ÷ R, 128 ms at 100 Mbit/s.
   * **A BBR that keeps a short queue** sets Q itself, below what either W leaves; the same Q in both designs, so it
     cancels from every difference above and the signs are those of the perfect controller. Its size is **not read**
     here.
   * **A perfect controller** keeps C = R m, Q = 0: every formula with Q = 0. **Is any limit still needed?** L is
     (theory): without it the server writes the whole list into quinn's buffer, and a newer list could not be
     served first without changing ranks, which the spec refuses (§4, first written first sent). W is not needed for
     the wait (in flight is C = R m), only as a bound on memory when the controller is not perfect.

## 3 · By link and frame

`regions.txt` holds the four grids: 5 to 1 000 Mbit/s, 10 to 200 ms, 50 KB to 5 MB, the two jumps of §2.1 and §2.2,
each with no queue and under Cubic with b = 725 ms. A cell is `+` (the list faster by more than 10 % of today's wait or
20 ms), `=` or `−`. t_r = 1 ms and a = 25 ms **assumed**. The regions, **derived**:

| case | the list wins | ties | loses |
| --- | --- | --- | --- |
| §2.1, no queue or a short one | 3F ÷ R > m + 0.1 s or so: every frame of 200 KB and more below 100 Mbit/s; 2 MB and 5 MB to 200 Mbit/s at every m; by 3F ÷ R − m (2 MB, 20 Mbit/s: 2.35 s) | 50 KB above 20 Mbit/s; any frame where 3F ÷ R ≈ m | where W_l binds: R (m + a) > 1.9 MiB: from 200 Mbit/s at 100 to 200 ms, from 500 Mbit/s at 50 ms; by up to 0.56 s (5 MB, 1 000 Mbit/s, 200 ms); and 50 KB on slow long links, by L ÷ R (66 ms at 5 Mbit/s, 200 ms) |
| §2.1, Cubic, b = 725 ms | 500 KB and more below 20 Mbit/s, 1 MB and more to 200 Mbit/s | 50 KB above 200 Mbit/s | **small frames on every link to 200 Mbit/s**: 50 KB loses 0.03 to 0.73 s, 500 KB 0.03 to 0.27 s from 20 Mbit/s: the list keeps the network queue full, today's four asks hold it at 4F |
| §2.2, no queue or a short one | nowhere | 50 KB above 50 Mbit/s, 500 KB above 200 Mbit/s at short m | **everywhere else, by (F/2 + L) ÷ R**: 2 MB loses 1.7 s at 5 Mbit/s, 0.43 s at 20, 85 ms at 100; and more where W_l binds |
| §2.2, Cubic, b = 725 ms | 50 Mbit/s to 500 Mbit/s for every frame, by (Q_t − Q_l − F/2) ÷ R: up to 0.6 s at 100 Mbit/s | 50 KB below 20 Mbit/s, where B binds both | below 20 Mbit/s for 500 KB and more, by F/(2R) (B binds both); long fast links, where W_l binds |

So the list's gain is against today's **asks**, large and on every slow or middle link for frames of 200 KB and more;
its loss is against today's **fill**, the half frame it finishes, on every link, and against the asks' bound on the
network queue under Cubic for small frames.

## 4 · W

**What keeps the link full (derived):** W ≥ R (m + a) + 2 × 64 KiB. In MB:

| R | m = 10 ms | 40 ms | 100 ms | 200 ms |
| --- | --- | --- | --- | --- |
| 5 Mbit/s | 0.15 | 0.17 | 0.21 | 0.27 |
| 20 Mbit/s | 0.22 | 0.29 | 0.44 | 0.69 |
| 100 Mbit/s | 0.57 | 0.94 | 1.69 | 2.94 |
| 300 Mbit/s | 1.44 | 2.57 | 4.82 | 8.57 |
| 1 000 Mbit/s | 4.51 | 8.26 | 15.76 | 28.26 |

**What W adds (derived):** under a controller that fills the network queue, every byte of W over R m waits in it:
(W − R m) ÷ R at every jump, up to the network's buffer. For 2 MiB: 3.3 s at 5 Mbit/s, 0.8 s at 20, 0.13 s at 100
(m = 40 ms); for 4 MiB twice that. Under a controller that keeps no queue W over R (m + a) is never reached and
costs nothing but the memory it allows.

**A fixed W cannot be right on every link (derived):** it must be at least 28 MB for 1 000 Mbit/s at 200 ms, and every
byte of it over 0.2 MB is queue at 5 Mbit/s under Cubic. 2 MiB fills the link to 242 Mbit/s at 40 ms and 70 Mbit/s at
200 ms, and at 5 Mbit/s lets Cubic queue 3.3 s, where today's asks let it queue 4F (0.3 s for 50 KB frames). 4 MiB
moves both ends by two.

**A W the server sets from what it can read at no patch (read, then theory).** quinn exposes, without a patch,
`Connection::stats()` with `path.min_rtt`, `path.rtt`, `path.cwnd`, `path.lost_bytes` and `udp_tx.bytes`
(quinn-proto `connection/stats.rs`, read), and `set_send_window` (read; today's `send_window_follows_cwnd` lab lever
uses it). `min_rtt` is, **quoted**, the "Minimum RTT registered so far for this estimator". Candidate:
W = max(W_0, 2 R̂ (min_rtt + a) + 2 × 64 KiB), R̂ the rate acknowledged over the last round trip. *Theory:* the factor
2 lets W double each round trip until the link is full, as slow start does; under Cubic min_rtt stays the base round
trip, so Q ≤ R (m + 2a): about one round trip of queue, on every link, where the fixed W leaves seconds on a slow one.
*Its fault:* min_rtt is the connection's lifetime minimum; if the path's round trip grows to m′, the rate falls to
2 R (m + a) ÷ (m′ + a), so it holds the link full while m′ ≤ 2m + a and below that shrinks W each round, to W_0. The
floor W_0 (2 MiB, today's build) bounds that loss to the fixed design's. One following `path.cwnd` (the lab lever)
grows with Cubic's queue and bounds nothing. **The spec's §4 says such a limit "needs a patch and leaves the link idle
once the round trip lengthens"; by the source, it needs no patch, and the idle case is bounded by its floor.** A
proposal, not a decision: it is a rule with two inputs, and the spec's rule 6 asks a new state be shown the only
way. What decides it: whether the deployed controller keeps a short queue on every reader's link (then W only needs
to be big, and 4 MiB or more costs nothing), or Cubic is a case the product must serve (then a fixed W is wrong at
one end or the other).

**On a fast long link** (1 000 Mbit/s, 200 ms): today's fill holds 10 MB ÷ 0.225 s = 356 Mbit/s, the list 70 Mbit/s
at 2 MiB, 145 at 4 MiB: the opening fill of D = 15 frames of 2 MB takes 0.9 s today and 3.6 s with the list (derived,
§2.4). The list loses there by W alone, not by its order.

## 5 · What would refute each claim

For the trial's reader; signs and sizes **derived** from §2 at the stated link, a = 25 ms, t_r = 1 ms, under a
controller that keeps a short queue unless named. "Refuted" if the sign is wrong or the size off by more than half.

| # | gesture, link, frame | prediction, the list − today | refutes it |
| --- | --- | --- | --- |
| P1 | stop after a fast scroll; 20 Mbit/s, 40 ms; 2 MB | **−2.3 s** (3.60 → 1.27 s) | the list not faster by 1.2 s or more |
| P2 | jump at rest while the window fills; same | **+0.43 s** (0.84 → 1.27 s) | the list faster, or slower by more than 0.65 s |
| P3 | turn back onto a frame landed before the turn; any link | **0** (both paint from memory) | either waits on the wire |
| P4 | stop after a fast scroll; Cubic, b = 725 ms, 20 Mbit/s, 40 ms; 50 KB | **+0.7 s** (the queue the list keeps full) | a tie |
| P5 | opening fill of 15 frames; 1 000 Mbit/s, 200 ms; 2 MB | **+2.8 s** (0.9 → 3.6 s; W binds) | the list as fast as today |
| P6 | a scroll during the opening fill; any link | the list sends no frame twice; today does | the list sends one twice |
| P7 | a jump at rest, a controller that keeps no queue, 5 MB, 100 Mbit/s | **+0.21 s** ((F/2 + L) ÷ R) | a tie |

## 6 · Against the models (last, and apart)

*(next)*
