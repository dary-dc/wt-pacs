# The list's limit on what is under way

*Question:* which limit on what is **under way** (written and not acknowledged: in the QUIC send buffer, the network's queue
or on the link) gives the reader the wait of a short network queue and keeps the link full, whatever the congestion
controller and the frame's size, with the least code? *Decides:* §4 step 2 of `docs/queue/LIST-DESIGN/page.md` (draft 5,
`claude/work-ledger` `3354fc97e`) and what its limits' build builds. Written 2026-12-30 on `claude/list-under-way-limit`
(from `claude/list-two-gains` `6b5bc3e41`). Labels: **sourced** (quoted), **read** (code), **theory**, **derived**,
**model** (the stand-in of [`list-losses-traced.md`](list-losses-traced.md) §2 with the changes of
[`list-two-gains.md`](list-two-gains.md) §3 and §3 here: an order, never a reader's time).

## 1 · Theory, written before any run of this page

**Words.** R is the link's rate, m its shortest round trip, a the receiver's acknowledgement delay (0 to 25 ms in Chromium,
[`list-two-gains.md`](list-two-gains.md) §5), F a frame's size, C what the controller lets be in flight, U what is under way.

**What a full link needs.** A byte stays under way from its write until its acknowledgement returns: at least m + a. So the
link stays busy only if U, at its lowest, is at least **R × (m + a)**. Everything under way beyond R × m is **only waiting**:
in the QUIC send buffer or the network's queue, ahead of whatever is written next (**theory**).

**What is ahead at a jump.** Frames are written whole and the one being sent finishes (§4 of the spec, decided), so ahead
of the new frame are **(1)** the rest of the frame being sent, up to F, and **(2)** what the limit lets be under way
besides it, less the pipe: U − R × m. Term (1) is the finish rule's, the same under every limit. Term (2) is the limit's
(**derived**).

| link | R, B/ms | m, ms | C | R × m | R × (m + 25 ms) |
| --- | --- | --- | --- | --- | --- |
| r40 | 2 500 | 40 | 290 kB | 100 kB | 163 kB |
| r150 | 2 500 | 150 | 530 kB | 375 kB | 438 kB |
| c725, Cubic-like | 12 875 | 26 | 11 MB (the model's fitted window, 8 MB, binds first; quinn's own 10 MB) | 335 kB | 657 kB |
| c725q, short queue | 12 875 | 26 | 0.99 MB | 335 kB | 657 kB |

(The model's links, `model.mjs` `LINKS`, fitted to the rows: [`list-losses-traced.md`](list-losses-traced.md) §2.)

**The candidates**, simplest first, each with L = 64 kB on quinn's unsent bytes as the spec has it:

| candidate | what it lets be under way | what the server keeps | a patch? |
| --- | --- | --- | --- |
| **none**, L alone | C + L + the frame being written | nothing new | L's (built) |
| **four frames** | four frames not acknowledged whole | the frames written and not acknowledged whole: the build's `OpenFrames` already holds them (**read**, `open_frames.rs`) | no |
| **1 MB, counted by frames** | the sizes of the frames not acknowledged whole, under 1 MB before a write | as four frames, with sizes | no |
| **quinn's send window, 2 MB** | 2 MB written and not acknowledged, byte for byte; a write waits inside the frame | nothing: a setting | no |
| **rate × shortest round trip** | 2 × R̂ × m̂ bytes, R̂ = in flight / smoothed round trip (Little's law), m̂ = quinn's `min_rtt` | in flight, which quinn does not expose (**read**) | yes, as L's |

**Sourced.** quinn-proto 0.11.19 (`Cargo.lock`'s) `TransportConfig::send_window`: "Maximum number of bytes retained from
application writes across all streams of a connection [...] Acknowledged data continues to count against this limit until
its storage is released. This can keep writes blocked while earlier data is awaiting acknowledgment or only part of a
buffer has been acknowledged." quinn 0.11.11 `Connection::set_send_window`: "See [`proto::TransportConfig::send_window()`]" — it
can be set on a live connection. *Corrected 2026-12-30 (the page's review, B1):* this paragraph first quoted the
window as "Maximum number of bytes to transmit to a peer without acknowledgment", a sentence in neither crate, and called
the count byte-exact. It is not (**read**, `connection/send_buffer.rs`): `buffered()`, "Bytes still retained from
application writes, including acknowledged data", is `unacked_len + front_trimmed`; `ack` advances only an acknowledged
prefix from the stream's base, and a segment (one accepted write, `streams/send.rs` `split_to(limit)`) is released only
when that prefix passes its end; `streams/state.rs` `write_limit` is `send_window.saturating_sub(buffered_data)`; a reset
gives the stream's whole `buffered()` back (`streams/mod.rs` `reset`). The server writes a frame as one write of
`[head, body]` (`server/src/transport/link.rs:305`), so a frame, or the part the window took, is counted until it is
acknowledged whole. §7 models that count; §4's window arms (`S+w…`) are the byte-for-byte count this paragraph first
assumed. `PathStats`: "rtt: Current best estimate of this
connection's latency", "min_rtt: Minimum RTT seen on this path, ignoring ack delay", "cwnd: Current congestion window of
the connection"; `RttEstimator::min`, "Minimum RTT registered so far for this estimator", never raised again after the
first sample (**read**, `paths.rs` `update`). RFC 9002 §5.2: "If the path's actual RTT increases, however, the min_rtt will
not adapt to it". RFC 9438 §5.8: "A flow is application limited if it is currently sending less than what is allowed by
the congestion window. [...] CUBIC does not increase its congestion window if a flow is application limited." RFC 9002 §7.8:
"When bytes in flight is smaller than the congestion window and sending is not pacing limited, the congestion window is
underutilized. [...] the congestion window SHOULD NOT be increased in either slow start or congestion avoidance."

**Each candidate (theory):**

* **None.** Term (2) is C − R × m: 76 and 62 ms at r40 and r150, 51 ms at c725q, **0.6 s at c725** (the model's fitted 8 MB window; quinn's own 10 MB). It
  depends on the controller entirely; that is promise 5's failure.
* **Four frames.** Term (2) is up to 3F − R × m, so it follows the frame's size, not the link. Full only if 3F ≥ R × (m + a):
  F ≥ 54, 146 and 219 kB at r40, r150 and c725, so **50 kB frames idle the link** on every link. With 2.1 MB frames
  it never binds where C is smaller (r40, r150, c725q), and at c725 3 × 2.1 MB = 6.3 MB, 0.46 s waiting; 4.8 MB frames
  never bind at all.
* **1 MB counted by frames.** Term (2) about 1 MB − R × m: 52 ms at c725, and nothing new where C + L is under it. But a
  frame larger than 1 MB holds the count over 1 MB alone until its last byte is acknowledged, so the next is written only
  then: **the link idles about m + a after every such frame**: 40 to 65 ms at r40 and 150 to 175 ms at r150 against a 2.1 MB frame's 840 ms.
* **quinn's send window, 2 MB.** Term (2) is 2 MB − R × m, 129 ms at c725, nothing new elsewhere. Full while
  2 MB ≥ R × (m + a): up to 314 Mbit/s at 51 ms. Byte-exact, so no idle per frame (as assumed here; quinn's count is not byte-exact: §7). A frame over 2 MB is never wholly in
  quinn: "written" in the spec becomes "begun", and the rest waits in the server's write; the finish rule already treats a
  begun frame as written, so nothing else moves.
* **Rate × shortest round trip.** Capped at 2 × R × m, the round trip settles where in flight / srtt × m × 2 = in flight,
  so srtt = 2m and term (2) is R × m: 26 ms at c725. Full while a ≤ m. It re-measures within a round trip.

**When the rate falls to a fifth** with the controller's window kept (Cubic-like): term (1) and every fixed term (2) take
five times as long (none: 3.1 s; four frames of 2.1 MB: 2.4 s; 1 MB: 0.36 s; 2 MB: 0.75 s; besides the frame, 0.82 s for 2.1 MB), the
rate-following one stays m. Under a short-queue controller its window follows the rate and every candidate keeps its order.
**When the round trip rises** (×3, a longer path): a fixed count of bytes is full only if it covers the new R × (3m + a)
(1.33 MB at c725: 2 MB does, 1 MB does not); the rate-following one with quinn's `min_rtt`, which never rises, wants
srtt = 2m where srtt is now ≥ 3m, so its limit shrinks each round trip to L: **the link nearly idle** until its own,
expiring minimum (more code) catches up.

**With the controller or against it.** A limit under C leaves Cubic application-limited, which by RFC 9438 §5.8 freezes its
window: it does not fight it, it takes the queue's length from it. Under a short-queue controller (C ≈ R × (m + 51 ms)) a
limit over C never binds. The rate-following candidate is BBR's own in-flight bound (2 × bottleneck rate × round-trip
floor) written again in the server: it duplicates a controller.

## 2 · Predictions, written before any run of this page

The model with the arms of §3 (T, today; S, the spec with L alone; S+4f, S+1MB, S+w2MB, S+rate), its cells, the links r40,
r150, c725, c725q, frames of 50 kB, 250 kB, `dbts_b1`'s 2.08–2.20 MB and 4.8 MB, each in three conditions: as is, the rate to
a fifth at the gesture's middle shown step, the one-way delay × 3 there; and 0.5 % loss at c725 and c725q.

1. **S+4f = S** within 5 % on every 2 MB gesture cell (it never binds), c725 included; it **idles the link** on 50 kB
   frames on every link (SMALL and every 50 kB cell with frames to write).
2. **S+1MB** gives c725's 2 MB FLICK and JUMPS within 10 % of S at c725q (401, 337 ms), and **idles the link** after every
   frame over 1 MB on every link; on r150's 2 MB gestures it is slower than S.
3. **S+w2MB** gives c725's 2 MB FLICK, JUMPS and BURST as [`list-two-gains.md`](list-two-gains.md) §4 did (400, 337, 217 ms),
   moves no cell at r40, r150 or c725q by more than 5 %, and idles the link in no cell and condition.
4. **S+rate** gives c725's 2 MB stops within 10 % of S+w2MB's or under them, and **idles the link for over a second** after
   the round trip rises at c725.
5. **The rate to a fifth at c725:** the stop of a gesture whose wanted frame comes after the drop ranks S+rate ≤ S+w2MB ≤
   S+1MB < S ≈ S+4f.
6. **Loss at c725** (Cubic-like, the window cut): every arm's stop nearer its c725q figure, the order of prediction 5 kept.
7. **Never behind today** (T) by more than 5 % or a frame's time on a 2 MB gesture: S+w2MB and S+rate in every condition;
   S+1MB not at r150.

## 3 · The model's changes for this page

*Before the counted run* (`98a30f45b`, after the predictions' `0cef06e49`), in `lab/want-message/model/`: a limit may join
L with `frames`, `bytes` (frames counted whole, as `OpenFrames` would) or `rate` (byte-exact, 2 × in flight / srtt ×
min_rtt, min_rtt never raised, as quinn's); an arm may set quinn's send window (`S+w2MB`); **the link's idle time**, the
milliseconds the bottleneck has nothing to send and quinn nothing unsent while the page wants a frame not under way or
the server holds a frame's rest (any arm, today's included; the old count of promise 2 is kept); the bytes under way when
the last step is shown; `COND=drop` (the rate to a fifth at the path's middle shown step; c725q's window follows ten round
trips later, as a short-queue controller's would), `COND=rtt` (the one-way delay × 3 there), `COND=loss` (0.5 %, the
same packets by their order in every arm, found a round trip and an eighth later; c725's window cut to 0.7 at most once a
round trip, growing back a packet a window). The earlier grid, `two-gains.jsonl`'s 216 visits, rerun with these changes:
identical, every stop, landing and count. A trial run of three cells checked the arms; its rows were not kept.

*Found in the first counted run and fixed* (`ee3bf954e`): the drop slowed only packets sent after it, so what already
waited in the network's queue left at the old rate, which favoured the deep arms (c725 OPEN-SCROLL: 0 ms under L alone,
1 060 under the 2 MB window). The queue now drains at the new rate; the whole grid was rerun and only those rows are kept.

## 4 · Results (model, 2026-12-30)

*The window arms here (`S+w…`) count byte for byte, which quinn-proto 0.11.19 does not (§1); §7 runs its count.*

`run.mjs ARMS=T,S,S+4f,S+1MB,S+w2MB,S+rate` over the cells NORMAL, RUN, FLICK, JUMPS, TURN-CLOCK, BURST, OPEN-SCROLL (and
SMALL, 600 frames of 50 kB, once a condition), frames of 50 kB, 250 kB, 2.1 MB (`dbts_b1`) and 4.8 MB, the four links, the
conditions as is, drop and rtt, and loss at c725 and c725q: 2 436 visits, 406 cells, rows
[`under-way.jsonl`](../../../lab/want-message/model/under-way.jsonl), read by `under_way.py` into
[`under-way.txt`](../../../lab/want-message/model/under-way.txt) (counts) and
[`under-way-cells.txt`](../../../lab/want-message/model/under-way-cells.txt) (every cell). One visit a cell: the model has
no randomness. *Behind today* is a stop over T's by more than 5 % or one frame's time at the link's rate; *idle* is the
link's idle time over the cell's least among the six arms by more than 50 ms.

**The stop, 2.1 MB frames, ms** (JUMPS and BURST their means):

| condition, link, cell | T | S, L alone | S+4f | S+1MB | **S+w2MB** | S+rate |
| --- | --- | --- | --- | --- | --- | --- |
| as is, c725 FLICK / JUMPS / BURST | 739 / 563 / 274 | 909 / 676 / 274 | 739 / 563 / 274 | 283 / 259 / 176 | **400 / 337 / 217** | 590 / 464 / 231 |
| as is, c725q FLICK / JUMPS / BURST | 739 / 563 / 274 | 401 / 337 / 160 | 401 / 337 / 160 | 283 / 259 / 176 | **401 / 337 / 160** | 274 / 253 / 168 |
| rate to a fifth, c725 | 3 496 / 2 671 / 1 732 | 4 345 / 2 949 / 1 732 | = T | 984 / 1 046 / 666 | **1 804 / 1 541 / 1 165** | 3 498 / 2 106 / 1 468 |
| rate to a fifth, c725q | 3 503 / 2 674 / 1 733 | 1 811 / 1 260 / 742 | = S | 990 / 1 047 / 669 | **= S** | 967 / 1 015 / 782 |
| loss, c725 | 905 / 1 279 / 1 411 | 1 320 / 764 / 413 | 905 / 579 / 640 | 408 / 320 / 338 | **557 / 406 / 651** | 903 / 600 / 463 |
| round trip × 3, c725 | 765 / 572 / 278 | 935 / 684 / 278 | = T | 387 / 311 / 163 | **426 / 346 / 221** | 642 / 410 / 168 |
| as is, r40 FLICK / JUMPS | 4 097 / 3 145 | 1 482 / 1 397 | = S | 1 522 / 1 451 | **= S** | 1 497 / 1 417 |
| as is, r150 FLICK / JUMPS | 4 207 / 3 182 | 1 592 / 1 434 | = S | 1 742 / 1 634 | **= S** | = S |

**The link idle**, ms over the cell's least (`under-way-cells.txt`): S+w2MB and S never, but in three cells the list
itself idles under every arm of it (r150, 50 kB OPEN-SCROLL, 51 to 225 ms). S+4f: on 50 kB frames, 69–378 ms on the
gestures at r150 and c725, and on SMALL's 600 frames 2.1 s at c725 and c725q, 13.3 s at r150 (as today's asks: 0.8–11.7 s).
S+1MB: after every frame over 1 MB, on every link, 0.2–0.6 s a visit at c725, 0.3–0.8 s at r40, 1.0–2.9 s at r150.
S+rate: in 209 of 406 cells, 0.06–0.46 s a visit on the gestures as is (0.9 s on SMALL at r40), and after the round trip
rises 0.9–1.3 s on the 2 MB gestures at c725, 1.4–5.2 s at r40 and r150, 4.9–51 s on SMALL.

**Bytes under way at the last step** (MB, 2.1 MB frames, as is): c725 T 7.5, S 8.0, S+4f 7.5, S+1MB 1.3, S+w2MB 2.0, S+rate 5.3;
c725q 7.5, 3.1, 3.1, 1.3, 2.0, 1.2. The rate-following limit overshoots: a whole frame enters on a round trip that still
reads the empty queue, and srtt learns of the queue a round trip late.

**The window without L** (`w2MB`, after the counted run, [`window-alone.jsonl`](../../../lab/want-message/model/window-alone.jsonl)):
c725 and c725q as S+w2MB, but at r40 and r150, where the controller's window is under 2 MB, 0.4–0.9 s slower on RUN, FLICK,
JUMPS and BURST, 0.7–4.4 s after the drop: quinn holds the rest of the 2 MB unsent, ahead. L stays.

**The window at 4 MB** (`S+w4MB`, after the counted run, the same grid, rows appended to `under-way.jsonl`, read against
the six arms' least idle): never idle of its own, behind today in the same 12 cells as S+w2MB, each
one where S is too, no cell off c725 moved from S. At c725, 2.1 MB frames: FLICK / JUMPS / BURST 569 / 450 / 274 ms as is
(2 MB: 400 / 337 / 217; today 739 / 563 / 274), 2 648 / 1 822 / 1 448 after the drop (2 MB: 1 804 / 1 541 / 1 165). With
4.8 MB frames and loss, 4 MB is the better (JUMPS 805 against 2 338 ms): the 2 MB window holds lost bytes inside half a frame.

**Not the limit's:** on TURN-CLOCK with 4.8 MB frames at r40 and r150 the list stops a frame after today (r150 2 240 against
320 ms under S, S+4f, S+w2MB and S+rate, 2 691 under S+1MB; with the round trip × 3, 8 362 against 4 291 under the first
three, where S+1MB and S+rate, idling, reach 17 sooner): the reader steps every 215 ms, faster than a 1.9 s frame, the list's
server chooses at the write the frame the reader is passing (22), and the reader turns back to 17, which today's page had
asked in order seconds before (`under-way.jsonl`, writes, **read**). It is the finish rule's one frame, whatever the limit. Today does not finish 7 visits (T at 20 Mbit/s with the drop or 4.8 MB frames, BURST and JUMPS) within the model's
60 s, nor S+1MB one; every other arm does.

## 5 · The predictions

1. S+4f = S on 2 MB gestures: **held** at r40, r150 and c725q; **refuted** at c725, where four frames bind (8.4 MB against
   the model's fitted 8 MB window; quinn's own 10 MB) and give today's stops to the millisecond, under S's by 0–170 ms. Idle on 50 kB frames: **held** at r150,
   c725 and c725q, **refuted** at r40, where four 50 kB frames cover the round trip without the acknowledgement delay.
2. S+1MB within 10 % of c725q's S: **refuted** by being under it (283, 259 against 401, 337), bought with an idle link;
   idle after every frame over 1 MB on every link and slower than S at r150: **held**.
3. S+w2MB: 400, 337, 217 ms at c725 **held**; no cell at r40, r150 or c725q moved by over 5 % from S, in any condition or
   size: **held** (0 of 290 cells); no idle of its own: **held**.
4. S+rate within 10 % of S+w2MB at c725: **refuted** (590 and 464 against 400 and 337: the overshoot). Over a second idle
   after the round trip rises at c725: **held** on FLICK and BURST (1.07, 1.31 s), 0.92 s on JUMPS.
5. The order at the drop on c725: **refuted**. FLICK: S+1MB 984 < S+w2MB 1 804 < S+rate 3 498 = S+4f 3 496 (today) < S 4 345.
6. Loss nearer c725q: **refuted**. Cubic's cut empties the queue in some visits and not others: S's BURST falls to 413 ms
   while its FLICK rises to 1 320.
7. Never behind today: S+w2MB **held** in kind, every one of its 12 cells behind today being a cell where S, L alone, is
   too (SMALL by 23–47 ms, a 50 kB FLICK after the drop by 200 ms, two jumps under loss by 7 and 33 ms, the 4.8 MB turn of §4); S+rate **refuted** (23 cells,
   12 its own); S+1MB not behind T at r150 (behind S there).

## 6 · Verdict, with its scope

*Corrected 2026-12-30 (from the page's review, B1 and B2):* this verdict first read
"quinn's own send window, set to 2 MB (or 4 MB), with L kept [...] a setting, no patch and nothing new to measure or
remember [...] byte-exact", and called 2 MB "the model's best". quinn-proto 0.11.19 does not count the window byte for
byte (§1), and as it counts it, with each frame one write as the server writes it today, a 2 MB window idles the link in
166 of 812 cells (a = 0) and 199 (a = 25 ms), the fault held against the other candidates (§7). The size had not been
scanned. What follows is restated from §7's rows.

**The simplest that is never behind today on a gesture and idles the link in no cell outside loss is quinn's send window
at 2 MB with each frame's body handed to quinn in 64 kB pieces, and L kept** (model, a = 0 and 25 ms). The window is a
setting (`TransportConfig::send_window`, or `Connection::set_send_window` on a live connection); the pieces are a change to
`write_frame` (`server/src/transport/link.rs:305`: the body as `Bytes::slice`s, no copy), no quinn patch, and nothing to
measure or remember. With them the window behaves as the byte-for-byte window §4 ran: equal in every cell but loss at
c725 (FLICK / JUMPS / BURST at c725, 2.1 MB frames, 400 / 337 / 217 ms against today's 739 / 563 / 274; after the drop
1 804 / 1 541 / 1 165 against 3 496 / 2 671 / 1 732). **2 MB is the smallest size scanned that does so** at both delays:
1 MB idles after the round trip rises (4 cells at a = 0, 31 at a = 25 ms), as W ≥ R × (m + a) + P predicts (1.07 and
1.39 MB at c725 with the round trip × 3, **theory**); 0.75 and 0.5 MB in more. *Not by the stops:* at a = 0 the pieces' arms from 1 MB up
tie within 2 % on the grid's sum (465–473 s).

What it gives up. **Under loss where the window, not the controller, holds the queue** (c725), bytes acknowledged after a
lost packet stay counted until its copy is acknowledged, and the writes stall: S+p2MB idles in 6 of c725's 28 loss cells
at a = 0 and 12 at a = 25 ms (0.7 and 1.7 s more idle over the 28 visits than the byte-for-byte window), its summed stops
equal (23.3 against 23.5 s) and 11 % over (43.3 against 39.0 s), never behind today in a cell where L alone is not. No size
scanned escapes it: the hole grows with the queue the window allows (**theory**, §7); 4 MB idles in 0 and 8 cells, at
c725's stops 569 / 450 / 274 ms as is. **It is fixed**, so it keeps a link full only up to (2 MB − 64 kB) ÷ (m + a)
(**theory**, no such link in the model). The field's rates put that inside the fast tail: cellular p90 309 Mbit/s with
idle round trips of 17 · 26 · 52 ms, Wi-Fi p90 468 at 5 · 10 · 26 ms (**sourced**,
[`../../transport/link-conditions.md`](../../transport/link-conditions.md) §Link profiles). At 309 Mbit/s 2 MB is full
only while m + a ≤ 50 ms, 4 MB to 102 ms; at 468, 33 and 67 ms (**derived**). It is the caution that withdrew a fixed
768 KB window for fills (`link-conditions.md` §Verdicts that rest on the band, item 5: "as a fixed window it would cost
fills"), at 2.6 to 5 times that size. **Its cost is not known:** `docs/rig-limits.md` §What a browser receives, **measured**
on the old 5–50 Mbit/s target: a 768 KB send window "at depth 4 it cost the server +17.8 % CPU per MB (6/6)". Whether 2 MB,
2.6 times larger, costs as much, and what 33 writes a 2.1 MB frame cost against one, the model cannot say (**not known**);
CPU per MB at 2 MB, through the existing `--send-window-bytes` lever and with the pieces, is owed to the trial. **So the
window's size stays open between 2 and 4 MB** until a link over 103 Mbit/s and the CPU per MB are run.

The others give up more: **the window with each frame one write**, today's `write_frame` (`S+q2MB`), counts a frame until
it is acknowledged whole and idles the link m + a every window on every frame of 2.1 MB and more (136 to 168 of 168 such
cells as is, after the drop and after the round trip rises; none on 50 or 250 kB frames); at 4 MB, on 4.8 MB frames.
**Four frames** (the owner's candidate) is today's bound — never behind today, but no gain on it under Cubic, and on frames
under a quarter of the round trip's bytes it idles the link as today's asks do. **1 MB counted by frames**, the nearest
fixed count the server can keep without a patch, gives the shortest stops and idles the link a round trip after every frame
larger than it. **Bytes that follow the rate** need a patch for in flight, overshoot on whole frames, duplicate BBR's bound,
and with quinn's `min_rtt`, which never rises (RFC 9002 §5.2), idle the link for seconds when the round trip lengthens.
**None** fails promise 5, as LIST-TWO-GAINS found; so does the lab's `--send-window-follows-cwnd` (cwnd + two frames,
`lab_levers.rs`), which bounds only what is unsent, as L does, and under Cubic follows the window that fills the queue
(**theory**, not run here).

*Scope:* the model of [`list-losses-traced.md`](list-losses-traced.md) §2 with [`list-two-gains.md`](list-two-gains.md) §3,
§3 and §7 here; one visit a cell; four links at 20 and 103 Mbit/s with fixed windows standing for the controllers (c725
Cubic-like, 11 MB, the model's fitted 8 MB window binding, quinn's own 10 MB; c725q 0.99 MB for `bbr-bound`'s 51 ms queue),
not their dynamics but the loss cut and the follow after a drop described in §3; a fixed window stands for c725q, so its
queue shrinks by R × a when acknowledgements are delayed (its stops at a = 25 ms are not a short-queue controller's);
acknowledgement delays of 0 and 25 ms; quinn's count as §7 models it (the arms `S+q` and `S+p`; the fitted windows of
every other arm byte for byte), the frame's head chunk and the peer's flow-control credit not modelled; frames of one size
a visit; no disk, decode, phone or browser flow control; no link over 103 Mbit/s, so the window's ceiling is theory; no CPU.
No time here is a reader's.

## 7 · How quinn counts the window, and its size (the review's B1 and B2)

Written 2026-12-30 after the page's review; theory and predictions pushed before any run of the arms below.

**The model's change** (`model.mjs`, `link.count: "segments"`): each write is a segment; a stream's packets carry their
offsets, a lost range is sent again first, the acknowledged prefix grows only from the stream's base (an acknowledged range
past a hole waits), and a segment is freed once the prefix passes its end; the window's room is the window less every
stream's written bytes not yet freed, a reset stream's given back — `buffered()` as read in §1. With `link.piece`, the server
hands a frame over in pieces of that many bytes, each one segment (`Bytes::slice` of the body: no copy, **read**, the
`bytes` crate). Without `count`, every arm is as before: §4's 2 842 rows come back byte for byte under the changed model.

**Arms.** `S+q…` (the window as quinn counts it, a frame one write, as the server writes it today) and `S+p…` (so, the
frame in 64 kB pieces), each at 0.5, 0.75, 1, 2 and 4 MB, beside the byte-for-byte `S+w…` at the same sizes (`run.mjs`
`windows()`).

**Theory.** Write G for the largest segment still counted. Under the window the link is full only if what is truly under
way, at its lowest, covers R × (m + a); quinn counts up to G more than that. So:

* **One write a frame** (`S+q`): G = min(F, W), the part of the frame the room took. Full only if **W − min(F, W) ≥
  R × (m + a)**. A frame at least the window (2.1 MB at W ≤ 2 MB; 4.8 MB at every size scanned) is written a window at a
  time and nothing is freed until that whole window is acknowledged, so **the link idles m + a every W bytes** wherever the
  controller would keep it full: at c725, 26 to 51 ms (a = 0, 25) every 155 ms at 2 MB; at r40, 40 to 65 ms every 0.8 s;
  at r150, 150 to 175 ms every 0.8 s. At W = 4 MB with 2.1 MB frames, 4 − 2.1 = 1.9 MB covers every R × (m + a) of the
  grid (at most 1.33 MB, c725 with the round trip × 3 and a = 25 ms): full.
* **In pieces** (`S+p`): G ≤ P = 64 kB. Full only if **W ≥ R × (m + a) + P**: at c725, 0.40 / 0.72 MB (a = 0 / 25 ms),
  after the round trip × 3 1.07 / 1.39 MB. So 0.5 MB idles at c725 with a = 25 ms, 0.75 MB after the round trip rises, 1 MB
  after it rises at either a, 2 and 4 MB never. The pieces' size follows from the same inequality: P ≤ W − R × (m + a),
  0.67 MB at W = 2 MB on this grid; 64 kB is L's size, well inside it.
* **Loss** (either form): a lost packet holds every byte acknowledged after it counted until its retransmission is
  acknowledged, about R × (srtt / 8 + srtt) later. Under a 2 MB window at c725, where srtt ≈ W / R + m ≈ 180 ms, that is
  about 2.6 MB, over the window: **each loss stalls the writes until the hole fills**. Under c725q the controller's
  window (0.99 MB) is under W and the hole fits.

**Predictions** (model, before the run):

1. `S+q2MB` idles the link over `S+w2MB` by more than 50 ms in most 2.1 and 4.8 MB gesture cells on every link, and in
   no 50 or 250 kB cell; `S+q4MB` on 4.8 MB frames only.
2. `S+p2MB` equals `S+w2MB` within 5 % (stop) and 50 ms (idle) in every cell as is, after the drop and after the round
   trip rises, at a = 0 and 25 ms; its c725 2.1 MB stops are §4's 400 / 337 / 217 ms within 5 %.
3. The smallest size of `S+p` idle in no cell is **2 MB**: 1 MB idles at c725 after the round trip rises; 0.75 MB there
   and with a = 25 ms where R × (m + a) + P > 0.75 MB; 0.5 MB with a = 25 ms at c725 as is.
4. Under loss at c725, `S+p2MB` and `S+q2MB` idle the link over `S+w2MB` by more than 50 ms in most cells; at c725q they
   do not.

**Results** (model, 2026-12-30). The page's grid of §4 (its 17 slices) at a = 0 and at a = 25 ms, twenty arms: T, S, S+4f,
S+1MB, S+rate and the window at 0.5, 0.75, 1, 2 and 4 MB counted byte for byte, as quinn counts it, and so in pieces; 16 240
visits, 812 cells, rows [`under-way-window.jsonl`](../../../lab/want-message/model/under-way-window.jsonl) (each row as §4's,
its landings and writes left out), read by `under_way_window.py` into
[`under-way-window.txt`](../../../lab/want-message/model/under-way-window.txt). *Idle* and *behind today* as §4, the least
idle now among the twenty. Under the changed model §4's arms at a = 0 give `under-way.jsonl`'s 2 842 rows byte for byte.
*Mutants:* a segment freed at the acknowledged prefix instead of its end changes 7 of 14 rows of `S+q2MB` and `S+p2MB`
(c725, as is) and 13 of 14 under loss; the acknowledged count taken as the prefix (holes ignored) changes 12 of 14 under
loss, none as is. Both counts are live.

| arm | a = 0: idle / behind today / sum of stops | a = 25 ms: idle / behind today / sum of stops |
| --- | --- | --- |
| S, L alone | 3 / 17 / 488 s | 3 / 17 / 508 s |
| byte for byte (`S+w`) 0.5 / 0.75 / 1 / 2 / 4 MB | 64, 37, 3, 3, 3 / 15, 13, 12, 12, 12 / 461–471 s | 137, 39, 20, 3, 3 / 24, 13, 9, 12, 12 / 487–503 s |
| as quinn counts, a frame one write (`S+q`) | 243, 215, 201, 166, 45 / 33, 22, 17, 14, 13 / 466–524 s | 266, 226, 212, 199, 105 / 44, 37, 17, 14, 13 / 495–588 s |
| as quinn counts, 64 kB pieces (`S+p`) | 96, 63, 33, **9**, 3 / 19, 15, 12, 12, 12 / 465–473 s | 165, 72, 62, **15**, 11 / 30, 15, 12, 11, 12 / 492–514 s |

Three idle cells are the list's own under every arm of it (r150, 50 kB OPEN-SCROLL, as is, drop and rtt: §4). Every other
idle cell of `S+p2MB` and `S+p4MB` is under loss at c725. `S+q0.5MB`, `S+q1MB` and, at a = 25 ms, `S+q0.75MB` leave one
visit unfinished in the model's 60 s. Stops at c725, 2.1 MB frames, FLICK / JUMPS / BURST, ms (a = 0):

| condition | T | S | S+w2MB | S+q2MB | **S+p2MB** | S+p4MB |
| --- | --- | --- | --- | --- | --- | --- |
| as is | 739 / 563 / 274 | 909 / 676 / 274 | 400 / 337 / 217 | 270 / 237 / 167, idle +115 | **400 / 337 / 217** | 569 / 450 / 274 |
| rate to a fifth | 3 496 / 2 671 / 1 732 | 4 345 / 2 949 / 1 732 | 1 804 / 1 541 / 1 165 | 983 / 984 / 773, idle +90 | **1 804 / 1 541 / 1 165** | 2 648 / 1 822 / 1 448 |
| round trip × 3 | 765 / 572 / 278 | 935 / 684 / 278 | 426 / 346 / 221 | 425 / 292 / 182, idle +520 | **426 / 346 / 221** | 595 / 458 / 278 |
| loss | 905 / 1 279 / 1 411 | 1 320 / 764 / 413 | 557 / 406 / 651 | 529 / 433 / 720, idle +612 | **327 / 808 / 906**, idle +225 | 419 / 410 / 558, idle +53 |

(`idle +` is the three visits' link idle over S+w2MB's.) `S+q2MB`'s shorter stops are bought as S+1MB's were, by idling.
Over c725's 28 loss cells (7 gestures × 4 sizes): summed stops T 49.7, S 24.4, S+w2MB 23.5, S+p2MB 23.3, S+p4MB 23.1 s at
a = 0; 88.0 (one visit unfinished), 38.9, 39.0, 43.3, 44.3 s at a = 25 ms. *With a = 25 ms* the fixed window standing for
c725q's controller holds R × a less in its queue, so S's stops there fall (2.1 MB as is: 231 / 224 / 160 against 401 / 337 /
160 at a = 0); a short-queue controller would widen its window by the delay. Compare the stops at a = 0; the delay is run
for the idle it causes.

**The predictions.** (1) **Held:** `S+q2MB` idles over `S+w2MB` by more than 50 ms in 136 of the 168 2.1 and 4.8 MB gesture
cells as is, after the drop and after the round trip rises at a = 0, all 168 at a = 25 ms, and in none of the 336 at 50
and 250 kB; `S+q4MB` on 4.8 MB frames only (29 and 83 of 84). (2) **Held:** `S+p2MB` equals `S+w2MB` within 5 % and 50 ms
in every cell but loss at c725, at both delays; at c725 400 / 337 / 217 ms. (3) **Held:** 2 MB is the smallest size of
`S+p` with no idle cell of its own outside loss; 1 MB idles after the round trip rises (4 and 31 cells), 0.75 MB there (32
and 36), 0.5 MB as is with a = 25 ms (36). (4) **Held in part:** under loss at c725 `S+p2MB` is off `S+w2MB` in 6 of the 7
2.1 MB cells at a = 0, and in the 2.1 and 4.8 MB cells (12) at a = 25 ms, not on 50 or 250 kB frames: 7 and 12 of 28, not
"most"; at c725q in none.

**The earlier figures** (the plan's rule 3, `docs/app`, `docs/native`, `docs/client` grepped for the send window and what is
under way): `exact-frame-behind-the-fill.md` ("B alone costs jumps", a window that follows cwnd) and `ask-model.md` (a
window that follows cwnd) agree with this page; `docs/native/quic-compared.md` ("a write is accepted while min(credit
left, send window − unacknowledged) > 0") states the byte-for-byte count §1 corrects, at quinn's 10 MB default; its
figures are not rechecked here. None is changed.

## For the owner, in plain words

The server needs a cap on how much it has sent that the viewer has not yet confirmed, because with the older congestion
control the network itself stores seconds of images, and a jump waits behind them. The first version of this page
recommended the network library's own setting for that cap, at 2 MB, as needing no new code. The review found that the
library counts it differently from what the page assumed: it frees room only when a whole written piece is confirmed, and
the server writes each image as one piece. Simulated the way the library really counts, the 2 MB setting alone leaves the
connection idle in about a fifth of the cases, which is the very fault the page held against the other caps.

The remedy is small and keeps everything else: the server hands each image to the library in 64 kB pieces (a few lines in
one function, no change to the library). With that, the 2 MB setting behaves exactly as the page first described in every
case without packet loss, and 2 MB is the smallest size tried that never leaves the connection idle, also when the viewer
delays its confirmations by 25 ms. 1 MB is idle once the round trip lengthens.

*A jump under each*, on the fast cellular test link with the older congestion control, images of 2.1 MB: today's viewer
waits 0.56 s; the list with only its small buffer 0.68 s, because about 8 MB is queued in the network ahead of the new
image; with four images as the cap, 0.56 s, today's figure; with 1 MB counted by whole images 0.26 s, but the link sits
idle after each image; with the cap following the measured rate 0.46 s; with the library's 2 MB setting and each image
written whole 0.24 s, but bought by leaving the link idle; **with the 2 MB setting and images in 64 kB pieces 0.34 s**,
what the short network queue gives, with the link never idle.

What it gives up. When packets are lost on that link, the library keeps counting confirmed data behind a lost packet until
its copy arrives, so the server pauses briefly: in a quarter to under half of those cases, a jump slower than today only where
the list without the cap already is. It is a fixed size, so on links faster than any the simulation has (around 300 Mbit/s with a longer round trip) 2 MB
would not keep the connection full; 4 MB would, at about a third of the gain on a jump. And a smaller window once cost the
server 18 % more CPU per MB; whether 2 MB and the pieces cost anything is unknown. So the size, 2 or 4 MB, and the CPU cost
are what the trial must settle, on a fast link.

## Proposed lines for `LIST-DESIGN/page.md` (not edited there)

* **§2.5:** "Which one is decided by the model (LIST-UNDER-WAY-LIMIT): quinn's send window, beside L, each frame's body
  written to quinn in 64 kB pieces; its size, 2 or 4 MB, is **open** until a link over 103 Mbit/s and the CPU per MB are run."
* **§4 step 2:** "Is the QUIC send buffer under L? If not, wait. (What is under way is held to 2 MB by quinn's send window,
  a setting, 2 MB or 4 MB, which counts a write until it is acknowledged whole: the frame is written in 64 kB pieces, so it
  begins when there is room and finishes as acknowledgements free each piece.)"
* **§1, written:** "the server has begun giving the frame to the QUIC library; it finishes it. It cannot be taken back."
* **§4, after L:** "*Under way (model, LIST-UNDER-WAY-LIMIT):* quinn's send window at 2 MB, the frame in 64 kB pieces, gives
  the short queue's stops under a controller that floods the network queue, idles no link here but briefly after a loss
  where the window holds the queue, and needs L beside it where the controller's window is under 2 MB. Written whole, a
  frame holds the window until it is acknowledged whole and idles the link; four frames is today's bound and idles the link
  on small frames; a limit that follows the rate overshoots and idles the link when the round trip lengthens. Its ceiling,
  (2 MB − 64 kB) ÷ (round trip + 25 ms), is theory."
