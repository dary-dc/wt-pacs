# The list on a lossy uplink

2026-12-31, LIST-ON-A-LOSSY-UPLINK. Theory and reading, no run. Read on `claude/ordered-list` at `2b7c5af0da`; spec `LIST-DESIGN/page.md` draft 6, §3; `LIST-MESSAGES-UNDER-OVERLOAD/page.md` §2 to §4.
*Question, one:* how often, and for how long, does a reader wait because an older list was lost, and is there a carrier for the list whose gain is worth its code? *Decides:* the spec's §3, *When a list is sent*, its last sentence.
Labels: **read** (in code or a source, quoted), **theory**, **derived** (computed from read rows by `held.py`), **not known**. Nothing here is measured: no run put loss on the way up.

**Answer.** As built. On one ordered stream a lost list holds back every later list for about one round trip, as measured on the connection (the network queue included), and for a probe timeout when nothing else is moving. That is the same wait today's asks pay. A reader feels it only when the held list was the last of a gesture *and* the older list the server goes on with names other frames. With 1 % loss and the 2 MB fixture, the wait reaches the picture after about 0.6 % of flicks at r40 and after about 1.6 % at r150, each time for a whole frame (§3). Only a stream for each list removes the wait an *older* list causes, and the stream's own ID can order the lists with no new field (§4, found here). Even that leaves the newest list's own loss in place. It would cost about 50 product lines and a second carrier beside the WebSocket. It pays mostly on flicks over small frames (§5).

## 1 · What happens when a list's packet is lost (read, then theory)

The sender of the uplink is the browser, so the browser's QUIC stack decides when a lost list is sent again. The server, quinn, only acknowledges.

* **Ordered delivery.** RFC 9000 §2.2: "Endpoints MUST be able to deliver stream data to an application as an ordered byte stream. Delivering an ordered byte stream requires that an endpoint buffer any data that is received out of order." All lists, and today's asks, travel on the one control stream (`session.ts`: `createBidirectionalStream`, then `controlWriter.write`; the server `accept_bi`, `read_asks`, **read**). So list k+1 cannot be read before list k's lost bytes are resent.
* **Loss detection, RFC 9002 §6.1:** "A packet is declared lost if … The packet was sent kPacketThreshold packets before an acknowledged packet …, or it was sent long enough in the past"; kPacketThreshold "is 3"; "The RECOMMENDED time threshold (kTimeThreshold), expressed as an RTT multiplier, is 9/8." Probe timeout, §6.2.1: "PTO = smoothed_rtt + max(4*rttvar, kGranularity) + max_ack_delay".
* **Chromium's stack** (quiche, `main` at `55ace91a9`; a reader's Chromium is some earlier release, **not checked**): `kDefaultPacketReorderingThreshold = 3`, adaptive by default (`use_adaptive_reordering_threshold_ = true`); `kDefaultLossDelayShift = 2`, "Default fraction (1/4) of an RTT", so 5/4 of the RTT and not the RFC's 9/8 (`general_loss_algorithm.h`, `quic_constants.h`). Its PTO is `smoothed_rtt + max(kPtoRttvarMultiplier * mean_deviation, kAlarmGranularity) + max_ack_delay` with `kPtoRttvarMultiplier = 2`, and the first one is armed at least `kFirstPtoSrttMultiplier` (1.5) × srtt after the last packet in flight (`quic_sent_packet_manager.cc` `GetProbeTimeoutDelay`, `GetRetransmissionTime`).
* **The server's acknowledgements** (quinn-proto 0.11.19, the version `Cargo.lock` resolves): the `max_ack_delay` it advertises is 25 ms (`transport_parameters.rs`). Its pending acknowledgements ride any packet it sends (`can_send_with_other_frames`). It acknowledges at once when a packet arrives out of order (`reordering_threshold: 1`, "an ACK is immediately sent if it is out-of-order according to RFC 9000"), as RFC 9000 §13.2.1 asks.

**Three cases (theory, from the above):**

