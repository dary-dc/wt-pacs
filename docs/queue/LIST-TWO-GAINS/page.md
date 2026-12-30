<!-- The evidence file docs/design/evidence/list-two-gains.md on claude/list-two-gains at 6b5bc3e41, copied here as the row's page; its relative links resolve on that branch. -->

# The list and the shallow buffer, each without the other

*Question:* what does each of the two gains of `docs/queue/LIST-DESIGN/page.md` (draft 3, `claude/work-ledger` `523bca257`) §5 give
without the other, by gesture and link? *Decides:* whether they go in together or apart, and which bound the list needs.
Then the two ways of §4 to write a frame again, *acknowledged* and `again`. Written 2026-12-30 on `claude/list-two-gains`
(from `claude/list-finish-or-cancel` `b309ed7152`). Labels: **read** (code, rows), **sourced** (quoted), **theory**,
**derived**, **model** (the stand-in of [`list-losses-traced.md`](list-losses-traced.md) §2: an order, never a reader's time).

The four arms of §5, and one for reference:

| arm | the page | the server writes the next frame while |
| --- | --- | --- |
| **T**, today | asks, at most four owed, and the fill of a run (`downloader.js` `serveWant`) | always: what is asked is written at once, as far as quinn's send window |
| **T+shallow** | as T | quinn's unsent bytes are under L = 64 kB; a message does not end the wait |
| **list+4**, the list alone | the list (`sendWant`) | under four frames are written and not acknowledged whole, as today's four asks; §4 otherwise (first written first sent, a message only replaces the list, finish, `again`) |
| **S**, the spec | the list | quinn's unsent bytes are under L = 64 kB (§4 whole) |
| *list, unbounded* | the list | always, as far as the send window (the earlier `S+deep`) |

## 1 · Theory: what is ahead of the stop's frame

*Ahead* is what the link carries before the stop's frame: frames written before it and not landed. A frame is 2.08–2.20 MB
(`dbts_b1` padded), 0.86 s at 20 Mbit/s (r40, r150) and 0.17 s at 103 (c725). **Theory**, from the rules and the model's
code, written before any run of this page:

* **T.** The page bounds today, not the server: it owes at most four asks, and asks a frame only when one lands. Every
  frame asked is written and none is withdrawn, so at a stop the owed asks are ahead, up to four, in the order asked.
* **T+shallow.** The same four owed asks are still ahead: the shallow buffer holds them in the server instead of in quinn,
  but first asked is still first written. It changes something only where the server has written what was not asked
  one by one: **the fill**, a run written whole when nothing is owed. There the shallow buffer writes one frame ahead of
  the link instead of the send window's three to four, so a scroll during the opening fill passes fewer written frames,
  and fewer are asked again while their fill copy is on its way (today's double send,
  `docs/transport/evidence/fill-frame-asked-in-the-page.md` on `claude/fill-frames-twice-release` `ee46156fe`).
* **list+4.** At most four frames written and not acknowledged: at a stop those are ahead, as T's four owed asks are.
  The server writes the next when an acknowledgement frees a place; T's page asks the next when a frame lands, and that
  ask reaches the server when the acknowledgement does (both one way after the landing). Both take the first frames of the
  page's same order (`controller.js`'s misses). **So list+4 should equal T on every 2 MB gesture, on every link** — the
  owner's prediction. It would not: (a) where T's fill writes a run past four (the opening, NORMAL after rest), list+4
  writes four; (b) on small frames, where four frames are under the link's bytes in flight (r150: 2 500 B/ms × 150 ms =
  375 kB against 4 × 50 kB; c725: 12 875 B/ms × 26 ms = 335 kB, more with its queue), list+4 leaves the link idle and T's
  fill does not; (c) a frame acknowledged is not yet landed by one way, so list+4 frees a place one way later than a
  landing would: nothing, since T's ask takes that same way to arrive.
