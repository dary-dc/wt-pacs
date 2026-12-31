# Today against the ordered list, in theory

LIST-IN-THEORY, 2026-12-31. **Question:** by theory alone, where is the ordered list (`docs/queue/LIST-DESIGN/page.md`,
draft 6) better than today, where worse, and what decides each? **Decides:** whether the design stands without the
trial, and W's size (spec §4).

**Fixed 2026-12-31 (LIST-IN-THEORY-FIX)** for [`LIST-IN-THEORY-REVIEW/findings.md`](../LIST-IN-THEORY-REVIEW/findings.md),
in place, each change marked *(fix, B1)* and so on: B1 in §7, the owner's explanation and proposed line 4; B2 in §4,
§7, P5 and proposed line 3; m1 in §2, §2.5, §4 and `regions.py`; m2 in §2.6 to §2.8, §3 and A6; m3 in §4 and proposed
line 3; m4 in §1 and §3; m5 in §2 and §6. The formulas of §1 to §5 stand; §3's cells move only where `regions.py`
moved with m1 and m2. §8 shows each changed figure with its arithmetic.

**Rule of evidence (the brief):** specifications, the QUIC library's documentation and source, our code as read, and
arithmetic shown. No figure from a model, a row or the trial supports a claim here; ORDERED-LIST-TRIAL's rows were not
opened. Labels: **quoted** (a source, verbatim), **read** (our code or the library's), **derived** (arithmetic shown
here, `regions.py`), **theory** (reasoning not reduced to a source or to arithmetic), **assumed** (a value chosen to
compute with, named where used).

**Sources.** RFC 9000 and RFC 9002 (rfc-editor.org text). quinn-proto 0.11.19 and quinn 0.11.11 from crates.io, the
versions `Cargo.lock` pins. The tree patches both (`patches/`, read); two touch what is read here *(fix, m4)*:
`requeue-on-priority` (`set_priority` on a queued stream moves it to its new rank) and `held-ack-no-rtt` (no RTT
sample from an acknowledgement held past a PTO, so min_rtt). Neither changes a result here (theory): the first makes a
rank set on a queued stream take effect, as §1 assumes; the second drops only samples the formulas, with no loss and
no outage, do not have. The build adds `unsent-stream-bytes`. Today: `claude/release-v0` at `8f4e57e668` (`client/transport/downloader.js`,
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
on average). That half is the part not yet handed to quinn; bytes already written are in Q or in flight *(fix, m5)*.
R_t = min(R, (W_t − F) ÷ (m + a)), the low end of today's ceiling *(fix, m1)*, and R_l = min(R, (W_l − 2 × 64 KiB) ÷ (m + a), L ÷ t_r) are the rates each
can hold (§2.5). Q_t and Q_l are the network queues each leaves (§2.8). **Derived** unless marked.

1. **A jump right after a move, and the stop after a scroll that outruns the link** (today in its asks mode, four owed):
   * today: F/2 ÷ R_t + max(3F ÷ R_t, m + t_r) + F ÷ R_t. The new frame is asked when the first owed lands, then waits
     behind the other three, or for its ask's round trip if they are shorter.
   * the list: m + t_r + (F/2 + max(L, Q_l)) ÷ R_l + F ÷ R_l. The list goes at once; ahead of its frame are the rest of
     the frame being written and L in the buffer, or, under a controller that fills the network queue, that queue
     (then bytes leave the buffer at once and the buffer is near empty).
   * **The list wins by about 3F ÷ R − m** wherever three frames outlast a round trip; where they do not, today's
     asks wait only their round trip and the two tie, the list behind by L ÷ R.
   * **Today is in this mode only while the reader outruns the link** (theory, from `serveWant`): the four stay owed
     only if the reader moves on before F ÷ R has passed. Where frames land faster than the reader steps (50 KB at
     20 Mbit/s: 20 ms), nothing is owed at the stop and today is in its fill mode: case 2.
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
   * today, fill: idle when R (m + a) passes what is in flight, W_t − F to W_t: each body is one chunk (`link.rs`
     `write_frame`, WIRE.md §The send path) and quinn frees a chunk only when the acknowledged prefix passes its end
     (`send_buffer.rs` `ack`, read), so a ceiling between (W_t − F) ÷ (m + a) and W_t ÷ (m + a) *(fix, m1)*.
   * the list: idle when R (m + a) > W_l − 2 × 64 KiB (quinn frees a written chunk only when it is acknowledged whole, and
     L may be in the buffer), or when R t_r > L. Ceilings: (W_l − 128 KiB) ÷ (m + a) and L ÷ t_r = 524 Mbit/s at t_r = 1 ms.
   * RFC 9000 §18.2 for a, **quoted**: "If this value is absent, a default of 25 milliseconds is assumed." And §13.2.2,
     **quoted**: "A receiver SHOULD send an ACK frame after receiving at least two ack-eliciting packets." So at any
     rate that fills two packets in under 25 ms the acknowledgement comes sooner; a = 25 ms is the bound, used
     throughout as the worst case.