| case | what detects it | the newest list's added wait |
| --- | --- | --- |
| an **older** list's packet is lost while frames are flowing down | the page's own ACK-only packets: it acknowledges every second packet it receives (`kDefaultRetransmittablePacketsBeforeAck = 2`), so three later packets leave within a few ms at 20 Mbit/s, and the server's acknowledgement of them comes back behind the frames it is sending | about **1 srtt** (the RTT the connection measures, the network queue included), less the time between the lost list and the newest |
| the **last** list's packet is lost, frames flowing | the same; its ACK-only packets after it are later packets | about **1 srtt** |
| any list lost while **nothing flows down** (the opening, a jump after everything landed) | no later packet exists, so the PTO fires | **1 PTO**: max(1.5 srtt, srtt + 2·rttvar + 25 ms); at the opening 105 / 325 / 77 ms on r40 / r150 / c725 (srtt the empty link, rttvar half of it, RFC 9002 §5.3) |
| a **burst** of length d | detection starts with the first packet after the burst | **d + 1 srtt** if the list was at the burst's start. If the resend falls in a burst too, again; each repeated PTO doubles |

`LIST-MESSAGES-UNDER-OVERLOAD/page.md` §3 says "about 9/8 of a round trip when later packets are acknowledged". For the browser this is wrong twice: while frames flow, the packet threshold fires first, at about one RTT; and Chromium's time threshold is 5/4, not 9/8. Its conclusion, the same wait as today's asks, stands. That page is a done row's page, so it is not edited here.

## 2 · How often, and for how long (derived)

`held.py` (this folder; outputs `held-gestures.txt`, `held-small.txt`) replays the list's real send times from the kept rows `lab/want-message/rows/fixed-tip-{gestures,opening,small}.jsonl` on `claude/list-losses-traced` at `b2dc42c546`. Those are the rows `LIST-MESSAGES-UNDER-OVERLOAD` §2 counted: arm L is the list, arm T today's asks. Messages under 1 ms apart are put in one packet. A lost packet is resent after §1's wait, using each visit's own srtt (`path.rtt_us`, the server's, medians 99 / 237 / 519 ms on r40 / r150 / c725 under the rows' `cubic-restart`). The question asked of each replay: how much later than without loss is the **gesture's last message** delivered? Gestures are modelled with frames flowing down; the opening (JUMP) with nothing flowing. Losses are either independent, or bursts of 200 ms with the same share of time lost. 50 000 replays a cell (SMALL 2 000), seed 20261231. At 1 % the chance carries about ±0.1 points (two standard errors), SMALL about ±0.4.

*Held* is the share of gestures whose last message is delivered late, then the mean lateness when it is. *Own* is the same if each list had a stream of its own (§4): only the last list's own loss counts.