* **S.** Ahead is the frame being written when the stop's list arrives (finish), at most L besides, and what the network
  holds: under the congestion window. At r40 and r150 the window is 0.29 and 0.53 MB, a quarter frame: about one frame
  ahead, half of it on average. **At c725 under Cubic** the window (11 MB) is over the send window (8 MB fitted), so
  everything written is in flight at once and L never binds ([`list-losses-traced.md`](list-losses-traced.md) §4): ahead is
  the send window, about four frames, one more than T's.
* **With the network queue short, as `bbr-bound` keeps it** (bottleneck queue p50 51 ms, p99 55, on the `deep` 725 ms link,
  **measured**, `docs/queue/CONTROLLERS-SAME-START/page.md` on `claude/work-ledger` `c4b418846`): the window is about rate × (26 + 51) ms,
  0.99 MB at 103 Mbit/s. T, T+shallow and list+4 keep their four frames ahead (quinn queues the rest in its buffer, in
  order); S keeps the frame being written and under 1 MB in flight, about 1.5 frames. The frame c725 lost under S goes.

By gesture (2 MB frames, the rows' cells, `lab/want-message/run.mjs` CELLS; frames ahead of the stop's frame, **theory**):

| gesture | T | T+shallow | list+4 | S, r40 r150 | S, c725 Cubic | S, c725 short queue |
| --- | --- | --- | --- | --- | --- | --- |
| NORMAL, TURN-CLOCK | 0 (held) | 0 | 0 | 0 | 0 | 0 |
| RUN, FLICK | up to 4 passed frames | = T | = T | about 1 | the send window, T + 1 | about 1.5 |
| JUMPS | 3 (the jump to 25 behind 31, 29, 32) | = T | = T | about 1 | T + 1 | about 1.5 |
| BURST | up to 4 | = T | = T | about 1 | T + 1, where not held | about 1.5 |
| a scroll during the opening fill | the fill's written frames, and some sent twice | fewer, one or two | ≤ 4, none twice | about 1, none twice | the send window, none twice | about 1.5, none twice |

**What it decides (theory):** the shallow buffer gives nothing alone on today's asks but at the fill, since the page
already bounds them at four; it gives its gain through the list, which writes one frame at a time from a known order.
The list alone equals today. So they go in together, and the bound the list needs is L where the controller keeps the
network queue short; under a controller that floods the queue, only a bound on what is in flight (four frames, or the
send window) holds what is ahead.

## 2 · Predictions, written before any run of this page

On the model of `claude/list-finish-or-cancel` with the arms above, the cells of `run.mjs`, the links r40, r150, c725 and
**c725q** (c725 with the window held at 0.99 MB, srtt 77 ms: the short queue), and one cell more, **OPEN-SCROLL**: from the
dial, the reader steps 1, 2, … 8 every 215 ms from 300 ms, 2 MB frames, nothing held.

1. **list+4 = T** within 5 % or one frame's time, whichever is larger, on the stop of every 2 MB gesture cell on r40, r150
   and c725. *Refuted by* a cell outside it.
2. **T+shallow = T** within the same on every gesture cell but OPEN-SCROLL; on OPEN-SCROLL, fewer frames landed twice.
   *Refuted by* a gesture cell outside it, or as many twice.
3. **OPEN-SCROLL under T** lands at least one frame twice at r40 and r150 (today's double send, which the model must show,
   or it proves nothing of it); every list arm lands none.
4. **S under list+4** by at least one frame's time on RUN, FLICK, JUMPS at r40 and r150; **over** it at c725 by up to one
   frame (the send window); **under** T and list+4 at c725q by at least one frame on FLICK and JUMPS.
