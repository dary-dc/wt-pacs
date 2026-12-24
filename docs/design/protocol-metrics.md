# The messages judged by our own metrics, and the ideal one written out

**A page for the owner and the team; nothing is built or decided here.** Asked by the owner on 2026-12-24: at each
gesture the page sends one ask, an ordered list of frame indexes; the server keeps that one list as its queue (the one
that also names the disk's next reads) and sets the pace; a new list always replaces the last; the list has a cap; fewer
asks go up; the server holds one bounded list a session. And: our own metrics for the best protocol, theory first, then
the ideal one; a design is not judged by the faults of one build of it. Written 2026-12-24 on `claude/messages-by-metrics`
(`claude/release-v0` `c5089e005` with `claude/ideal-protocol` and `claude/want-message-trial` merged in). Labels:
**read** (code or a page here), **source** (quoted from outside, dated), **derived** (arithmetic shown), **theory**,
**measured** (a run, named). Nothing was run for this page. It extends [`protocol.md`](protocol.md), which it does not
repeat; the build it cites is [`../transport/evidence/want-on-the-wire.md`](../transport/evidence/want-on-the-wire.md).

## In plain words, first

Five ways to say what the reader wants were scored against the same measures. Three of them are really one idea: the
page tells the server the frames it still lacks, in order, and each new list replaces the old one. The owner's list of
indexes, the list as ranges we built (C+), and today's asks with a running list that is not ended by an ask all say the
same thing; they differ in how they write it down. Written as ranges, a whole series is one entry, so a cap on the
list's length never starves the link; written as plain indexes, the list must hold at least a round trip's worth of
frames or the link goes idle between lists, which on small frames and fast links is tens of frames (the table in §3).

What the build showed: the list sends each frame once and is as fast as today's messages, **but only with the server
held back from running far ahead**, and that hold costs about a seventh of the time on the slower test link's scroll,
for today's messages as much as for the list. So the price of the list is not the list: it is how the server is kept
from writing too far ahead. This page explains why that hold is costly (the QUIC library counts bytes it has already
delivered against it, and a held-back sender stops growing its congestion window: §3.2), and proposes the ideal in which
the server writes ahead freely but does not start a frame again while its first copy is still being sent (§6).

"Fewer asks up" holds on a jump (1 message against 6–8, measured) and on the opening; it does not hold on a scroll,
where the list as built sent one message every step (27 against today's 20 on the return cell, measured). The ideal
sends a new list only when what the server will send next changes, which theory says is no more often than today.

| | today (A) | owner's list (L) | list as ranges (C+, built) | one queue, asks first (D) | reader's position (B) |
| --- | --- | --- | --- | --- | --- |
| **wait at a jump** | J behind ≤ 3 held asks (theory); 1.46 s / 3.47 s (r40 / r150, measured) | J passes unwritten frames (theory) | 0.90 s / 3.85 s for C (measured; C+ not run on JUMP) | as A | as L |
| **link idle while frames are wanted** | yes when wanted frames are not consecutive and 4 frames < a round trip's bytes (§4: 47 % of the link at 50 kB, r150, derived) | no if the cap ≥ §3's smallest safe cap | no: a whole series is one range | no (the list runs on) | no |
| **bytes sent for each byte needed** | 1.000 (measured, trial cells); 1.00 on a jump with `fill_ended` (measured, PR 667) | as C+ (theory) | 1.000–1.010 with the held-back server (measured) | 1.00 (theory) | needs a memory of what was sent (refused, protocol.md §7) |
| **ways to lose a frame** | 0 | 0 if each list names what the page lacks (theory) | 0 (read) | 0 | as many as its memory skips (protocol.md §7) |
| **server holds a session, bound** | ≤ 8 asks + a list's two ends (read) | one list ≤ cap | one list ≤ cap entries | asks + a list | a few numbers, and the order's rule |
| **cost found** | the 4-ask limit (§4) | the cap against an idle link (§3) | the hold's 14 % on r150's scroll, A's too (measured) | three message kinds, the client's run logic | a second copy of the order (ordering ADR) |

The deciding metrics are the first five rows; why, §1. **The recommendation: the list, written as ranges, with no
hold on the server's pace and one rule — a frame is not started again while its first copy still has bytes the server
has not sent** (§6). It is unproven: the smallest trial that could refute it is in §6, after the owner reads this.

## 1 · The metrics, before any candidate is scored

Each: its unit, how it is computed, why a reader or we care. **D** = decides; **T** = only breaks a tie.

| # | metric | unit, computed as | why | |
| --- | --- | --- | --- | --- |
| 1 | round trips to the first frame | RTTs from the dial to the first frame's last byte, less the frame's own time on the link | the first picture (`README.md` §Purpose: "a fast first picture") | D |
| 2 | the wait at a step, a jump, the open | ms from the gesture to its picture (the viewer's `steps`) | what the reader feels: "low latency on every jump" | D |
| 3 | can the link idle while frames are wanted | yes/no, and the fraction of the link rate reached (derived) | "a fast full fill"; idle seconds are a fill the reader waits for | D |
| 4 | bytes sent for each byte needed | frame bytes the server wrote ÷ bytes of the frames the preset keeps (the owner's rule, 12-23) | data and battery on a phone; a frame should be sent once | D |
| 5 | ways to lose a frame | count of paths where a frame named is never sent | the owner, 12-24: "the server must not become a way to lose a frame" | D, must be 0 |
| 6 | what the server holds a session, and its bound | bytes, and whether a client can make it grow | the server is protected only if every session is bounded | D, must be bounded |
| 7 | how long what is already written delays a jump | bytes written ahead of a jump's frame ÷ the link rate | the part of metric 2 the protocol sets | T, it feeds 2 |
| 8 | where frames queue | the server's queue, quinn's buffer, the network, the client | says which of 7's bytes can still be re-ordered | T |
| 9 | messages and bytes up a gesture | count and B, sent from the gesture to one second after | the owner's "fewer asks"; bytes up are under 0.1 % of a frame's (protocol.md, its advocate for A) | T |
| 10 | what happens when a list, a frame or the connection is lost or crosses another | the case table (§3) | each case is either a loss (5) or a waste (4) | T, it feeds 4 and 5 |
| 11 | what the server knows ahead for its reads | frames the disk can read ahead of the send | a read that starts sooner hides the disk; today 8 asks (`ASKS_AHEAD`) or a list | T |
| 12 | message kinds, states and lines on each side | counted, with tests | the code a newcomer must keep true | T |
| 13 | how it reads to a newcomer | the rule in one sentence, or not | the same | T |
| 14 | the same over WebTransport, raw QUIC and WebSocket | does each property hold on all three | one protocol, three wires; a WebSocket is one ordered stream | T |

*Why these five decide:* metrics 1–3 are the reader's (the product's stated purpose), 4 and 5 are the owner's rules,
6 is the server's safety. Messages up (9) do not decide: tens of bytes against megabytes of frames (measured: under
1.3 kB a visit up against 50–160 MB written, want-on-the-wire.md). Lines (12) decide only between candidates that tie
on 1–6, which is where the evidence puts L, C+ and A today.

## 2 · The candidates at their best

* **A, today's** (protocol.md §2 A, read): `request_frame` up to `askDepth` 4 owed, topped up as each lands; an
  ascending run of ≥ 4 as `stream_frames`; an ask ends a running list. At its best: `fill_ended` (PR 667) and the
  advocate's three changes (protocol.md §Advocates).
* **L, the owner's list:** `{"op":"want","frames":[i, j, k, …]}`, ordered, capped, replaces the last; the server's one
  queue. At its best it leaves out of each list the frames already arriving (C+'s rule 2, below).
* **C+, the list as ranges** (built, lab key `wantOnWire: "lessArriving"`): the same, each entry a range `[a, b]`; frames
  whose head has arrived left out and kept owed; the server's bytes ahead held by `--send-window-bytes`.
* **D, one queue with asks ranked first** (`--fill-resumes-after-asks`, read in `planner.rs`): A where an ask does not
  end the running list; the asks go first.
* **B, the reader's position**, the server computing the order (protocol.md §2 B).

**L and C+ are one design.** A list of indexes and a list of ranges carry the same ordered set; ranges are its
run-length encoding, and a range of one frame is an index (derived). They differ only in the cap's effect (§3) and in
bytes up (§5). **D is the same design again, written in two messages**: its running list is the queue and its asks are
the list's head; what D cannot say is "the rest of the list changed" without ending the run. So the real choice is
between today's asks-and-runs (A, D) and one replacing list (L = C+), and B, which moves the order to the server and
stays ruled out by the ordering ADR for the reason protocol.md §4 gives (the order rests on state only the client has).
No other candidate found dominates these: MoQ's subscribe with updates is C with a request id and an answer to each
update (protocol.md §2 F).

## 3 · The hard points of the list

**3.1 A frame half sent when the new list comes.** Two answers, simplest first. *(a) Left out by the client:* the page
keeps the frames whose head has arrived and whose body has not, leaves them out of the list, and keeps them owed; the
server finishes every stream it started (`docs/adr/stream-shape.md`). Built in C+ (+5 lines, read). It catches a frame
once its head has crossed; a frame the server has written whose head is still on the way is named again and written
again, at most the bytes the server writes in about a one-way delay (theory). *(b) Known to the server as the one it is
writing:* a frame named in the new list whose stream still has bytes the server has not handed over is not started
again; the stream is re-ranked to its new place (`SendStream::set_priority`, read in quinn 0.11.11). This needs no
memory of the session, only of open streams, so it adds no way to lose a frame as long as "open" means **bytes not yet
handed to quinn**: a stream whose bytes are all handed over may already have landed and been let go by the page, and a
frame named then must be sent again (theory). (a) and (b) together leave as duplicates only frames written in full
whose head has not arrived.

**3.2 The pace, and r150's 14 %.** A server that writes far ahead makes a jump wait behind what it wrote, unless what it
wrote can still be re-ordered: frames in quinn's buffer are re-ranked by priority, bytes in the network are not (theory,
read: today's asks pass buffered fill bytes by `fill_priority`). C wrote half again as many bytes (1.46–1.55 ×,
measured) because a 10 MB send window let whole frames sit written and unsent while the next list named them again.
C+ held the window to 162 500 B on r40 and 1 750 000 B on r150; derived for r150 was 437 500 B (rate × (RTT + 25 ms)),
which took 4.2 × A's scroll; 875 000 B took 89.4 s against A's 26.9 s; 1 750 000 B 30.9 s (measured, the calibration).
At the window run, A+ was 14 % slower than A on r150's scroll and within 6 % elsewhere (measured).

Why (theory; *not measured*). quinn's window is not "bytes unsent": "Maximum number of bytes retained from application
writes across all streams of a connection. Acknowledged data continues to count against this limit until its storage is
released. This can keep writes blocked while earlier data is awaiting acknowledgment or only part of a buffer has been
acknowledged." (source: quinn-proto 0.11.19 `TransportConfig::send_window`, read in its source). In its `SendBuffer` a
segment is released only once the acknowledged prefix passes all of it (`ack`, `buffered()` = unacked + `front_trimmed`,
read), and the server hands each frame's body to quinn as one `Bytes` (`write_frame`, `link.rs`). So the window must
hold the bytes in flight, the bytes acknowledged but not yet released, and the bytes unsent; it is a bound on all three,
used here to bound the third. Two consequences:

1. *Segments held whole.* If each write took a whole window, sending would go in window-sized blocks with an idle round
   trip between them: link use W/rate ÷ (W/rate + RTT + 25 ms), about 0.5 at the derived windows on **both** links
   (r40: 65 ms ÷ 130; r150: 175 ÷ 350; derived). r40 tied A at its derived window, so this is **refuted as the whole
   cause** by the same calibration.
2. *A held-back sender stops growing its window.* "When bytes in flight is smaller than the congestion window and
   sending is not pacing limited, the congestion window is underutilized. This can happen due to insufficient
   application data or flow control limits. When this occurs, the congestion window SHOULD NOT be increased in either
   slow start or congestion avoidance." (source: RFC 9002 §7.8, fetched 2026-12-24). A window near the BDP keeps the
   sender short of data much of the time, so cwnd grows only in the moments it is not, and a long round trip makes each
   of those moments rarer and each growth step slower: the 150 ms link pays, the 40 ms one hardly (theory). It predicts
   cwnd under the BDP (375 kB at r150) through A+'s scroll at 437 500 B, and near it at 1 750 000 B. **Not refuted;
   not tested.** The check: the `session path` line's cwnd samples on r150 at the two windows, two visits each.

Either way the conclusion holds: **the send window is the wrong lever for the list**, because it bounds what is
delivered as well as what is unsent. The ideal bounds what is unsent only, through 3.1 (b), and leaves quinn's window
at its 10 MB (theory).

**3.3 The cap against an idle link.** The server runs dry if its list ends before the next one arrives. The page sends
the next list once it sees what landed, so the list must hold, past the frame being sent, the bytes sent in a round trip,
the ack delay and the page's own turn: smallest safe cap K = ⌈rate × (RTT + 25 ms + 16 ms) ÷ frame⌉ + 1 (derived;
25 ms QUIC's default ack delay, RFC 9000 §18.2; 16 ms one animation frame, *assumed*; RTT idle, as a held-back sender
does not fill the queue).

| link (rate, idle RTT) | 50 kB frame (*assumed*, no fixture here) | 463 kB (`dbts_b1` lossy, median) | 2.15 MB (`dbts_b1` exact, median) | bytes a round trip |
| --- | --- | --- | --- | --- |
| r40 (20 Mbit/s, 40 ms) | 6 | 2 | 2 | 202 kB |
| r150 (20 Mbit/s, 150 ms) | 11 | 3 | 2 | 478 kB |
| cellular p10 rate, p10 RTT (18, 17) | 4 | 2 | 2 | 130 kB |
| cellular p50 (103, 26) | 19 | 3 | 2 | 863 kB |
| Wi-Fi p50 (218, 10) | 29 | 5 | 2 | 1.39 MB |
| cellular p90 rate with p90 RTT (309, 52), a worst pairing, not a measured pair | 73 | 9 | 3 | 3.59 MB |

Rates and RTTs: [`../transport/link-conditions.md`](../transport/link-conditions.md) §Link profiles (Ookla open tiles,
2026 Q3). Frame sizes: `lab/transport-waste/sizes.json`. Under load the RTT is far longer (cellular p50 825 ms, Wi-Fi
251 ms, the same table), but those bytes are in the network queue, already written: they lengthen the jump's wait
(metric 7), not the cap.

So "one ask a gesture" holds for a window that fits in the cap, and fails for **a whole series** written as indexes:
the page must send a new list every K − (frames a round trip) frames, ⌈N ÷ (K − b)⌉ lists for N frames (derived), and a
cap of 64 indexes on Wi-Fi p50 at 50 kB sends one about every 35 frames. **Written as ranges, a whole series is one
entry**: the cap bounds the server's memory (8 B an entry, derived) without bounding how far the list reaches. So the
cap is counted in entries, a range being one: 1 024 entries is 8 KiB a session (derived) and holds any window
*nearby* makes (33–65 ranges at 65 frames, protocol.md §2 C).

**3.4 A list that crosses frames landing.** The list names frames whose head had not arrived when it was built; those
landing meanwhile are named again. With 3.1 (a) and (b) the frames written again are those written in full whose head was
still on the way: at the C+ windows, 3 frames in 16 visits, all on r150 (measured). Without the hold, bytes in flight
are cwnd: up to the BDP plus the relay's queue (375 + 255 kB at r150, derived: 170 packets of about 1.5 kB), under a
frame of 2.15 MB, so at most one frame a list and mostly one already arriving (theory).

**3.5 Several gestures in one round trip.** Each list replaces the last; the server acts on the newest it has read, as
MoQ allows ("A receiver of multiple REQUEST_UPDATE messages on the same stream MAY coalesce their processing by applying
only the cumulative result", draft-ietf-moq-transport-23 §9.5, quoted in protocol.md §3). The page sends at most one an
animation frame (theory). No case needs an answer from the server.

**3.6 A re-dial.** The list said again is the whole state: it names what the page lacks, so no `have` is needed; the
new session starts with an empty queue and empty open streams (theory, read: today's `reaskOwed` does the same with
asks).

## 4 · What the four-asks limit costs today

Under A, frames not in an ascending run go as asks, at most `askDepth` 4 owed (`downloader.js` `cfg`, read). Each frame
takes a round trip plus its own time on the link, four at a time, so the link reaches min(1, 4f ÷ (rate × RTT + f))
of its rate (derived). Under *nearby* the order alternates sides (`wantOrder`, three ahead for one behind), so a
moving window is asks, not runs (protocol.md §2 A).

| link | 50 kB (*assumed*) | 463 kB | 2.15 MB |
| --- | --- | --- | --- |
| r40 | 1.00 | 1.00 | 1.00 |
| r150 | **0.47** | 1.00 | 1.00 |
| cellular p50 | **0.52** | 1.00 | 1.00 |
| Wi-Fi p50 | **0.62** | 1.00 | 1.00 |
| cellular p90 rate, p90 RTT | **0.10** | **0.75** | 1.00 |

So on the fixtures measured here (frames of 0.46–2.2 MB) the limit costs nothing; on small frames and long or fast
links it halves the fill or worse (derived; no small-frame fixture has been run). A list of any form has no such limit.
This is a waste the reader would pay on small-frame series; its fix is the choice of messages this page informs, so no
separate fix row is appended (a fix inside A would raise `askDepth` to K of §3.3, which is the list under another name).

## 5 · What the build already said

Counted (non-blank lines, product code, want-on-the-wire.md §The count and the addendum, read): C+ adds **50** lines to
the client and would remove **142**; adds **41** to the server and would remove **117**. Not built: the opening list
riding the dial, the *wider* preset's keep part, the WASM and native clients. It **tied** today's under the same window
(C+ within 1.000–1.050 of A+'s wait, x 1.000–1.010; measured, 64 visits, r40 and r150, headless Chromium in one 4-core
cloud container, `dbts_b1`'s sizes as padded codestreams). It sent **more** messages on RETURN (27 against 20) and the
same on SCROLL (35); one against 6–8 on JUMP (measured).

*When "fewer asks" holds* (theory, from the rows' counts). A sends an ask only for a frame the window gains and nobody
owes; C sends a list at every change of the window, including a turn whose frames are already owed. Fewer holds on a
jump (the whole new window in one list) and on the opening (one list; today's opening rides the address, 0 messages);
it fails on steps that only re-order owed frames. The ideal (§6) sends a list only when its first K entries (§3.3)
change, the part the server will send before it could hear again: on a turn over owed frames that is 0 messages,
not one (theory; it would bring RETURN's 27 to at most A's 20, a prediction for the trial).

Computing the list costs little (measured, 2026-12-24, node 22 on one desktop core, `wantOrder` with the first 64
written as JSON, median of 400: 0.015 ms at 50 frames, 0.48 ms at 2 000 in groups of 1, 0.13 ms at 2 000 in groups of
8; not on a phone).

## 6 · The ideal one, written out

**On the wire.** Up, one kind: `{"op":"want","order":[e, …]}`, `e` a frame `n` or a range `[a, b]` (descending when
`a > b`), at most 1 024 entries, replacing the last. Down: the frame's envelope (unchanged), `frame_error` for a frame
out of range (unchanged), the closes. Gone: `request_frame`, `stream_frames`, `end_stream`, `end_session`; the exact
frame is a `want` of one on the exact session (or `N + i` at the head of the one session, protocol.md §10); the opening
list rides the address as `?want=` in the same form (today's `?ask=`). Bytes up: 35 B for a few ranges (measured, C's
want), about 4 B an index more (derived).

**The server's loop** (theory, at most a screen in code):

```
on want(order):            queue = order, cut to 1 024 entries; the disk reader reads ahead along it
loop:
  next = first frame of queue not sent since the last want, nor open (bytes not yet handed to quinn)
  an open frame named in queue: re-rank its stream to its place (set_priority); never start it twice
  write next on a stream of its own, ranked by its place; quinn's window left at its own 10 MB
on frame out of range:     frame_error, go on
```

"Sent since the last want" is the walk's position in the current list, discarded with it; nothing of the session's past
decides what is sent, so a frame named again is sent again (the owner's rule) unless its first copy is still open.

**The page's loop** (theory):

```
on gesture:   build the order (wantOrder, as today); drop frames held, and frames whose head has arrived (kept owed)
              send want if its first K entries (§3.3) or its set differ from the last sent; at most one an animation frame
on land:      the frame is held; if the list's remaining unsent part is under K frames, send it again
on fail, stop, timeout, decoder lost, cache let go:  the frame is no longer owed; the next want names it
on re-dial:   send the want, whole, on the new session
```

**The metrics it should meet** (predictions, *theory*): round trips to the first frame as today (the list rides the
address); a jump's wait no more than A's on the trial's cells, beyond the A/A spread; the link never idle while the
list has frames (no cap below §3.3's, ranges for a whole series); x ≤ 1.05 on RETURN and SCROLL at r40 and r150
**without** the send-window lever; 0 frames owed when a session ends that never landed nor failed (no loss); one list
≤ 8 KiB a session; messages up on RETURN ≤ A's 20; the same on WebSocket and raw QUIC, where on a WebSocket "open" is
the frame being written to the socket and nothing re-ranks.

**The smallest trial that could refute it.** The trial's rig, fixture and links (`lab/want-message/`), arms A and I (C+
with the window lever off, rule 3.1 (b) added in the server and the send rule above in the page), cells JUMP, RETURN
and SCROLL, 4 rounds, interleaved by `lab/order.mjs`, protocol pre-registered before its first counted row. Refuted by
any of: I's x over 1.05 in a cell's median; I's wait over A's by more than 10 % in a cell's median; any frame owed and
never landed; messages up over A's on RETURN. The build is its own row, after the owner reads this.

## Advocate for today's messages

*To be written by a fresh session that wrote none of this page (pending in this draft).*