| gesture (lists; in the last srtt, r40/r150/c725) | link | the list at 1 %: held, ms · own | at 3 %: held · own | 3 %, 200 ms bursts: held · own | today's asks at 1 %: held, ms |
| --- | --- | --- | --- | --- | --- |
| FLICK (20; 8 / 13 / 20) | r40 | **7.9 %, 63** · 1.0 % | 22 % · 3.0 % | 4.7 %, 168 · 3.0 % | 1.0 %, 120 |
| | r150 | **12.1 %, 111** · 1.0 % | 33 % · 3.1 % | 5.9 %, 212 · 3.0 % | 1.0 %, 215 |
| | c725 | **18.2 %, 547** · 1.0 % | 46 % · 3.0 % | 7.1 %, 666 · 2.9 % | 4.1 %, 320 |
| BURST, 6 (26; 5 / 6 / 10) | r40 | 4.8 %, 73 · 1.0 % | 14 % · 2.9 % | 4.9 %, 172 · 2.9 % | 0.9 %, 104 |
| | r150 | 5.8 %, 155 · 1.0 % | 17 % · 2.8 % | 6.4 %, 230 · 2.9 % | 1.0 %, 226 |
| | c725 | 9.8 %, 438 · 1.1 % | 26 % · 2.9 % | 8.2 %, 555 · 2.9 % | 3.9 %, 323 |
| NORMAL, 12 steps (8; 1 / 2 / 6) | r40 | 1.3 %, 80 · 1.0 % | 4.2 % · 3.0 % | 4.5 %, 156 · 3.0 % | 1.0 %, 104 |
| | r150 | 2.1 %, 117 · 1.1 % | 6.2 % · 3.0 % | 5.3 %, 193 · 2.9 % | 1.0 %, 172 |
| | c725 | 5.9 %, 300 · 1.0 % | 17 % · 3.0 % | 10.6 %, 403 · 3.0 % | 5.8 %, 298 |
| RUN, TURN-CLOCK (20, 27; 1 each, lists 215 ms apart) | all | 1.0 %, 119–214 · 1.0 % | 3.0 % · 3.0 % | 4.4–5.9 % · 3.0 % | 0.9–1.0 % |
| JUMPS, each (3; 1) | r40 / r150 / c725 | 1.0 %, 121 / 203 / 629 · same | 3.0 % · same | 3.0 % · same | 1.0 / 1.0 / **4.0 %** |
| the opening, nothing flowing (1) | r40 / r150 / c725 | 1.0 %, 109 / 330 / 79 (a PTO) · same | 3.0 % · same | 3.0 %, 214 / 448 / 183 · same | 1.0 %, 105 / 338 / 77 |
| SMALL, 16 steps (1; 1) | r40 / r150 / c725 | 1.0 %, 117 / 216 / 271 · same | 2.3–3.0 % · same | 2.6–3.8 % · same | **3.4 / 4.0 / 5.6 %**, 44 / 99 / 18 |

At 0.1 % every figure is a tenth of the 1 % one, to within the error (FLICK 0.8 / 1.2 / 2.0 %).