5. **SMALL:** list+4 leaves the link idle with a frame to write (the model's promise-2 count over 0 ms) at r150 and c725.
6. **Acknowledged against `again`** (§4 of the spec): with the page seeing a frame when it lands (0 ms), the two give the
   same stops and none twice. With the page seeing it *later* than the browser acknowledges it (§5), *acknowledged* lands
   frames twice on FLICK and BURST (lists every 16 or 30 ms) and `again` none; neither leaves a frame never sent in these
   gestures, whose page names every frame it lost in `again`.

## 3 · The model's changes for this page

*Before any run* (`22aa3cf01`, after the predictions' `8912d8c77`):

In `lab/want-message/model/`: the limit may count frames written and not acknowledged (`limit: { frames: 4 }`); the
limit may hold today's asks too (`T+shallow`); a rule `twice: "acked"` (a frame skipped while in quinn, forgotten once
acknowledged whole); a link may delay each acknowledgement (`ackDelay`) and the page's sight of a landed frame (`seen`);
the link `c725q`; the cell `OPEN-SCROLL`.

*After the predictions, each found in the first run and named here;* ~~*none moves a figure of T or S that an earlier page
gives*~~ *two move figures earlier pages give, each corrected there in place* (*corrected 2026-12-30*: this said none). The
regression: `arms.jsonl` and `finish-rows.jsonl`, 231 visits, rerun at `51e380da1` into `arms-rerun.jsonl` and
`finish-rerun.jsonl` (`run.mjs ARMS=T,L,L+fifo,L+waits,L+shallow,L+again,S` and `ARMS=T,S,S+pause,S+cancel,S+deep,S+deep+cancel`,
each with `CELLS=NORMAL,RUN,FLICK,JUMPS,TURN-CLOCK,BURST,SMALL LINKS=r40,r150,c725`) and compared; besides the figures below no
stop moves, only S+deep+cancel's cancels (r40 FLICK 8 → 7, BURST 15 → 14, r150 FLICK 6 → 4), which no page gives:

1. **The server reads every message arrived before it writes** (`model.mjs` `next`), under §4's rules. It took eight in
   hand, as the build's planner: after a write that waited on the send window it wrote from a list already replaced
   (list+4 at r40 FLICK wrote 23 before 24). Moves only S+deep's FLICK at r40 and r150 (4 976 → 4 097, 5 086 → 3 334),
   corrected in place in [`list-finish-or-cancel.md`](list-finish-or-cancel.md) §4.
2. **The page's `forgetEnded`** (`client/transport/downloader.js`, `landed`): an ended run's frames still on the wire lose
   their record and are asked again, and a late copy with no record is dropped. The model's page kept the record, so today
   never sent a frame twice in it. Found by step (3) (§6); moves only SMALL's frames twice under T and T+shallow: T's 0 → 115 and 110 at r40 and r150,
   which [`list-losses-traced.md`](list-losses-traced.md) §2 and §5 gave as none, corrected there.
3. **SMALL-AT-ROWS**, SMALL timed and windowed as the rows were at the jump (§6).
4. **`acked` reads what is in quinn when the list arrives** (`inQuic`). First written as "skipped while in quinn" judged at
   the write, it sent a frame again whenever the newest list, sent before the frame landed, was still being walked after
   the frame's acknowledgement: 79 to 444 frames twice over the grid of §5 (`again`'s own 10 included), where the spec's words ("a list naming it")
   mean a list arriving after the acknowledgement. Judged at the loop's read of the message, 19 to 119. Both ranges are
   intermediate runs whose rows were not kept (*labelled 2026-12-30*); §5's table judges as each list arrives: 10 to 105
   with `again`'s 10, rows `acked.jsonl`. The server would have to note what is in quinn as each list arrives.

## 4 · Results (model, 2026-12-30)

`node lab/want-message/model/run.mjs ARMS=T,T+shallow,list+4,S,S+deep,L LINKS=r40,r150,c725,c725q`, read by `two_gains.py`
into [`two-gains.txt`](../../../lab/want-message/model/two-gains.txt) (raw: `two-gains.jsonl`), at `be92a6ed4`. One visit a
cell and arm: the model has no randomness. **Model** throughout: an order and what is ahead; a frame's time is **derived**
(2.15 MB: 0.86 s at r40 and r150, 0.17 s at c725 and c725q).