6. **Bytes never looked at, per jump, at most:** today's asks 4F (the owed frames, served whatever follows); today's
   fill every fill byte written and not yet sent, up to min(W_t, D·F): the fill writes only the window's unsent run
(`serveWant`, `unsent.slice(0, inRun)`, read), 750 KB of 50 KB frames at D = 15, W_t binding only for frames over 667 KB *(fix, m2)*
   (the fill ends, but no frame written is taken back:
   `CancelFrames` was removed, WIRE.md, read); the list F + max(L, Q_l) ≤ F + W_l. Today's fill also **sends frames
   twice**: a frame the ended fill had written and the page re-asks (`ended.delete(head)` then `ask`, read) crosses
   twice; the list cannot (rule 3, the server's bit per frame, read). The list at rest lists at most D frames, so it
   too writes at most min(W_l, D·F) ahead *(fix, m2)*.
7. **What a session commits the server to (read and derived).** Memory: quinn retains up to W of written bytes
   (quoted above), and each frame's body is one pooled buffer held until acknowledged (WIRE.md §The send path), so a
   session holds about W plus the frames being read. Today ≤ 10 MB + the reads in hand (up to `TILE_SLOTS` 4 at once,
   WIRE.md); the list ≤ 2 MiB + the frame being written and the one read ahead. Below W, what a fill holds is
   min(W, D·F) in both *(fix, m2)*. **A thousand sessions**, every one full,
   2 MB frames: today ≤ 10 GB + 8 GB, the list ≤ 2.1 GB + 4 GB. State: today a planner holding up to `ASKS_AHEAD` 8
   asks; the list the newest list (a few ranges, 35 to 91 bytes a message at D = 15, spec §3) and one bit per frame of
   the series (2 000 frames: 250 bytes). Reads from disk: today's fill reads up to min(W_t, D·F) ahead of the reader
   *(fix, m2)*; the list one frame ahead.
8. **The controller.** The network queue a controller builds, with W the only other bound, is
   Q = min(B, W − R m), B the network's buffer; at rest W is min(W, D·F) in both designs, D an input *(fix, m2)*.
   * **Cubic with a long network queue** fills B until loss. Today's fill: Q_t = min(B, 10 MB − R m), so W_t binds
     only above R = 10 MB ÷ (m + b) when B holds b seconds; today's asks: the owed frames are ahead wherever they sit,
     so the queue adds nothing to formula 1. The list: Q_l = min(B, 2 MiB − R m). **What is lost:** Q_l ÷ R at every
     jump: with b = 725 ms (the spec's c725), up to 725 ms below 22 Mbit/s at m = 40 ms, where B and not W binds;
     above, (2 MiB − R m) ÷ R, 128 ms at 100 Mbit/s. At rest, small frames cap both queues at D·F − R m: for 50 KB
     frames 750 KB, so where B·R passes that, both designs hold the same queue *(fix, m2)*.
   * **A BBR that keeps a short queue** of q seconds sets Q = q R itself, below what either W leaves, the same in both
     designs. It cancels from case 2. In case 1 it does not: today's queue is made of its own owed frames, already
     counted, while the list's adds q to its wait. So the list's gain in case 1 shrinks by q; the signs are otherwise
     those of the perfect controller. q is **not read** here.
   * **A perfect controller** keeps C = R m, Q = 0: every formula with Q = 0. **Is any limit still needed?** L is
     (theory): without it the server writes the whole list into quinn's buffer, and a newer list could not be
     served first without changing ranks, which the spec refuses (§4, first written first sent). W is not needed for
     the wait (in flight is C = R m), only as a bound on memory when the controller is not perfect.

## 3 · By link and frame

`regions.txt` holds the four grids (rerun 12-31 with m1 and m2, D = 15): 5 to 1 000 Mbit/s, 10 to 200 ms, 50 KB to 5 MB, the two jumps of §2.1 and §2.2,
each with no queue and under Cubic with b = 725 ms. A cell is `+` (the list faster by more than 10 % of today's wait or
20 ms), `=` or `−`. t_r = 1 ms and a = 25 ms **assumed**. The regions, **derived**:

| case | the list wins | ties | loses |
| --- | --- | --- | --- |
| §2.1, no queue or a short one | 3F ÷ R > m + 0.1 s or so: every frame of 200 KB and more below 100 Mbit/s; 2 MB and 5 MB to 200 Mbit/s at every m; by 3F ÷ R − m (2 MB, 20 Mbit/s: 2.35 s) | 50 KB above 20 Mbit/s; any frame where 3F ÷ R ≈ m | where W_l binds: R (m + a) > 1.9 MiB: from 200 Mbit/s at 100 to 200 ms, from 500 Mbit/s at 50 ms, frames to 2 MB; by up to 0.27 s (2 MB, 500 to 1 000 Mbit/s, 200 ms); 5 MB ties there, today's own ceiling W_t − F binding too *(fix, m1)*; and 50 KB on slow long links, by L ÷ R less what three frames outlast the round trip, 3F ÷ R − m − t_r: 66 ms at 5 Mbit/s, 200 ms (105 − 39 ms) *(fix, m4)* |
| §2.1, Cubic, b = 725 ms | 500 KB and more below 20 Mbit/s, 1 MB and more to 200 Mbit/s | 50 KB above 200 Mbit/s | **small frames, if the reader outruns them, on every link to 200 Mbit/s**: 50 KB loses 0.03 to 0.73 s, 500 KB 0.03 to 0.27 s from 20 Mbit/s: the list keeps the network queue full, today's four asks hold it at 4F. A reader rarely outruns a 50 KB frame (20 ms at 20 Mbit/s); where it does not, the case is §2.2's |
| §2.2, no queue or a short one | nowhere | 50 KB above 50 Mbit/s, 500 KB above 200 Mbit/s at short m | **everywhere else, by (F/2 + L) ÷ R**: 2 MB loses 1.7 s at 5 Mbit/s, 0.43 s at 20, 85 ms at 100; and more where W_l binds |
| §2.2, Cubic, b = 725 ms | 50 to 200 Mbit/s for 500 KB and more (500 Mbit/s at short m; 5 MB at 50 Mbit/s ties below 200 ms); 200 KB at 50 Mbit/s, at 100 Mbit/s to m = 100 ms, at 200 Mbit/s to 50 ms; by (Q_t − Q_l − F/2) ÷ R: up to 0.6 s at 100 Mbit/s | **50 KB on every link**: D·F = 750 KB caps both queues *(fix, m2)*; 200 KB at 10 to 20 Mbit/s | below 20 Mbit/s for 200 KB and more (5 Mbit/s) and 500 KB and more, by F/(2R) (B or D·F binds both); long fast links, where W_l binds |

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
(W − R m) ÷ R at every jump, up to the network's buffer. For 2 MiB, where the network holds 2 MB: 3.3 s at
5 Mbit/s, 0.8 s at 20, 0.13 s at 100 (m = 40 ms); for 4 MiB twice that. At c725 the network caps it at 0.725 s *(fix, m3)*. Under a controller that keeps no queue W over R (m + a) is never reached and
costs nothing but the memory it allows.

**A fixed W cannot be right on every link (derived):** it must be at least 28 MB for 1 000 Mbit/s at 200 ms, and every
byte of it over 0.2 MB is queue at 5 Mbit/s under Cubic. 2 MiB fills the link to 242 Mbit/s at 40 ms and 70 Mbit/s at
200 ms, and at 5 Mbit/s lets Cubic queue 3.3 s where the network holds 2 MB *(fix, m3)*, where today's asks let it queue 4F (0.3 s for 50 KB frames). 4 MiB
moves both ends by two.

**A W the server sets from what it can read at no patch (read, then theory).** quinn exposes, without a patch,
`Connection::stats()` with `path.min_rtt`, `path.rtt`, `path.cwnd`, `path.lost_bytes` and `udp_tx.bytes`
(quinn-proto `connection/stats.rs`, read), and `set_send_window` on a live connection (read; the lab's
`send_window_follows_cwnd` uses it). `min_rtt` is, **quoted**, the "Minimum RTT registered so far for this estimator".
Candidate: W = max(W_0, 2 R̂ (min_rtt + a) + 2 × 64 KiB), R̂ the bytes sent less those lost over the last round trip.
*Theory:* the factor 2 lets W double each round trip until the link is full, as slow start does; under Cubic min_rtt
stays the base round trip, so Q ≤ R (m + 2a), about one round trip of queue on every link.
*Its faults:* (1) min_rtt never rises; if the round trip grows to m′, the rate falls to 2 R (m + a) ÷ (m′ + a), so the
link stays full while m′ ≤ 2m + a and below that W shrinks each round to W_0. (2) So W_0 decides: a floor of 2 MiB
keeps the fixed design's idle bound and also its queue on a slow link (3.3 s at 5 Mbit/s where the network holds
2 MB, *fix, m3*), so it gains only on fast
links; a floor of 0.2 MB bounds the slow link's queue and idles a link whose round trip has more than doubled. No
floor does both; a minimum that expires, as BBR keeps one, would, and is more code. One following `path.cwnd` grows
with Cubic's queue and bounds nothing.
**What decides W: derived from a stated bound** *(fix, B2; it said "as large as memory allows: 4 MiB", no bound
stated)*. Under a controller that keeps a short queue the server writes only while unsent < L, so under way is at most
C + L + a piece: a W over R (m + a) is never reached and bounds memory only. **The bound stated: a session commits the
server to no more than today** (§2.7: today ≤ W_t + the reads in hand; the list ≤ W + two frames). So **W = 10 MB**,
today's W and quinn's default: a thousand full sessions with 2 MB frames hold at most 14 GB against today's 18 GB, and
the list's ceiling (W − 128 KiB) ÷ (m + a) is at or above today's (W_t − F) ÷ (m + a) on every link, 351 Mbit/s at
200 ms against today's 284 to 356 (`regions.txt`, W table). It removes §7's loss (b) up to today's own ceiling; 2 MiB
idles the link from 70 Mbit/s at 200 ms, 4 MiB from 144. **Its cost is under Cubic with a long network queue:** there
W = 10 MB queues as today's fill does (at rest both ≤ min(B, min(W, D·F) − R m)), so §2.2's gain under Cubic goes and
the list loses F/(2R) there as with no queue, and §2.1's small-frame loss grows on middle links up to the network's
buffer. A W under 10 MB trades the fast long links for a shorter Cubic queue; choosing one names a budget, of memory
or of queue, which is the owner's. The rate rule above would serve both, with fault (1).

**On a fast long link** (1 000 Mbit/s, 200 ms): today's fill holds (10 − 2) MB to 10 MB ÷ 0.225 s = 284 to
356 Mbit/s with 2 MB frames *(fix, m1)*, the list 70 Mbit/s at 2 MiB, 144 at 4 MiB, 351 at 10 MB: the opening fill of
D = 15 frames of 2 MB takes 0.88 to 1.04 s today and 3.63, 1.86 and 0.88 s with the list (derived, §2.4, §8). The list
loses there by W alone, not by its order.

## 5 · What would refute each claim

For the trial's reader; signs and sizes **derived** from §2 at the stated link, a = 25 ms, t_r = 1 ms, under a
controller that keeps a short queue unless named. "Refuted" if the sign is wrong or the size off by more than half.

| # | gesture, link, frame | prediction, the list − today | refutes it |
| --- | --- | --- | --- |
| P1 | stop after a fast scroll; 20 Mbit/s, 40 ms; 2 MB | **−2.3 s** (3.60 → 1.27 s) | the list not faster by 1.2 s or more |
| P2 | jump at rest while the window fills; same | **+0.43 s** (0.84 → 1.27 s) | the list faster, or slower by more than 0.65 s |
| P3 | turn back onto a frame landed before the turn; any link | **0** (both paint from memory) | either waits on the wire |
| P4 | stop after a flick faster than one frame each 20 ms; Cubic, b = 725 ms, 20 Mbit/s, 40 ms; 50 KB | **+0.7 s** (the queue the list keeps full; today's owed asks hold it at 4F) | a tie, with four asks owed at the stop |
| P5 | opening fill of 15 frames; 1 000 Mbit/s, 200 ms; 2 MB | at the build's 2 MiB **+2.6 to +2.8 s** (0.88–1.04 → 3.63 s; W binds); at W = 10 MB **0** (0.88 s) *(fix, m1, B2)* | at 2 MiB the list as fast as today; at 10 MB the list slower by 0.2 s or more |
| P6 | a scroll during the opening fill; any link | the list sends no frame twice; today does | the list sends one twice |
| P7 | a jump at rest, a controller that keeps no queue, 5 MB, 100 Mbit/s | **+0.21 s** ((F/2 + L) ÷ R) | a tie |

## 6 · Against the models (last, and apart)

Read after §1 to §5 were pushed (`96374254e6`): `docs/queue/LIST-TWO-GAINS/page.md` and
`docs/queue/LIST-UNDER-WAY-LIMIT/page.md` on the ledger. Their figures are a model's, quoted for the comparison only.
Four places of §1 to §5 changed after that reading (`96374254e6..de1a392b7d`) *(fix, m5)*: §2.1's condition for
today's asks mode, §2.8's BBR case, §3's row for §2.1 under Cubic, and §4's rule from the rate with "What decides W".

| # | the model says | the theory says | whose fault |
| --- | --- | --- | --- |
| A1 | the list with the shallow buffer gains 1.3 to 2.6 s on a stop at 20 Mbit/s, 2 MB (LIST-TWO-GAINS §7) | 3F ÷ R − m: 2.5 s for 2.1 MB at 40 ms | **agree**; the low end is JUMPS, where today owes three, not four (their §1) |
| A2 | at c725q (103 Mbit/s, a 51 ms queue) the gain is 0.1 to 0.3 s | 3F ÷ R − m − q: 0.43 s with four owed | **the theory's scope**: at 0.17 s a frame the reader outruns the link by little, so fewer than four are owed at the stop (§2.1, the mode's condition, added after this reading) |
| A3 | a fixed window of 2 MiB takes c725's Cubic stops to c725q's, 4 MiB adds about 0.17 s (569 against 400 ms, LIST-UNDER-WAY-LIMIT §7) | (4 − 2) MiB ÷ 103 Mbit/s = 0.16 s more queue | **agree** |
| A4 | 2 MB is the smallest window with no idle cell, 1 MB idles after the round trip triples | W ≥ R (m + a) + 2 × 64 KiB: 1.46 MB at c725 × 3 | **agree** |
| A5 | the list is never behind today on a gesture, under Cubic included | behind on small frames under Cubic, if the reader outruns them, by up to 0.7 s on a slow link (§3) | **neither**: the models ran Cubic only at 103 Mbit/s, where W binds and the case is small; and a reader outruns 50 KB frames rarely (§2.1). The models' scope, and the theory's first statement, corrected in §2.1 and §3 before this page was done |
| A6 | today's fill writes up to the send window ahead, fitted at 6 to 8 MB (3 MB on small frames), where quinn's is 10 MB | 10 MB, quinn's default | **the theory's omission**: the browser's flow-control credit, which LIST-TWO-GAINS §6 names as the candidate ("Chromium raises as the connection runs", not read there either), caps today's fill below W_t. So today's fill queue under Cubic, and the list's gain against it in §2.2, are smaller than §3 gives where that credit is under 10 MB. A second candidate, read from code *(fix, m2)*: the fill writes only the window's unsent run, D·F, 3 MB at D = 15 for 200 KB frames; which frames the model's "small" were is not checked here |
| A7 | a limit that follows the rate "needs a patch for in flight" (LIST-UNDER-WAY-LIMIT §6) | the rate can be read without one, from bytes sent and lost (`ConnectionStats`, read); in flight is not needed | **the model page's candidate**, defined from in flight. Its other faults stand: min_rtt never rises, and no floor serves both ends (§4) |
| A8 | at a scroll during the opening fill, today has "the fill's written frames" ahead (LIST-TWO-GAINS §1 table) | at the first step only what has left quinn: today's ask outranks every unsent fill byte; from the second step, the four owed asks | **the model page's table**, against its own §4 and the spec §5 ("today's asks overtake"); its results are not affected |
| A9 | — (the spec §4: "today, up to 10 MB written ahead": 4.0 s at 20 Mbit/s for 1.64 MB frames) | ahead of an ask in today's fill is the network queue only, not W; ahead in today's asks is up to four frames, 2.6 s for 1.64 MB | **the spec's table**: its "today" column holds only for a fill under a controller that fills a 10 MB network queue. Proposed line below |

## 7 · Verdict, with its scope

**Theory, with the stated fixtures (5 to 1 000 Mbit/s, 10 to 200 ms, frames of 50 KB to 5 MB, a ≤ 25 ms, t_r = 1 ms
assumed, the browser's flow control not read, no loss, no disk or decode time):**

* **Better than today**: the stop after a scroll that outruns the link, and a jump made while asks are owed, by about
  3F ÷ R − m (§2.1): seconds on every slow and middle link for frames of 200 KB and more. No frame sent twice (§2.6).
  Bytes never looked at bounded by F + max(L, Q) instead of 4F or min(10 MB, D·F) *(fix, m2)*. A session's memory at
  the build's 2 MiB a fifth of today's W; at §4's 10 MB no more than today *(fix, B2)*.
* **Worse than today**: (a) a jump from rest while the window fills, by (F/2 + L) ÷ R, the frame the list finishes,
  which today's ask passes (§2.2): 0.43 s for 2 MB at 20 Mbit/s, on every link under a short-queue controller. The
  spec decided to pay it (§4, finish) against "today, up to 10 MB written ahead", a baseline A9 corrects: against
  today's fill it is a loss, not a saving *(fix, B1)*. (b) Where W binds: at the build's 2 MiB, links whose R (m + a)
  passes 1.9 MiB, from 242 Mbit/s at 40 ms and 70 at 200 ms, where the opening fill takes up to four times today's; at
  §4's 10 MB, none past today's own ceiling *(fix, B2)*. (c) Under Cubic with a long network queue, small frames the reader
  outruns, on slow links (§3).
* **What decides each**: (a) the frame's size against the rate; (b) W against R (m + a); (c) the controller.
* **Does the design stand without the trial? Not by the spec's own test** *(fix, B1; it said "yes, by theory, its
  gain larger than its one loss")*. Spec §9, **quoted**: "Adopted if no gesture on any link is slower than today beyond
  the spread between rounds, and it is faster where today waits seconds." By the theory the design fails it on the
  jump from rest while the window fills, on every link, by (F/2 + L) ÷ R (§2.2; P2: +0.43 s at 2 MB, 20 Mbit/s),
  unless the spread between rounds is larger. Its gain (§2.1) is on another gesture; weighing the two needs how often
  each comes, which theory does not give, and this page does not weigh them. The gains stand with their scope: on the
  deployed short-queue controller, the stop after a scroll that outruns the link, by about 3F ÷ R − m, for frames of
  200 KB and more below 200 Mbit/s; no frame sent twice. **The choice is the owner's:** (a) keep finishing and accept
  that loss, §9 amended to name it (proposed line 4); or (b) a design in which the newest list's first frame passes
  the frame being written in that case. The ways spec §4 "Finish" already weighed for (b) are cancelling the frame
  being sent and pausing it; their figures are a model's and not used here. The trial checks P1 to P7; one refuted
  sends the design back to the theory, not the reverse.
* **W's size (§4)**, *(fix, B2)*: from the bound stated there, a session committing the server to no more than today,
  **10 MB**, today's W: under the deployed short-queue controller it costs no more memory than today and keeps every
  link full that today's fill keeps full. Under Cubic with a long network queue it queues as today's fill does; a
  smaller W shortens that queue at the fast long links' cost, a budget that is the owner's, as is which controller the
  product must serve.

## 8 · The fix's figures, with their arithmetic

**Derived**, `regions.txt` rerun 12-31; MB = 10⁶ B, a = 25 ms, t_r = 1 ms, D = 15.

* Today's ceiling, 2 MB frames, 200 ms (m1): (10 − 2) MB ÷ 0.225 s = 35.6 MB/s = 284 Mbit/s; 10 MB ÷ 0.225 s = 356.
* The list at W = 10 MB, 200 ms (B2): (10 MB − 131 072 B) ÷ 0.225 s = 43.9 MB/s = 351 Mbit/s; at 4 MiB,
  (4 194 304 − 131 072) ÷ 0.225 = 18.1 MB/s = 144 Mbit/s.
* Opening fill, 15 × 2 MB at 1 000 Mbit/s, 200 ms (P5): today 0.2 + 30 ÷ 44.4 = 0.88 s to 0.2 + 30 ÷ 35.6 = 1.04 s;
  the list 0.2 + 30 ÷ 8.74 = 3.63 s at 2 MiB, 0.2 + 30 ÷ 18.1 = 1.86 s at 4 MiB, 0.2 + 30 ÷ 43.9 = 0.88 s at 10 MB.
  So P5 at 2 MiB: 3.63 − 1.04 = +2.59 to 3.63 − 0.88 = +2.76 s.
* Memory, a thousand full sessions, 2 MB frames (B2): the list 1 000 × (W + 2 × 2 MB): 6.1 GB at 2 MiB, 8.2 at 4 MiB,
  14.0 at 10 MB; today 1 000 × (10 MB + 4 × 2 MB) = 18 GB.
* D·F (m2): 15 × 50 KB = 750 KB; 15 × 200 KB = 3 MB; 10 MB ÷ 15 = 667 KB, the frame from which W_t binds a fill first.
* §3's loss where W_l binds, 2 MB, 1 000 Mbit/s, 200 ms (m1): R_t = 8 MB ÷ 0.225 = 35.6 MB/s, today
  1 ÷ 35.6 + max(6 ÷ 35.6, 0.201) + 2 ÷ 35.6 = 0.285 s; R_l = 8.74 MB/s, the list
  0.201 + 1.066 ÷ 8.74 + 2 ÷ 8.74 = 0.552 s: +0.27 s. At 5 MB, R_t = 5 MB ÷ 0.225 = 22.2 MB/s, today 1.013 s, the list
  1.067 s: +54 ms, a tie by §3's rule.
* §3's 50 KB, 5 Mbit/s, 200 ms (m4): m + t_r + L ÷ R − 3F ÷ R = 0.201 + 0.105 − 0.240 = +0.066 s.

## Proposed lines for `LIST-DESIGN/page.md` (not edited there)

1. §4, *What finishing costs*: the column "today, up to 10 MB written ahead" becomes "today's asks, four owed: up to
   four frames ahead, 2.6 s and 0.52 s; today's fill: only what has left quinn, the frame itself passed", and a line:
   "Against today's fill the list loses (F/2 + L) ÷ R at a jump from rest: the finish rule's cost (derived,
   LIST-IN-THEORY §2.2)."
2. §4, *W*: "A limit that follows the measured rate was refused: it needs a patch and leaves the link idle once the
   round trip lengthens" becomes "A limit that follows the rate needs no patch (`ConnectionStats`); with quinn's
   min_rtt, which never rises, it idles the link once the round trip more than doubles, and a floor that prevents that
   brings back the fixed W's queue on slow links (LIST-IN-THEORY §4)."
3. §4, *Its size is open* gets *(fix, B2, m3)*: "Under a controller that keeps a short queue W costs only memory; bounded
   by today's memory, 10 MB, quinn's default, it keeps every link full that today's fill keeps full. Under Cubic with a
   long queue every byte over R m waits, up to the network's buffer: with 2 MiB, 3.3 s at 5 Mbit/s where the network
   holds 2 MB; a W under 10 MB trades the fast long links for that queue, the owner's budget (derived,
   LIST-IN-THEORY §4)."