* **The rule behind the table (derived):** at small p, the chance of a hold ≈ p × (the gesture's lists sent in the last srtt before its end), and the hold lasts about one srtt. Bursts gather the losses: a burst that takes several lists counts once. So for flicks bursts hold *fewer* gestures than independent loss, though each hold is longer by the burst.
* **Where the list is worse than today:** flicks and bursts of steps, which send more lists than asks inside one round trip (20 against 10; `LIST-MESSAGES-UNDER-OVERLOAD` §2). **Where today is worse:** JUMPS on c725 and SMALL, where today's asks are many and close together. Elsewhere the two are the same: one message is exposed.
* **Round trips of 20 and 200 ms** (derived from the rule, not replayed; the flick's lists 16 ms apart): at 1 %, 20 ms holds about 1 − 0.99^2.2 ≈ 2.2 % of flicks for about 20 ms, and 200 ms about 1 − 0.99^13.5 ≈ 13 % for about 0.2 s. With a stream for each list, both are 1 %.
* **Under `bbr`, the product's controller, the figures are not known to be smaller.** The rows' own `bbr` visits (JUMP r40 B-bbr and T-bbr, 40 visits) report a median srtt of 122 ms, against 99 ms for Cubic's visits on r40. Had srtt stayed at the empty link's 40 ms, the flick at 1 % would be held about p × (1 + 40 ÷ 17) ≈ 3.4 % of the time (theory). **Not replayed.**

## 3 · What the server writes meanwhile, and what the reader sees (derived)

While the newest list is held, the server goes on writing the older list's frames, paced by L and W as ever (spec §4). No frame is written twice, and promise 3 holds. A frame is written whole, so whether the hold reaches the picture depends on the frame time F (one frame at the link's rate) against the hold w:

* **w < F** (dbts_b1, 2.1 MB: F = 0.84 s at 20 Mbit/s). If the newest list arrives before the frame in hand ends, the wanted frame starts exactly when it would have, and the hold costs **nothing**. If the frame in hand ends during the hold, the server begins another of the old list's frames, and the hold costs **one whole frame, F**. The second happens with chance w ÷ F, so the mean cost is w.
  Flick at 1 %, r40: 7.9 % × 63 ÷ 840 ≈ **0.6 % of flicks cost 0.84 s**. r150: 12.1 % × 111 ÷ 840 ≈ **1.6 %**. A mean of 5 and 13 ms a flick.
* **w ≥ F** (small frames, or c725's 0.16 s frames under a 0.55 s hold). The wait reaches the reader whole, rounded up to a frame. Bytes written meanwhile ≈ rate × w: 0.3 MB at r40, 7 MB at c725.
* **When the older list names the same first frames** (a slow scroll onward, RUN), the server writes what the newest list also wants, and **nothing** is seen. A hold is felt only after a jump, a turn, or a flick's end.

**Today's asks**, the same: four committed asks keep the server busy with old frames, and a held ask behind a lost one waits the same srtt. The list adds no wait that today does not have, except on flicks.

## 4 · The ways, side by side

The WebTransport specification (Candidate Recommendation Snapshot, 30 July 2026) and Chromium's `web_transport.idl` (`main` at `d2c5c62b4e`) both offer what the ways below need, **read**: `createUnidirectionalStream(options)` with `sendOrder` and `waitUntilAvailable`, a `datagrams` duplex stream, and an abort of a send stream. The specification's stream ID is "a new stream ID that is valid and unique"; RFC 9000 §2.1 says "successive streams of each type are created with numerically increasing stream IDs". RFC 9221 §5.2: "DATAGRAM frames are not retransmitted upon loss detection". `WebTransportDatagramDuplexStream` has `readable`, `createWritable`, `maxDatagramSize` and the age and buffer settings, and no acknowledgement of a datagram sent (**read**, its IDL). wtransport 0.7.2, the server's crate, has `accept_uni`, `RecvStream::id`, `receive_datagram` and `max_datagram_size` (**read**). Today the server accepts no stream from the client but the control stream (`server.rs`, **read**).

| way | the wait left | new on the wire | state and lines (estimates, not written) | the WebSocket |
| --- | --- | --- | --- | --- |
| **as built** | §2's held column | nothing | 0 | the same: TCP is one ordered stream, and a lost segment holds every later byte |
| **a stream for each list, with a number** | §2's own column: only the newest list's own loss, about 1 srtt | a uni stream per list (its header of a few bytes) and a field `n` | page: open, write, close, about 8 lines. Server: an accept loop per session, a bounded read, the newest `n` kept, the list handed to the slot beside the channel (`asks.rs` of `way.diff`). About 40–60 lines and tests, the raw QUIC path too | keeps the control stream: two carriers for one message |
| **the same, ordered by the stream's own ID** (found here) | the same | a uni stream per list; **no field** | as above, less the field. The page opens each stream after the last one's promise resolves, so IDs follow the lists (RFC 9000 §2.1). That Chromium allocates the ID at creation is **theory, not read in its source** | as above |
| **a datagram with a number, the last one repeated** | if the list and every repeat are lost, the server keeps an older list **until the next gesture**: unbounded. The page cannot know a datagram arrived (no acknowledgement in the API), so the repeats are blind; a reliable copy is still needed | a datagram per list and its repeats, and `n`; `maxDatagramSize` caps the list's length | a timer and repeat count on the page; a datagram reader and `n` on the server; and the stream kept for the reliable copy | none: three paths |
| **the older list's stream reset once a newer is sent** | a stream for each list already gives this wait. On the one control stream it is impossible: part of a stream cannot be reset | `RESET_STREAM_AT` (the specification: "WebTransport always uses the RESET_STREAM_AT frame to ensure reliable delivery of the stream header") | an abort per list on the page; the server ignores reset streams. It saves only the resend of an older list, a few tens of bytes | – |
| **the list repeated once after a gesture**, on the same stream | **no gain**: the repeat waits behind the same hole (RFC 9000 §2.2) | a duplicate list | a timer for the gesture's end | the same |
| … on a stream of its own | the newest list's own loss falls from p to about p² under independent loss; under a burst longer than the repeat's delay, no gain | a stream and a duplicate per gesture | the first stream-per-list way plus a timer | as built |

**Why the wire's `generation` was removed, and whether it holds here.** `docs/adr/reject-server-cancel.md` §3: "**In this stack, cancel arrived too late to matter.** … frames were already handed to QUIC — not sitting in the server deque." `generation` belonged to `CancelFrames` (the glossary: "a request's identity, moved by `cancel`"; `docs/WIRE.md`: "`CancelFrames`, `generation` and `RequestPath` were removed"). That reason was about taking back frames already committed. A number on a list orders the lists; it takes nothing back. **So the reason does not hold here**, but the number is still not needed: one stream carries the lists in order today, and a stream for each list carries the order in its ID.

## 5 · Verdict

**As built**, and the spec's §3 line reads (proposed, not edited): "On an uplink that loses packets, a lost list holds back the lists after it for about one round trip, or a probe timeout when nothing is moving, as a lost ask does today. It is felt only at a gesture's end, after p × (lists sent in the last round trip) of gestures (LIST-ON-A-LOSSY-UPLINK §2). No carrier is added: a stream for each list, ordered by its ID, is the one that would remove it, and it is kept for the day a reader's uplink shows the need."

Why not the stream per list now: (1) It removes only the older lists' share. The newest list's own loss, which is most of the risk on every gesture but flicks and bursts, stays. (2) On the fixture's whole 2 MB frames, the share it removes costs 5 to 13 ms a flick on average at 1 % (§3). (3) It needs a second carrier beside the WebSocket and an accept loop per session, against the spec's promise 6 (simpler). (4) No loss on the uplink has been measured, and how common 1 to 3 % is on a phone's uplink is **not known**. The case that would turn the verdict is flicks over small frames on a long round trip (§3, w ≥ F), with 1 to 3 % loss on the uplink: there the hold reaches the reader whole, 12 to 33 % of flicks at r150 under Cubic, about 0.1 s each.

**Limits.** No run, no phone, no lossy uplink measured. The send times are the rig's gestures on one fixture, dbts_b1 (50 frames of about 2.1 MB, D = 15), and SMALL, on three emulated links under `cubic-restart`. The model's recovery is §1's theory with Chromium's constants from quiche's `main`, not from a reader's version. Every gesture is assumed to have frames flowing down. ACK-only packets on the uplink are assumed never to be lost themselves; losing them only delays detection, so the waits are lower bounds on that count.

## For the owner, in plain words

Your worry is right in kind. All lists go up one lane that keeps them in order. If the packet carrying one list is lost, the lists behind it wait until it is sent again, and that takes about one round trip. It takes longer only when nothing else is moving, as at the opening: then the phone waits for its own timer, about 0.1 to 0.3 s on the test links. Today's asks wait in exactly the same lane in the same way, so this is not new with the list.

How often does it matter? Only at the end of a gesture, and only if the server, still working from the older list, is sending something you no longer want. A worked example: you flick through the series on the 150 ms test link, where the round trip under load grew to about a quarter of a second, and 1 in 100 packets going up is lost. A flick sends 20 lists. About 13 of them fall in the last round trip, so about 12 % of flicks end with the newest list a little late, by about a tenth of a second. With the large test frames you mostly would not see it, because the server is in the middle of a frame anyway: the delay shows on about 1.6 % of flicks, and then as one frame's time, almost a second at 20 Mbit/s. With small frames you would see the tenth of a second itself.

A counter or a generation is not needed to fix the order: the lane already keeps it. The fix, if you want one, is to give each list its own small lane. Then a lost old list no longer holds the newest, and the lane's own number, which QUIC gives anyway, tells the server which list is newest. It would remove most of the flick cases, about 12 % down to 1 %. It would not help when the newest list itself is lost, it does not exist for the WebSocket, and it is about 50 lines of server and page code. Sending lists as datagrams is worse: a lost one is never resent, so the server could stay on an old list until you touch the screen again.

My recommendation is to leave it as built until a phone on a real lossy uplink shows flicks over small frames waiting, and then to build the one-lane-per-list version.