The stop, ms (JUMPS and BURST their means; SMALL the jump; a held frame 0). NORMAL and TURN-CLOCK are held in every arm and
link, RUN at c725 and c725q, and OPEN-SCROLL at c725 and c725q (the opening lands before the scroll):

| link, cell | T | T+shallow | list+4 | S | *list, unbounded* |
| --- | --- | --- | --- | --- | --- |
| r40 RUN | 3 813 | 3 813 | 3 813 | **1 189** | 3 813 |
| r40 FLICK | 4 097 | 4 097 | 4 097 | **1 482** | 4 097 |
| r40 JUMPS | 3 145 | 3 145 | 2 561 | **1 397** | 2 561 |
| r40 BURST | 2 153 | 2 153 | 1 861 | **842** | 1 861 |
| r40 OPEN-SCROLL | 3 672 | 4 245 | 3 414 | **1 724** | 3 414 |
| r150 RUN | 3 923 | 3 923 | 3 923 | **1 299** | 3 923 |
| r150 FLICK | 4 207 | 4 207 | 3 334 | **1 592** | 3 334 |
| r150 JUMPS | 3 182 | 3 182 | 2 598 | **1 434** | 2 598 |
| r150 BURST | 2 171 | 2 171 | 1 880 | **860** | 1 880 |
| r150 OPEN-SCROLL | 3 524 | 3 993 | 4 022 | **1 479** | 4 022 |
| c725 FLICK | **739** | **739** | **739** | 909 | 909 |
| c725 JUMPS | **563** | **563** | **563** | 676 | 676 |
| c725 BURST | 274 | 274 | 274 | 274 | 274 |
| c725q FLICK | 739 | 739 | 739 | **401** | 909 |
| c725q JUMPS | 563 | 563 | 563 | **337** | 676 |
| c725q BURST | 274 | 274 | 274 | **160** | 274 |

**Frames sent twice** (frames landed twice; bytes sent for each byte needed): OPEN-SCROLL under T 3 at r40 (1.156) and 2
at r150 (1.104), under every other arm 0 (1.000). SMALL under T 115, 110, 0 and 141 at r40, r150, c725, c725q (1.18–1.24;
at the rows' timing 55, 41, 0, 41: 1.07–1.09), under T+shallow 2 (1.003), under the list's arms 0. The 2 MB gestures: none
in any arm but c725 and c725q TURN-CLOCK's 5 (frames let go and wanted back, in every arm alike).

**The opening's own frame, late** (`two-gains.jsonl`, **read**): on OPEN-SCROLL frame 0 lands at 16 449 ms under T+shallow
at r40 and 17 053 under T+shallow and T at r150, against 968 and 1 572 under list+4 and S. Written first, as the fill's,
its bytes still unsent when the first ask is written (T+shallow at 848 and 1 410 ms, T at r150 at 919; T at r40 only at 1 130, after 0 landed)
wait behind every ask the scroll makes. No stop here waits on it, the reader having left it at 300 ms; a reader going
back would wait up to 16 s. **Today's server does the same** (**read**): `planner.rs` `next` serves the asks in hand
before the fill and an ask ends the fill, and `link.rs` `take_ask_priority` ranks every ask's stream above every fill's
(≤ 0), so quinn sends an ask's bytes before a fill's already written. It is a cost of T at r150 and of T+shallow on both
links, not of the model.

**The link idle with a frame to write** (promise 2): list+4 only, on SMALL (r40 7.7 s, r150 19.8 s, c725 4.4 s) and at c725
on the 2 MB gestures (0.9–1.8 s). All 600 small frames land at 12.1 s under list+4 and S at r40, but at 26.1 against
12.7 s at r150 and 4.6 against 2.5 s at c725: four 50 kB frames are under what those links hold in flight.

**Why list+4 is faster than T where it is** (the writes, `two-gains.jsonl`): at r40 and r150 the four-frame bound never
binds, since quinn's send window (6 MB fitted, under three frames) holds the writes first, as it holds T's; list+4 equals
the unbounded list there on every 2 MB cell. What differs is when a frame is chosen. T's page commits each ask when a frame lands (JUMPS r40:
28 asked at 906 ms, its write waiting on the send window until 1 140), and an ask is not withdrawn; the list's server
chooses at the write, from the newest list (25 at 1 140, the jump having come at 1 006). Where nothing waits on the send
window, the two choose at the same moment and give the same stops (RUN, r40 FLICK, all of c725).