4. Only if the owner takes §7's (a) *(fix, B1)*: §9, *Adopted if*, gets "but for the jump from rest while the window
   fills, slower by (F/2 + L) ÷ R, the finish rule's cost (LIST-IN-THEORY §2.2)".

## For the owner, in plain words

Today the page asks the server for four pictures at a time and asks for the next one only when one has arrived. That
is a request window, not pacing and not QUIC's flow control: it keeps what is ahead of the next picture to four
pictures, whatever the reader does. When the reader scrolls faster than the link can deliver, those four are served
anyway, and the picture the reader stops on waits behind them. The ordered list sends the server the whole wish list at
every move, and the server only ever has one picture on its way plus a little, so the stop's picture waits behind about
half a picture.

**A worked example**: pictures of 2 MB on a 20 Mbit/s link with a 40 ms round trip (one picture takes 0.8 s). The reader
flicks and stops. Today: half the picture already arriving (0.4 s), then the three still owed (2.4 s), then its own
(0.8 s): **3.6 s**. The list: the round trip (0.04 s), half a picture and a little (0.43 s), its own (0.8 s): **1.27 s**.

The list loses in one place, on every link: when the reader rests and the window is filling, today's server can put
the newly wanted picture in front of the picture it is sending, and the list finishes that picture first. That costs
about half a picture, 0.43 s in the example (today 0.84 s, the list 1.27 s). Your spec's test says no gesture may get
slower than today, so by the theory the design does not pass it as it stands; and the finishing rule was chosen against
a picture of today (10 MB ahead of every new picture) that the theory shows is not how today's fill behaves. The gain
and the loss come at different moments, so one cannot be set against the other without knowing how often each
happens. That choice is yours: keep finishing and write that loss into the test, or have the newest wish let its
first picture pass the one being sent in that case (the spec already weighed cancelling or pausing it).

The list also loses where its limit on bytes under way, W, is too small for the link: the built 2 MiB cannot keep a
link faster than about 240 Mbit/s full at a 40 ms round trip. Under the controller you deploy, W costs only memory,
and today's own 10 MB costs no more memory than today does, so 10 MB is the theory's choice: as fast as today on every
link. Only under Cubic on a long-queued link does a large W hurt, because every byte of it waits in the network, as
today's fill's does; a smaller W helps there and slows fast long links, and whether to pay that is yours to decide.