**Where list+4 is slower than T** (the writes and landings, `two-gains.jsonl`, **read**): one cell, r150 OPEN-SCROLL, 4 022
against 3 524 ms (+498, 0.58 of a frame's 0.86 s). Ahead of 8 under list+4 land 0, 1, 2, 3 and 7 (1 572–4 969 ms; 8 at
5 827): the opening's 0, 1, 2 were written at 75 ms and are sent first (§4 of the spec: first written first sent), and 7
was written at 1 788 ms from the list naming it, the step to 8 having come at 1 805 and its list not yet arrived. Under T
ahead of 8 land 1, 2, 3 and 4 (1 925–4 471 ms; 8 at 5 329): today's asks outrank its fill (`link.rs` `take_ask_priority`,
the model's `next` likewise), so 1 and 2 asked again pass the fill's copies, which land with 0 at 17 053–18 747 ms. At
r40 the same five, 0 to 4, are ahead of 8 in both, and list+4 is 258 ms faster.

**The predictions.** 1 (list+4 = T within one frame): **held** on 17 of the 18 cells (six gestures, three links); **refuted** at r150 FLICK, where list+4
is 873 ms faster, one frame and 13 ms; list+4 is slower than T on ~~no 2 MB gesture~~ one, r150 OPEN-SCROLL, by 498 ms,
inside the tolerance (*corrected 2026-12-30*: this said none; above). 2 (T+shallow = T): **held** to the
millisecond on every gesture; fewer twice on OPEN-SCROLL **held** (0); not predicted, its OPEN-SCROLL stop is 573 and 469
ms later than T's (with no fill frame written ahead, the page's asks are all the link carries, and at r40 they put 7
before 8). 3 (today's double send shown, none in the list's arms): **held** at r40 and r150; at c725 and c725q nothing is
twice, the opening having landed before the scroll. 4 (S under list+4 by a frame at r40 and r150; over it at c725 by up
to one; under T and list+4 at c725q by one): **held** in every cell named (c725 FLICK 170 ms, JUMPS 113; c725q 338 and 226,
two and 1.3 frames). 5 (list+4 idle on SMALL at r150 and c725): **held**, and at r40 too, and at c725 on the gestures.

*After the predictions, not one of them:* S with quinn's send window at 2 and 4 MB (`WINDOW=`, [`send-window-S.txt`](../../../lab/want-message/model/send-window-S.txt)):
at c725 under Cubic, 2 MB gives FLICK 400, JUMPS 337, BURST 217 ms (T 739, 563, 274), what c725q gives, and 4 MB 569,
450, 274; r40, r150 and c725q do not move, and no arm leaves the link idle or slows SMALL's 600 frames.

## 5 · Acknowledged or `again` (§4 of the spec)

**When the browser acknowledges a frame (sourced,** quiche `main`, fetched 2026-12-30, `quic_received_packet_manager.cc`
`MaybeUpdateAckTimeout`, on each packet received**):** "if (num_retransmittable_packets_received_since_last_ack_sent_ >=
ack_frequency_) { ack_timeout_ = now;" with `kDefaultRetransmittablePacketsBeforeAck = 2`, and after 100 packets
(`kMinReceivedBeforeAckDecimation = 100`) every 10 (`quic_max_retransmittable_packets_before_ack`, 10) or after "the
minimum of the ack decimation delay or the delayed ack time" (`std::min(local_max_ack_delay_, rtt_stats.min_rtt() *
ack_decimation_delay_)`, 25 ms and 0.25). The acknowledgement is decided as the packet is received, in the network
stack; nothing in it waits for the page to read the stream.
**When the server learns it (sourced,** quinn 0.11.11 `SendStream::stopped`, the server's `link.rs` `write_frame`
caller**):** "Yields `None` if the local side finish()es the stream and then the peer acknowledges receipt of all stream
data (although not necessarily the processing of it)". quinn-proto 0.11.19 `streams/state.rs` raises
`StreamEvent::Finished` when the stream's last range is acknowledged.
**When the page's code sees it:** after the browser hands the stream's bytes to the page and its frame-session reads them;
**not measured**, and later while the page's thread decodes or paints (**theory**).

So the page sees a frame up to the acknowledgement's delay before the server learns of it, or after: the *seen* lag is the
page's, the *ack* delay the browser's, 0 to 25 ms. A list the page sends between the acknowledgement and its own sight
still names the frame and reaches the server after the acknowledgement: under *acknowledged* that list writes it again.

**Model** (`run.mjs ARMS=S,S+acked,list+4,list+4+acked SEEN=0|10|50 ACKDELAY=0|25`, read by `acked.py` into
[`acked.txt`](../../../lab/want-message/model/acked.txt)); frames landed twice over every cell and the four links, `again`'s
own 10 (c725 and c725q TURN-CLOCK, frames let go and named in `again`) in each:

| page's sight after landing, browser's acknowledgement after landing | S, `again` | S, acknowledged | list+4, `again` | list+4, acknowledged |
| --- | --- | --- | --- | --- |
| 0, 0 or 25 ms | 10 | 10 | 10 | 10 |
| 10 ms, 25 ms | 10 | 10 | 10 | 10 |
| 10 ms, 0 | 10 | 26 | 10 | 23 |
| 50 ms, 25 ms | 10 | 45 | 10 | 33 |
| 50 ms, 0 | 10 | 105 | 10 | 75 |

The frames twice fall on NORMAL, the opening scroll, SMALL, and at 50 ms RUN, BURST and TURN-CLOCK; never on FLICK, whose
lists all leave before its frames land (prediction 6 **held** in kind, **refuted** in its cells). They cost time where
the second copy is ahead of a wanted frame: c725 BURST 282 → 366 ms, c725q OPEN-SCROLL 0 → 189 ms (S, 50 ms, 0). **No
frame failed to come** in any visit under either rule: the model's page names every frame it lost in `again`, and no
gesture here wants a frame back within a round trip of its landing.

**The better: `again`.** It sends no frame twice whatever the page's lag; it costs the server one bit a frame and the page
one field; its failure, a frame never sent, is the page's own omission, which its retry timer names again. *Acknowledged*
sends frames twice in proportion to how late the page sees a frame against the browser's acknowledgement, which neither
the page nor the server controls, and it needs the server to note what is in quinn as each list arrives (§3, 4), or it
sends more. It also leaves a list that wants a frame back before its acknowledgement unserved until the next list (§4 of
the spec), not seen here.

## 6 · SMALL: what the model lacked

The rows (**measured**, `fixed-tip-small.jsonl`, medians): the jump came 1 230, 1 687 and 1 165 ms after the first frame
was asked (r40, r150, c725) with 50, 27 and 244 frames landed; the congestion window then was 265 kB, 985 kB and 7.2 MB
(the server's `asks` rows, T); ahead of 599 were 6 or 57 frames at r40 (T's two modes; L 6), 32 at r150 and 61 at c725
in both arms, all from the opening, in order. T's bytes twice are the opening's frames asked again after the jump.

What the model lacked, and with each added (SMALL-AT-ROWS, T and L):

| | r40 | r150 | c725 |
| --- | --- | --- | --- |
| rows: jump T, L ms; bytes T, L | 1 160 (126–1 174), 126; 1.078, 1.001 | 588, 587; 1.074, 1.000 | 240, 240; 1.000, 1.072 |
| model as LIST-LOSSES-TRACED ran it | 139, 136; 1.000, 1.000 | 236, 232; 1.000, 1.000 | 625, 625; 1.000, 1.000 |
| + `forgetEnded`, the rows' time and window, 3 MB in flight | 139, 126; 1.092, 1.000 | 432, 414; 1.068, 1.000 | **239, 239**; 1.000, 1.000 |

1. **`forgetEnded`** (§3, 2): without it today never asks an ended frame again. With it today's bytes twice are r40 1.09
   and r150 1.07 against the rows' 1.08 and 1.07.
2. **The jump's time and the window at it**: the model jumped at 1 000 ms with its own slow start to the gestures'
   visit-end window (r150 530 kB against the rows' 985 kB at the jump; c725 11 MB against 7.2).
3. **What may be in flight at the opening**: at c725 the rows' 61 frames ahead (3 MB) need the model's in-flight cap at
   3 MB, where the gestures fitted 8 (`list-losses-traced.md` §2). A cap that grows through a connection fits both; the
   page's flow-control credit, which Chromium raises as the connection runs, is one candidate, **not read**.

With the three, the model gives c725's jump in both arms and its 61 frames ahead, r40 L's 126 ms and T's fast mode, and
today's bytes twice at r40 and r150. It still lacks **r40 T's slow mode** (57 ahead, 1.16 s: an ask read late, the
server's loop waiting on a write, not given), **r150's jump** (432 against 588: 20 frames ahead against 32), and **c725
L's 1.072** (the build's timer, `list-losses-traced.md` §1, not tried). In SMALL-AT-ROWS the four arms keep §4's order:
T+shallow sends 2 frames twice where T sends 41 to 55; list+4 jumps fastest (30–176 ms) with the link idle 4.4–22 s; S
within 25 ms of T's jump.

## 7 · Verdict, with its scope

**Each without the other (model):**

* **The list alone** (list+4) is ~~never slower than today on a 2 MB gesture, on any link,~~ slower than today on one 2 MB
  cell, a scroll during the opening fill at r150 (+0.5 s: it finishes the opening frames the reader has passed and writes
  one the reader is leaving, §4), the same on the others or faster by 0.3 to 0.9 s on
  JUMPS, BURST and r150 FLICK, where today's page commits an ask that the list's server would choose later. The owner's
  prediction holds ~~as "the same or better"~~ within a frame, not as "never worse" (*corrected 2026-12-30*). The one
  loss does not move "together": S is 1.5 s there, 2 s under today. Its four-frame bound leaves the link idle on small frames: 600 small frames
  take twice S's time at r150 and c725.
* **The shallow buffer alone** (T+shallow) gives today nothing in time on any gesture (the page already holds its asks to
  four), and costs 0.5 s on a scroll during the opening fill, where it also leaves the opening's own frame behind every
  ask, 16 s at r40 as today already does at r150 (§4). Its own gain is bytes: today's opening frames sent twice
  fall from 2–3 frames to none on that scroll and, on small frames, from 41–141 to 2 wherever today sends any.
* **Together** (S) they give the time: 1.3 to 2.6 s off today's stop on RUN, FLICK, JUMPS and BURST at r40 and r150, and
  0.1 to 0.3 s at c725q, with none sent twice.

**So they go in together.** The time is the shallow buffer's, but only through the list: with asks, the page already
bounds what is ahead. **The bound the list needs** is L on quinn's unsent bytes where the controller keeps the network
queue short (r40, r150, c725q, the queue `bbr-bound` keeps); where the controller floods it (Cubic on c725), L never binds
and what is ahead is quinn's send window, so the list needs that window lowered too: 2 MB took c725 to c725q's figures
on FLICK and JUMPS, BURST to 217 against 160 ms, and changed nothing elsewhere (after the predictions; 2 MB is under one
frame here, see the scope). A four-frame bound is not it: it idles the link on small frames.
**The way to write a frame again:** `again` (§5).

*Scope:* the model of `list-losses-traced.md` §2 with §3's changes, one visit a cell; `dbts_b1` padded to 2.08–2.20 MB
and 600 frames of 50 kB; r40 and r150 at 20 Mbit/s, c725 at 103 Mbit/s under a fixed 11 MB window standing for Cubic, and
c725q the same link with a fixed 0.99 MB window standing for `bbr-bound`'s 51 ms queue, not its dynamics; quinn's send
window fitted (6 and 8 MB; SMALL-AT-ROWS 3); no loss, no disk or decode time, no phone; the page's sight of a frame not
measured. No time here is a reader's. The 2 MB send window is under one frame of the fixture (`dbts_b1` 2.08–2.20 MB):
in the model a frame is then never wholly in quinn, its write ending only as acknowledgements free its last bytes' room
(`model.mjs` `room`), so the next frame is chosen later and under one frame is unacknowledged; the browser's side of that
(its flow control with under a frame outstanding) is not modelled, nor a window under `ffdm_d`'s 4.81 MB frames.

## For the owner, in plain words

We asked what each of the two changes does without the other. Sending the ordered list on its own, with no more images
in flight than today, is about as fast as today in the simulation, sometimes faster, because the server picks the
next image at the last moment from what the reader wants now, and once half a second slower: a scroll that starts while
the first images are still arriving on the slower test link, where it finishes sending images the reader has passed
(corrected 2026-12-30: this said never slower). With the small buffer added that case is two seconds faster than today. But alone, on series of many small images, the list leaves the
connection idle and loads them about twice as slowly as the full design. Keeping the server's send buffer small, with
today's requests, changes no wait at all, because today's viewer already never has more than four images requested; its
only gain there is that the images sent at the start of a series are no longer sent twice when the reader scrolls early;
it also leaves the series' first image waiting behind every request for some 16 seconds, as today's server already does
on the slower link.
Together, the two take one to two and a half seconds off a fast scroll or a jump on the slow test links, and a tenth to
a third of a second on the fast cellular link when the network queue is kept short, as the deployed congestion control
keeps it. They should go in together. With the older congestion control that floods the network queue, the small buffer
does not hold back what the network library sends, so the library's own send window must also be lowered (2 MB, a little
under one image here, did most of it in the simulation). For writing an image a second time, the page saying so explicitly ("again") is better than the server
guessing from the browser's acknowledgements: the browser acknowledges an image before the page's code has seen it, so a
request sent in between makes the server send the image again, by tens of images when the page is busy. All of this is a
simulation; the trial on the real viewer is what decides.

## Proposed lines for `LIST-DESIGN/page.md` (not edited there)

* **§5, after "The owner's prediction (theory)":** "*Model (LIST-TWO-GAINS):* the list alone, four frames unacknowledged,
  is the same as today within a frame: faster by 0.3–0.9 s on jumps and bursts at 20 Mbit/s, 0.5 s slower on a scroll
  during the opening fill at r150 (first written first sent finishes the opening frames passed); on small frames it idles
  the link. The shallow buffer alone changes no wait (today's page holds its asks to four) and only stops
  today's opening frames being sent twice. Together they give the time: they go in together."
* **§5, "They are not independent":** "that priority alone made a flick 0.9 s slower" is the build with first written
  first sent and its other rules (`L+fifo`); under §4's other rules with the deep buffer the flick is today's at r40 and
  0.9 s faster at r150.
* **§4, the two ways:** "`again`, decided by the model (LIST-TWO-GAINS §5): *acknowledged* sends a frame twice whenever
  the page sees it later than the browser acknowledges it (quiche acknowledges on receipt), 13 to 95 frames over the
  model's cells at a 10 to 50 ms lag; `again` none."
* **§4, after L:** "Under a controller that floods the network queue (Cubic), L does not bind; quinn's send window bounds
  what is ahead, and 2 MB, under one 2.1 MB frame, kept flicks and jumps to the short queue's figures in the model
  (bursts 217 against 160 ms)."
