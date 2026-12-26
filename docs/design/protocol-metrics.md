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
*Corrected in place 2026-12-24 after a blind review:* the observable the first recommendation said was missing exists
(§3.1), metric 2 is now scored by a cell's slowest step (§1), and the cap is kept apart from the refill threshold (§3.3).
*Corrected again after a second blind review:* the skip's rescue read from the code (§3.1) and the recommendation rescored by
the slowest step (below).
*Corrected a third time after a third blind review:* §6's page loop sends the want when a frame is owed again, and the
re-send rule fires only for a frame skipped (§3.1, §6).
§7 (2026-12-24, at the owner's ask) judges the list of indexes and the list of ranges apart.
Every measured number here is from one 4-core cloud container, headless Chromium, `dbts_b1`'s sizes as padded
codestreams, medians of 4 visits a cell, a userspace relay at r40 and r150: a function of that rig, not a phone's.

## In plain words, first

Five ways to say what the reader wants were scored against the same measures. Three of them are really one idea: the
page tells the server the frames it still lacks, in order, and each new list replaces the old one. The owner's list of
indexes, the list as ranges we built (C+), and today's asks with a running list that is not ended by an ask all say the
same thing; they differ in how they write it down. Written as ranges, an ascending whole series is one entry; in the
nearby order most ranges are single frames, so the page must send the next list while the server still has a round
trip's bytes of this one to send, or the link goes idle between lists (§3.3).

What the build showed: the list sends each frame once and is as fast as today's messages held back the same way,
**but it was built only with the server held back from running far ahead**. Today's messages sent each frame once with
no hold. On the slower test link the two trade: unheld, today's messages finished the scroll's steps sooner (26.8 s in
all against the held list's 32.2 s), but their slowest step was longer (3.1 s against 1.8 s; on the return 2.7 s against
1.2 s), and held back the same way they matched the list (measured, §1's metric 2). So on r150 the hold helps the step
the reader waits on, for both designs, and on the scroll costs the sum. The hold is costly for the list (the QUIC library counts bytes already
delivered against it, and a held-back sender stops growing its congestion window: §3.2, theory), and the list can do
without it: the server already learns, for each frame's stream, when the page's QUIC has acknowledged all of it (§3.1),
so a frame named again while unacknowledged need not be written again. That design is not built.

Today's messages have one cost the list does not: at most four frames are asked at a time, which on small frames and
long or fast links leaves the link idle half the time or more (§4, derived). That has a fix inside today's messages,
already decided in principle: ask as many at once as the link needs (`docs/adr/client-window-depth.md`).

"Fewer asks up" holds on a jump (1 message against 6–8, measured) and on the opening; it does not hold on a scroll,
where the list as built sent one message every step (27 against today's 20 on the return cell, measured). The ideal
sends a new list only when what the server will send next changes, which theory says is no more often than today.

| | today (A) | owner's list (L) | list as ranges (C+, built) | one queue, asks first (D) | reader's position (B) |
| --- | --- | --- | --- | --- | --- |
| **wait at a jump** | J behind ≤ D − 1 held asks (theory); 1.46 s / 3.47 s (r40 / r150, measured) | J passes unwritten frames, but waits behind cwnd in flight (theory) | 0.90 s / 3.85 s for C (measured; C+ not run on JUMP) | as A | as L |
| **slowest step**, RETURN · SCROLL, r40 / r150 | unheld: 1 160 · 856 / **2 734 · 3 114** ms, 2 steps over 3 s on r150's SCROLL; held as C+ (A+): 992 · 990 / 1 178 · 1 230, none (measured) | not built | held: 995 · 996 / 1 157 · 1 796 ms, none over 3 s (measured); unheld on `stopped()` (I) not built | as A | not built |
| **link idle while frames are wanted** | at `askDepth` 4, yes when 4 frames < a round trip's bytes (§4: 47 % of the link at 50 kB, r150, derived); at the ADR's D_min, no (theory) | no if each list is sent again at §3.3's refill threshold (theory) | no | no (the list runs on) | no |
| **bytes sent for each byte needed** | 1.000 (measured, trial cells); 1.00 on a jump with `fill_ended` (measured, PR 667) | as C+ (theory) | 1.000–1.010 with the held-back server (measured) | 1.00 (theory) | needs a memory of what was sent (refused, protocol.md §7) |
| **ways to lose a frame** | 0 | 0 if each list names what the page lacks and the page re-sends it for a frame named again that does not land (§3.1, theory) | 0 (read) | 0 | as many as its memory skips (protocol.md §7) |
| **server holds a session, bound** | ≤ 16 commands (8 in hand, 8 in the channel) + a list's two ends (read) | one list ≤ cap | one list ≤ cap entries | asks + a list | a few numbers, and the order's rule |
| **cost found** | the 4-ask limit (§4), fixed by D_min in the ADR, not built; unheld, r150's slowest steps 2.3 and 2.5 × A held (not explained, §3.2) | the cap and the refill threshold (§3.3) | built held: the sum of r150 SCROLL's steps +20 % against unheld A (32.2 s against 26.8), +5 % against A+, its slowest step 1.46 × A+'s; unheld, frames buffered and no longer named still go out (§3.1, theory) | three message kinds, the client's run logic | a second copy of the order (ordering ADR) |

The deciding metrics are §1's 1–6; the table has rows for 2 to 6 (metric 1 ties: every candidate's opening rides the
address). **The recommendation, scored by §1's metric 2 (a cell's slowest step), provisional until §6's trial:** no
candidate meets every deciding metric on today's evidence. By the slowest step the measured best is A held (A+): on
r150 2.3 and 2.5 × better than A unheld (1 178 · 1 230 against 2 734 · 3 114 ms), of A, A+ and C+ A unheld the only one with steps over
3 s (C, the list unheld, has 3 and 5); on r40 better on RETURN (992 against 1 160), worse on SCROLL (990 against 856); C+ ties it on r150's RETURN and
loses its SCROLL (1 796). A+ is not recommended to run: it lengthens the sum on three cells of four (+14 % on r150's
SCROLL, r150's RETURN within 1 %), and its window is a number per link found by calibration on the one rig (162 500 B
on r40, 1 750 000 B on r150; the window derived from the link took 4.2 × A's scroll, one visit a window, §3.2), which no rule here gives for
a phone's link. So **neither is chosen on this evidence**: today's messages unheld keep running, though they score worst
on r150's slowest step, only because a change needs A+'s window by a rule or I measured; today's at their best
(`askDepth` by the ADR's D_min, `fill_ended`, PR 667) are the arm to beat. I, the list without the hold, on `stopped()`
with §3.1's re-send rule, is buildable; theory gives it the unheld x, not the held step: A's slow unheld steps are not
explained (§3.2, §7.4) and may reach an unheld list too. §6's trial, with A at its best, A+ and I, decides.
*§6's trial ran 2026-12-25* ([`evidence/list-without-a-hold.md`](evidence/list-without-a-hold.md)): I refuted in 6 of 8
cells against A at its best, which does not ship. *Corrected the same day* ([`evidence/list-with-a-bound.md`](evidence/list-with-a-bound.md) §1):
against A as shipped it ties JUMP on both links and both SCROLLs, is mixed on RETURN and loses r150's BURST (*corrected
2026-12-25, that page's §1 point 1:* this said it halves r40's JUMP, the relay's drops on two A visits, and loses BURST
on both links, r40's the walk's second copies); its
jump loss is the unbounded begun bytes A shares at depth 4, not the message; messages up are T here (§1), though §6
listed them among its refutations, and §7.3 derives no saving on one-frame steps; the burst's x 1.084 was the server's
walk, fixed; small frames and groups of 8 did not run. *The list with a bound on what the server has begun ran
2026-12-26* ([`evidence/list-with-a-bound.md`](evidence/list-with-a-bound.md) §9): refuted by the advocate's bar alone (r150's
JUMP 0.95 × A + 839, every arm tied there), winning BURST 0.38–0.68 × and SMALL's refill; the bound alone ties its asks.
At r40 its opening dial was made twice in 1 visit in 6 (the trial's build, not explained). Today's messages stay;
taking the list on its BURST and SMALL wins is the owner's call. *Its small-frame jump loss explained 2026-12-26* ([`evidence/list-small-jump.md`](evidence/list-small-jump.md)):
the lab's rank put the head under the frames its want raised; ranked at its place in the want, it ties today at r150
(0.88 against 0.79 s, within spread) and the bound alone at r40 (0.14 s).

## 1 · The metrics, before any candidate is scored

Each: its unit, how it is computed, why a reader or we care. **D** = decides; **T** = only breaks a tie. The table went
up in the same commit as the first scores (`6280a3e9d`), so "before" is the page's order, not shown by its history.

| # | metric | unit, computed as | why | |
| --- | --- | --- | --- | --- |
| 1 | round trips to the first frame | RTTs from the dial to the first frame's last byte, less the frame's own time on the link | the first picture (`README.md` §Purpose: "a fast first picture") | D |
| 2 | the wait at a step, a jump, the open | ms from the gesture to its picture (the viewer's `steps`); a cell scored by its **slowest step** (the median over visits of each visit's longest), its steps over 3 s and the sum of its steps quoted beside it. Chosen 2026-12-24 after the rows were read, on the review's finding that the sum hid the step: post hoc | what the reader feels: "low latency on every jump", which is each step's, not their total | D |
| 3 | can the link idle while frames are wanted | yes/no, and the fraction of the link rate reached (derived) | "a fast full fill"; idle seconds are a fill the reader waits for | D |
| 4 | bytes sent for each byte needed | frame bytes the server wrote ÷ bytes of the frames the preset keeps (the owner's rule, 12-23); every x quoted here divides by distinct frames written, so a frame sent once and not needed counts 1.000 there; the owner's form is not measured here: its nearest, `summary.py`'s *x taken* (written ÷ the downloader's arrivals; A and A+ 1.031–1.094 on RETURN, C+ 1.000), is not used, the tally being read while frames are still on their way (want-on-the-wire.md §Protocol); it counts against whichever candidate runs further ahead | data and battery on a phone; a frame should be sent once | D |
| 5 | ways to lose a frame | count of paths where a frame named is never sent | the owner, 12-24: "the server must not become a way to lose a frame" | D, must be 0 |
| 6 | what the server holds a session, and its bound | bytes, and whether a client can make it grow | the server is protected only if every session is bounded | D, must be bounded |
| 7 | how long what is already written delays a jump | bytes written ahead of a jump's frame ÷ the link rate | the part of metric 2 the protocol sets | T, it feeds 2 |
| 8 | where frames queue | the server's queue, quinn's buffer, the network, the client | says which of 7's bytes can still be re-ordered | T |
| 9 | messages and bytes up a gesture | count and B, sent from the gesture to one second after | the owner's "fewer asks"; bytes up are under 0.1 % of a frame's (protocol.md, its advocate for A); the server's work a message is not measured here | T |
| 10 | what happens when a list, a frame or the connection is lost or crosses another | the case table (§3) | each case is either a loss (5) or a waste (4) | T, it feeds 4 and 5 |
| 11 | what the server knows ahead for its reads | frames the disk can read ahead of the send | a read that starts sooner hides the disk; today 8 asks (`ASKS_AHEAD`) or a list | T |
| 12 | message kinds, states and lines on each side | counted, with tests | the code a newcomer must keep true | T |
| 13 | how it reads to a newcomer | the rule in one sentence, or not | the same | T |
| 14 | the same over WebTransport, raw QUIC and WebSocket | does each property hold on all three | one protocol, three wires; a WebSocket is one ordered stream | T |

*Why these six decide:* metrics 1–3 are the reader's (the product's stated purpose), 4 and 5 are the owner's rules,
6 is the server's safety. Messages up (9) do not decide: tens of bytes against megabytes of frames (measured: under
1.3 kB a visit up against 50–160 MB written, want-on-the-wire.md). Lines (12) decide only between candidates that tie
on 1–6; held the same way, C+ and A+ tie on r150's RETURN and C+ loses r150's SCROLL step (1 796 against 1 230 ms,
measured), so lines decide nothing yet.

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

*Corrected (the advocate):* A at its best also takes `askDepth` from the link, D = ⌈U(1 + RTT/Tf)⌉, U 0.95
(`docs/adr/client-window-depth.md`, accepted; `askDepth` is already a config key, `consumer.js`), validated on native
netem, not in the browser past depth 4 (read).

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
memory of the session, only of open streams. *Corrected (the advocate):* with "open" as bytes not yet handed to quinn,
(b) fails at quinn's 10 MB: `write_all_chunks` returns once quinn **buffers** the frame, not once it is sent (read), so a
frame buffered and unsent is not open, is named again and written again: C's mechanism with the hold removed (theory).
*Corrected (the review), retracting "(b) needs an observable quinn was not found to offer; without one the list needs a
hold":* "open" is **finished and not yet acknowledged**, and quinn gives it per stream: `stopped()` "Yields `None` if the
local side `finish()`es the stream and then the peer acknowledges receipt of all stream data (although not necessarily
the processing of it)" (source: quinn 0.11.11 `send_stream.rs`, read 2026-12-24). The server already awaits it for every
whole frame (`server/src/transport/link.rs`, `Media::send`: `finish()`, then `stopped().await`, read), in an anonymous
`JoinSet`; (b) needs it keyed by frame index. Under it (theory, not measured):

* a frame buffered and unsent, or in flight, is open and not written again, whatever quinn's window: the hold goes;
* what stays a duplicate is a frame acknowledged before the new list reached the server yet not read by the page when it
  built the list: the browser's own read delay past the acknowledgement's, not a one-way delay;
* no frame is lost for good, but one stalls the session without a rule: a frame the page held whole and let go (a
  decoder replaced, `again` in `downloader.js`, which asks the wire when neither its copy nor the cache has it) and names
  again before its acknowledgement reaches the server is skipped as open. Nothing more lands if no later want comes, so
  §6's page loop sends the want on the event that makes a frame owed again, as today's `fail` and `again` ask at once
  (`serveWant`, `bytesAgain` in `downloader.js`, read); the rule below then covers the skip that follows (theory).
  *Corrected (the second review), retracting "the page's 3 s silence re-dial (`stallMs`) does":* `watch()` calls
  `lost(true)` after `quietMs` (3 000 ms) with a frame owed and no byte; `lost`, the network unmoved and `cfg.fallback`
  set, moves the page to the WebSocket ("A silent session the network did not move is what Safari's stalled
  WebTransport looks like: the page finishes on the WebSocket") and doubles `quietMs`; `fallback` is set for the
  product's `ts` client (`client/viewer/head.js`; all read). So the case costs at least 3 s and, on the default client,
  the rest of the session on the WebSocket, a carrier change no network caused. A round trip does not bound the window,
  the acknowledgement's way back: quinn's comment goes on "For a variety of reasons, the peer may not send
  acknowledgements immediately upon receiving data. As such, relying on `stopped` to know when the peer has read a
  stream to completion may introduce more latency than using an application-level response of some sort." (source, the
  same file), and a lost acknowledgement waits for a later one. **The rule that removes it, the page's (theory):** a
  frame named again after the page held or stopped reading it, that has not begun to land while a frame after it in the
  order has, or while no byte has landed for a round trip plus 25 ms since the want that named it, sends the want again, at most once a round trip, until it lands, fails or the stall comes. By
  then the acknowledgement has normally reached the server, `stopped()` has yielded and the re-sent want writes it. Only a skip trips it: a frame merely queued behind
  others sees nothing after it land, and the plain timer would have re-sent some 35 to 40 wants for the last of 8 frames
  of 2.15 MB lost with a decoder at r150 (7 to 8 frames at 20 Mbit/s are 6.0 to 6.9 s, one want each 175 ms; derived); bytes already in the network, which are not re-ranked, can still land
  past it and send one want too many (theory). It
  leaves that frame's wait (a round trip, a few if acknowledgements are lost, until the server's loss recovery draws a
  new one), a message up a retry, and a round-trip estimate, which K and D_min need as well (§3.3; the page
  keeps none today, read). Weighed and not chosen: naming a let-go frame only after a wait of its own (no fixed wait
  bounds a lost acknowledgement, so the stall stays); the server writing a skipped frame once its `stopped()` yields
  while the list still names it (it cannot tell a frame let go from one in flight whose head has not arrived, so it
  writes every such frame again: the duplicates (b) removes, metric 4); a mark in the want for frames let go (a second
  form for one case, where the rule above needs none);
* a frame written to quinn's buffer and no longer named is re-ranked last and still goes out (up to the window's 10 MB at
  a jump): not a duplicate, but bytes not needed, which the owner's form of metric 4 counts and the x quoted here does
  not.

**3.2 The pace, and r150's 14 %.** A server that writes far ahead makes a jump wait behind what it wrote, unless what it
wrote can still be re-ordered: frames in quinn's buffer are re-ranked by priority, bytes in the network are not (theory,
read: today's asks pass buffered fill bytes by `fill_priority`). C wrote half again as many bytes (1.46–1.55 ×,
measured); that a 10 MB send window let whole frames sit written and unsent while the next list named them again is a
hypothesis (the evidence page: the cause "not separated by these rows", the two changes of C+ "ran together").
C+ held the window to 162 500 B on r40 and 1 750 000 B on r150; derived for r150 was 437 500 B (rate × (RTT + 25 ms)),
which took 4.2 × A's scroll (113.9 s against A's 27.1 s); 875 000 B took 89.4 s; 1 750 000 B 30.9 s (measured, the
calibration, one visit each, n = 1; *corrected:* A's 26.9 s quoted here before was an r40 row).
At the window run, A+ was 14 % slower than A on r150's scroll and within 6 % elsewhere, and C+ 20 % slower than A there
(32 202 against 26 792 ms, measured): A itself needs no hold (x 1.000 at quinn's 10 MB in every cell).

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
delivered as well as what is unsent. The ideal bounds no bytes: through 3.1 (b) a frame not yet acknowledged is not
written again, and quinn's window stays at its 10 MB (theory). A's own slowest steps at r150 unheld (2.7–3.1 s against
1.2 s held, the table) are not explained by this page's theory, which puts a step's frame behind at most cwnd in flight
(about 250 ms at r150, §3.4) plus its own 0.86 s at 2.15 MB; whatever causes them may reach an unheld list too.

**3.3 The cap, and the refill threshold.** Two bounds, which the first draft gave one name (*corrected, the review*).
The **cap** bounds the server: entries a list may hold. The **refill threshold** keeps the link busy: the server runs dry
if its list ends before the next one arrives, and the page sends the next list once it sees what landed, so when it
sends, what the list still names and has not landed must cover the bytes sent in a round trip and the page's own turn,
T = rate × (RTT + 16 ms), plus the next frame, since the page checks only as frames land (derived; 16 ms one animation
frame, *assumed* on a desktop; RTT idle, as a held-back sender does not fill the queue). In frames of the median size,
K = ⌈T ÷ frame⌉ + 1, the table's first three columns. The rule is in bytes, not frames: a run of frames under the
median drains sooner (on the fixtures by little: the smallest 449 154 B against the median 462 928 B, 2 080 445 against
2 150 822, read in `sizes.json`). *Corrected (the advocate):* the first draft added QUIC's 25 ms ack delay, which
releases a sender's window, not the page's next list. A phone's turn under decode load is not measured: each 16 ms more
adds rate × 16 ms to T, 40 kB at 20 Mbit/s and 618 kB at 309 Mbit/s (derived).

| link (rate, idle RTT) | K at 50 kB (*assumed*, no fixture here) | K at 463 kB (`dbts_b1` lossy, median) | K at 2.15 MB (`dbts_b1` exact, median) | T, bytes over RTT + 16 ms | A's D_min at 50 kB (the ADR's rule) |
| --- | --- | --- | --- | --- | --- |
| r40 (20 Mbit/s, 40 ms) | 4 | 2 | 2 | 140 kB | 3 |
| r150 (20 Mbit/s, 150 ms) | 10 | 2 | 2 | 415 kB | 9 |
| cellular p10 rate, p10 RTT (18, 17) | 3 | 2 | 2 | 74 kB | 2 |
| cellular p50 (103, 26) | 12 | 3 | 2 | 541 kB | 8 |
| Wi-Fi p50 (218, 10) | 16 | 3 | 2 | 708 kB | 7 |
| cellular p90 rate with p90 RTT (309, 52), a worst pairing, not a measured pair | 54 | 7 | 3 | 2.63 MB | 40 |

Rates and RTTs: [`../transport/link-conditions.md`](../transport/link-conditions.md) §Link profiles (Ookla open tiles,
2026 Q3). Frame sizes: `lab/transport-waste/sizes.json`. Under load the RTT is far longer (cellular p50 825 ms, Wi-Fi
251 ms, the same table), but those bytes are in the network queue, already written: they lengthen the jump's wait
(metric 7), not the cap.

The cap bounds the server's memory (8 B an entry, derived); a want over the cap must be refused with an answer, not
cut, or the cut frames are lost. So the cap is counted in entries, a range being one: 1 024 entries is 8 KiB a session
(derived). A list that fits is one message a gesture; the refill threshold then asks nothing more, since the list runs
to the series' end. *Corrected (the review):* the first draft said the page must send a new list every K − b frames;
that holds only for a cap of K, which this page does not choose.

**A whole series in the product's own order** (derived: `wantOrder` in `client/view/controller.js`, groups of 1, and
the downloader's `ranges`, run on node 22, 2026-12-24):

| frames N | at the series' end | still, at the middle | moving (`toward` 1), at the middle |
| --- | --- | --- | --- |
| 65 | 1 range | 64 | 24 |
| 300 | 1 | 298 | 102 |
| 1 000 | 1 | 998 | 334 |
| 2 000 | 1 | **1 998** | 668 |

*Corrected (the review):* the first draft said 1 024 entries hold any window *nearby* makes, shown for 65 frames only.
A still reader at a series' middle alternates sides, so its ranges are single frames: the largest series that fits
is 1 026 frames. Past it, the page sends the list's first 1 024 entries, nearest first, and the refill threshold sends
the next head as frames land: a still reader at 2 000 frames is 2 lists, 3 at the worst pairing with 50 kB frames
(K 54), by the same functions with frames landing in the list's order (derived). Under A the same series is about one ask a
frame, since *nearby* makes no ascending run there (protocol.md §2 A, theory), so the list's two or three are fewer.

**3.4 A list that crosses frames landing.** The list names frames whose head had not arrived when it was built; those
landing meanwhile are named again. With 3.1 (a) and the hold (C+), the frames written again are those written in full
whose head was still on the way: at the C+ windows, 3 frames in 16 visits, all on r150 (measured). With (a) alone and no
hold, bytes in flight are cwnd: up to the BDP plus the relay's queue (375 + 255 kB at r150, derived: 170 packets of about
1.5 kB), under a frame of 2.15 MB, so at most one frame a list and mostly one already arriving (theory). With (b) on
`stopped()`, only the frames acknowledged before the list arrived and unread when it was built (§3.1; theory).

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
links it halves the fill or worse (derived; no small-frame fixture has been run). *Corrected (the advocate):* the fix is
inside A and already decided in principle: `askDepth` = D_min by the link (`docs/adr/client-window-depth.md`, §3.3's
last column), no new message, the server unchanged (asks past its 8 in hand wait in its channel and the control
stream's flow control, read). Its fix is queued as its own work.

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
it fails on steps that only re-order owed frames. The ideal (§6) sends a list only when its head changes, the frames
the server will send before it could hear again (T's bytes, §3.3): on a turn over owed frames that is 0 messages,
not one (theory; it would bring RETURN's 27 to at most A's 20, a prediction for the trial).

Computing the list costs little (measured, 2026-12-24, node 22 on one desktop core, `wantOrder` with the first 64
written as JSON, median of 400: 0.015 ms at 50 frames, 0.48 ms at 2 000 in groups of 1, 0.13 ms at 2 000 in groups of
8; not on a phone).

## 6 · The ideal one, written out

The list at its best, as theory gives it; the candidate to beat (the table above), buildable now that "open" is read
from `stopped()` (§3.1).

**On the wire.** Up, one kind: `{"op":"want","order":[e, …]}`, `e` a frame `n` or a range `[a, b]` (descending when
`a > b`), at most 1 024 entries, replacing the last. Down: the frame's envelope (unchanged), `frame_error` for a frame
out of range (unchanged), the closes. Gone: `request_frame`, `stream_frames`, `end_stream`, `end_session`; the exact
frame is a `want` of one on the exact session (or `N + i` at the head of the one session, protocol.md §10); the opening
list rides the address as `?want=` in the same form (today's `?ask=`). Bytes up: 35 B for a few ranges (measured, C's
want), about 4 B an index more (derived).

**The server's loop** (theory, at most a screen in code):

```
on want(order):            queue = order; over 1 024 entries refused with an answer, never cut; the disk reader reads ahead along it
loop:
  next = first frame of queue not sent since the last want, nor open (finished, stopped() pending, §3.1)
  an open frame named in queue: re-rank its stream to its place (set_priority); never start it twice
  an open frame not named: re-rank it last; never reset a stream started (stream-shape ADR)
  write next on a stream of its own, ranked by its place; quinn's window at its own 10 MB, no hold
on frame out of range:     frame_error, go on
```

"Sent since the last want" is the walk's position in the current list, discarded with it; nothing of the session's past
decides what is sent, so a frame named again is sent again (the owner's rule) unless its first copy is still open. The
server's one new state is a map from frame index to its open stream, filled at `finish()` and emptied at `stopped()`;
today's `JoinSet` holds the same streams without the index (read; its lines not counted).

**The page's loop** (theory):

```
on gesture:   build the order (wantOrder, as today); drop frames held, and frames whose head has arrived (kept owed)
              send want if its head (T's bytes, §3.3) or its set differ from the last sent; at most 1 024 entries,
              nearest first; at most one an animation frame
on land:      the frame is held; if what the last want names and has not landed is under T + the next frame's bytes,
              and owed frames lie past it, send the want again
on fail, stop, timeout, decoder lost, cache let go:  the frame is no longer owed; if still wanted, send the want
              (at most one an animation frame), so the rule below covers it
after a want:  a frame it names again that has not begun to land while one after it in the order has, or while
              no byte has landed for a round trip + 25 ms: send the want again, at most once a round trip (§3.1)
on re-dial:   send the want, whole, on the new session
```

**The metrics it should meet** (predictions, *theory*, but for the slowest step, the bar the trial sets, which theory
does not give, the recommendation above): round trips to the first frame as today (the list rides the
address); a jump's wait no more than A's on the trial's cells, beyond the A/A spread; a cell's slowest step no more than
A held's (A+) by 10 %, none over 3 s; the link never idle while the list has frames (the refill threshold of §3.3);
x ≤ 1.05 on RETURN and SCROLL at r40 and r150 **without** the send-window lever, and the owner's form (bytes sent ÷
bytes of the frames needed) reported beside it; 0 frames owed when a session ends that never landed nor failed (no
loss), every frame skipped as open and waited past a round trip counted, and no stall or carrier change a skip causes; one list ≤ 8 KiB a session; messages up
on RETURN ≤ A's 20; the same on WebSocket and raw QUIC, where on a WebSocket "open" is the frame being written to the
socket and nothing re-ranks.

**The smallest trial that could refute it.** The trial's rig and links (`lab/want-message/`), arms A, **A at its best**
(`askDepth` = D_min, `fill_ended`), A+ (A at its best under C+'s windows, to show whether the hold or the message sets
the slowest step) and I (C+ with the window lever off, rule 3.1 (b) on `stopped()`, and the send rule above), cells
JUMP, RETURN and SCROLL on `dbts_b1`'s sizes **and a small-frame cell** (about 50 kB at r150, where §4 derives A at 4
asks to 0.47 of the link: at 2.15 MB the trial could show at best a tie), 4 rounds, interleaved by `lab/order.mjs`,
pre-registered before its first counted row. I is refuted by any of: x over 1.05 in a cell's median; a slowest step
over the best other arm's by more than 10 %, or any step over 3 s where that arm has none; the sum of a cell's steps
over A at its best's by more than 10 %; any frame owed and never landed; any stall or carrier change a skip causes;
messages up over A's on RETURN (*corrected 2026-12-25:* messages up are T by §1 and refute nothing; the bounded list's
trial drops them, `evidence/list-with-a-bound.md`). The build is
its own row, after the owner reads this.

## 7 · The list of indexes and the list of ranges, apart

*Asked by the owner on 2026-12-24:* an ordered list of indexes is not a list of ranges, each to be judged on its own; the
message count did not make sense, since a list batches; for a long series, a range and a new list once everything has
arrived. *Decides:* the form of the one message, if the list is built. Theory on §1's metrics, none re-weighted; the
counts are from [`lab/want-message/forms.mjs`](../../lab/want-message/forms.mjs) over the product's `wantOrder` and
`decodedCount` (node 22, 2026-12-24; derived, nothing run on a link). Its `--check` replays the trial's RETURN path and
gets the list's 27 messages that were measured.

**7.1 Three forms, each at its best.** *I*, every frame an index. *R*, ranges in the exact order, a lone frame written as
an index (the ideal's `e`, §6). *W*, the decoded window (the preset's frames to decode, at most the memory window) in the
exact order as R writes it, then the rest as at most two ranges, ahead and behind. Under *nearby*, the product's default,
the want **is** the window (`Controller#parts`, read), so the three are the same list; they part only under a keep part
(*wider*, *whole series*) or a window over 1 024 frames. A whole-series want, the reader at the series' middle (derived):

| frames N | group | reader | window | I: entries, B up | R: entries, B up | W: entries, B up |
| --- | --- | --- | --- | --- | --- | --- |
| 300 | 1 | still | 15 | 300, 1 113 | 298, 1 117 | 16, 103 |
| 300 | 1 | moving | 15 | 300, 1 113 | 102, 734 | 10, 97 |
| 300 | 8 | still | 15 | 300, 1 113 | 39, 379 | 5, 65 |
| 2 000 | 1 | still | 15 | **2 000, over the cap**, 8 913 | **1 998, over the cap**, 8 917 | 16, 113 |
| 2 000 | 1 | still | 512 | **2 000, over the cap**, 8 913 | **1 998, over the cap**, 8 917 | 513, 2 350 |
| 2 000 | 1 | moving | 512 | **2 000, over the cap**, 8 913 | 668, 5 371 | 259, 2 096 |
| 2 000 | 8 | still | 512 | **2 000, over the cap**, 8 913 | 250, 2 745 | 66, 747 |

The window of 15 is the trial's (256 MiB of 17 MB decoded frames); 512 is a series of 0.5 MB decoded frames (*assumed*).
The other cells, N 50 and 1 000 and windows of 64, are in the script's output. Per form:

* *What the server can read ahead:* the same for all three, every frame the want names (metric 11). W's rest is two
  ascending or descending runs of the series, which a disk stored in frame order reads as two runs (theory).
* *What order is lost:* none in I and R. W keeps the exact order inside the window and sends the frames past it all
  ahead before any behind, where the exact order alternates sides (still) or takes one behind for three ahead (moving).
  The reader never waits on it at a gesture, since every gesture sends a new list with the new window first. What
  differs is what is already kept when the reader later moves past the window: after F frames kept past it, the exact
  order holds about F/2 behind (still) or F/4 (moving), W none until the ahead side is done (derived).
* *The refill each needs:* I past 1 024 frames, R past 1 024 entries (still, groups of 1: 1 026 frames; moving: about
  3 070); W never, its entries are at most the window's plus two, under the cap for any window to 1 022 frames.
* *What a newcomer learns:* I, one rule (an ordered list replaces the last, at most 1 024 entries, refused with an answer
  past it). R, one more: an entry may be a range, either direction. W adds nothing for the server: it is an R list the
  page writes in a given way.

So R is never longer than I (a lone frame is the same index), and W is R written by the page so that no series outgrows
the cap: one message form, R, with W as the page's rule under a keep part (derived; the order lost past the window is
its cost).

**7.2 The refill, in bytes.** A list that ends before what is wanted leaves the link idle from its last byte until the
next list's first frame: a round trip and the page's turn. Sent instead once what it names and has not landed is under
T + the next frame's bytes, T = rate × (RTT + 16 ms) (§3.3), the link does not idle (theory). *Waiting for everything*,
the owner's form, costs that idle once a list: (RTT + turn) ÷ (the list's bytes ÷ rate + RTT + turn). For a list cut at
1 024 frames of 50 kB (*assumed*): 0.8 % of the link at r150, 4.9 % at the worst pairing (309 Mbit/s, 52 ms); at
463 kB frames 0.6 % there (derived). The byte rule's own worst case is T's estimate: under load the round trip is far
longer (cellular p50 825 ms, link-conditions.md), so the threshold must use the loaded round trip, 10.8 MB at 103 Mbit/s
(derived). Under W no list is ever cut, so neither rule is needed; under *nearby* a list ending means everything wanted
has landed.

**7.3 The message count, explained.** The trial's frames were single (groups of 1, 2.15 MB) and the reader stepped one
frame at a time once the last was shown, so each step came after its frame landed, about a second apart, and each step
added one frame to the window's far side: one frame to name, nothing to batch, one message in any form. The list as
built sent one on every change of the window: steps 5 to 30 each add a frame (26) and the turn back to 3 changes it
again, 27 (derived, the script's `--check`; measured 27). Today's sends an ask only for a frame it fetches, merges an
ascending head into a run while no ask is owed, and sends nothing for frames owed already (read): 20 (measured). The
counts for real gestures, s steps forward inside one round trip from rest (nothing lands meanwhile), a series of 300,
under today's (asks and runs, `serveWant` simplified), a list sent on every change, and a list sent only when its head (the
first K frames not landed, §3.3) changes or its refill threshold is crossed (derived):

| group | window | K | s = 1 | 2 | 5 | 10 | 20 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15 | 2 (2.15 MB at r150) | 1 · 1 · 1 | 2 · 2 · 2 | 5 · 5 · **3** | 10 · 10 · **3** | 19 · 20 · **11** |
| 1 | 64 | 2 | 1 · 1 · 1 | 2 · 2 · 2 | 5 · 5 · **3** | 10 · 10 · **3** | 20 · 20 · **3** |
| 1 | 64 | 10 (50 kB at r150) | 1 · 1 · 1 | 2 · 2 · 2 | 5 · 5 · 5 | 10 · 10 · 10 | 20 · 20 · **11** |
| 8 | 15 | 2 | 0 · 0 · 0 | 1 · 1 · 1 | 1 · 1 · 1 | 2 · 2 · 2 | 21 · 12 · 11 |
| 8 | 64 | 2 | 0 · 0 · 0 | 1 · 1 · 1 | 1 · 1 · 1 | 2 · 2 · 2 | 2 · 3 · 2 |

Each cell is today's · on every change · on head or refill. So a list sent on every change sends what today's does: one
message for each frame the window gains in groups of 1, one for each group in groups of 8. **A list batches only under
the head rule, and only when the reader moves more than K frames inside a round trip**; at 20 steps with a window of 15
the reader outruns the window and every form sends nearly a message a step. The ideal of §6 sends on its head *or its
set*; for "fewer asks up" to hold, the set part must wait for the refill threshold, the rule this table's last column
counts (theory). The forms do not change the count: I, R and W are one message each time.

**7.4 Today's own pace problem.** On r150, unheld, today's messages land frames **in fours**: in each of the 16 visits of
A on RETURN and SCROLL, a step of 1.5–3.4 s (58 with three steps after them) is followed by three whose longest is a median 314 ms (at most
1.47 s): round 3's RETURN from frame 15 is 2 421, 105, 263, 210 · 2 784, 5, 4, 4 · 3 059, 185, 176, 210 ms (measured, the
trial's `best.jsonl` and `counted.jsonl`). Four frames are 8.6 MB, 3.44 s of a 20 Mbit/s link (derived), so the slow
step's frame landed with the three after it: it waited for about three other frames' bytes (2.6 s, derived), and those three frames were among the four asks owed. Held (A+), the same steps land one by one, 0.4–1.2 s
but for two of 1.5–1.6 s in 16 visits; on r40 unheld, about 0.79 s one by one (measured).

What the code says (read): the server writes frames one at a time (`Media::send` awaits each write), each ask ranked
strictly below the one before (`take_ask_priority`), and quinn takes "the stream of the highest priority that currently has
pending data" (quinn-proto 0.11.19, `write_stream_frames`, read 2026-12-24); `set_priority` changes a queued stream's rank
from its next packet only, one packet late. By rank alone, four asks land one after another, about 0.86 s apart. **So
what interleaved them is not in the code read:** the rows do not separate it (theory, each a candidate): losses at the
relay's 170-packet queue, whose recovery keeps the reader's frame open while later frames' bytes go, longer on 150 ms;
the browser's per-stream flow control at 150 ms; an ask ending a run whose frames already sit in quinn's buffer at fill
rank. Held, the window (1.75 MB) is under one frame (2.15 MB), so no two frames are ever in quinn at once and none can
share the link, which fits A+'s steady steps (theory). What decides it: the page's landing time for each frame and the
server's `session path` line (lost packets, congestion events), on A unheld at r150. The list, unheld, writes frames the
same way and would meet the same cause. *Measured 2026-12-25* ([`want-on-the-wire.md`](../transport/evidence/want-on-the-wire.md) §Why today's
messages land in fours): the fours came back short of their pre-registered bound, so no cause is named; the fill is
ruled out (every slow frame had its own ask); the reader's frame shares the link with the three asked after it under
about three in five datagrams dropped (A+ half as many); without drops (r40) four asks in quinn land in order.

**7.5 What §6's trial must then hold.** Beside its cells: a **groups-of-8** cell (R's entries fall to about N/8 and a
gesture to one message a group; the table above predicts the same counts for today's and the list); a cell of **several
frames a gesture**, the reader stepping without waiting for the paint, five steps inside a round trip at r150 (the table
predicts today's 5, the list on head 3 at K 2); the **small-frame** cell already named (50 kB at r150: K 10, so the head
rule batches nothing up to ten steps); and on every visit the page's landing time of each frame and the server's
`session path` line, so 7.4's fours are explained or ruled out per arm.

*For the owner, in plain words.* A list of frame numbers and a list of ranges are the same list written two ways; ranges
are never longer, and a lone frame is written as its number. Where they differ is a long series kept ahead of the reader:
standing still in the middle of 2 000 frames, the exact order alternates sides, so almost every range is one frame and
the list outgrows its 1 024-entry limit. The suggested form, the frames on screen in their exact order and then
everything else as one range ahead and one behind, never outgrows the limit, at the price of filling all of one side
before the other once the screen's frames are in. It needs nothing new on the server. Your idea of sending the next list
once everything has arrived costs under 5 % of the link even with small frames on a fast phone link, once per thousand
frames; with the suggested form it is never needed. The message count was the same for both designs in the trial because
each step there needed exactly one new frame: there was nothing to batch. A list batches only if the reader moves several
frames within one round trip and the page then holds back changes that lie beyond what the server will send next. Last,
today's messages have their own slow step on the slow link: frames arrive four at a time, so the step the reader waits on
takes about three frames' time more. The code we read says they should arrive one by one; the cause is not yet known, and
the trial should record what is needed to find it.

## Advocate for today's messages

*A fresh subagent of the session that wrote this page, given none of its text to write; it read the first draft
(`docs/design/protocol-metrics.md` as first pushed on this branch), `protocol.md`, `want-on-the-wire.md` and the code it
cites, 2026-12-24. Nothing was run. Its corrections (1)–(7) are taken above, marked "corrected (the advocate)"; what
stays is its case.*

*Checked and right:* 162 500 and 437 500 B; 0.5 on both links; 4.2× (113.9 ÷ 27.1 s, one visit each; 26.9 s was an r40 row, *corrected*); A+ 1.145; within 6 %
(0.99–1.057); C+ ÷ A+ 1.000–1.050; +50/−142 and +41/−117 lines; 27 against 20, 35, 1 against 6–8; every cell of §3.3's
first draft and of §4 recomputed.

*A at its best*, with no new server state: `askDepth` = D_min per link (validated six of six on native netem, 51 kB at
150 ms giving 5; the browser not measured past depth 4), `fill_ended` (x 1.00 on a jump during a list, PR 667), the
three changes of protocol.md §Advocates, and quinn's own window (no hold). D_min needs the RTT and Tf estimates the ADR
names (the downloader already times `goodput`). The ideal's send rule needs the same K, so it does not escape that
estimate.

*Its case, on the deciding metrics.* (1) A tie: both ride the address. (2) The ideal, unheld, puts a jump behind cwnd
in flight, BDP plus the relay's queue: 630 kB, about 252 ms at r150 (§3.4's numbers). A at D_min self-clocks:
(D − 1)·Tf, about 160 ms at r150 and 50 kB (theory). (3) At D_min the link does not idle (theory; the ADR measured
native). (4) A: 1.000, measured. The ideal's x rests on 3.1 (b), and under a 10 MB window `write_all_chunks` returns as
soon as quinn buffers the frame, so a buffered, unsent frame is neither open nor head-arrived and is written again: C's
measured 1.46–1.55 mechanism with the hold removed (theory, read). (5) A has no way to lose a frame (read); a capped
list that cuts drops named frames unless refused with an answer. (6) A's bound is the server's own; the list's is a cap
the client must respect. Tie-breakers: messages up 20 against 27 (measured). Unbuilt and uncounted: 3.1 (b)'s
open-stream map and re-rank, the K send rule, the opening want, *wider*'s keep part, WASM, native.

*Corrected (the review):* (4)'s buffered, unsent frame is open under "finished and not yet acknowledged" (§3.1), so it
is not written again; and on (2), A's own slowest steps at r150 were 2.7–3.1 s unheld against 1.2 s held (measured,
2.15 MB frames), which the case did not weigh.

*Would change its mind:* in §6's trial, I at quinn's 10 MB with x ≤ 1.05 on RETURN and SCROLL on both links, waits
within A's A/A spread, and RETURN's messages ≤ 20. The trial also needs an arm of A at its best and a small-frame cell
(about 50 kB at r150): at `dbts_b1`'s 2.15 MB §4 derives A at 1.00, so the trial could show at best a tie. If I beats
that arm there, A loses on metric 3.

## For the owner, in plain words

We wrote down first what a good set of messages must achieve: the first picture after as few round trips as possible,
a short wait on every step and jump, a network never left idle while images are still wanted, each image sent once,
no way for an image to be lost, and a server whose memory per reader is bounded. Fewer messages and less code only break
ties. Against those, your list (each gesture sends the ordered frames the page still lacks, and it replaces the last)
is the same idea as the range list we built and measured. That build sent each image once only with the server held
back from running ahead. Held back, it and today's messages both kept the longest single step on the slow test link
between one and two seconds, where today's messages unheld let it reach three seconds; but held back, the whole scroll
took longer, about a fifth longer for the list than for today's messages unheld. A first version of this page said the
list could not drop the hold because the QUIC library does not say which bytes are still unsent. That was wrong: the
server already learns when the phone's side has received each image in full, and an image named again before then
need not be sent again. So the list without the hold can now be built and tried; theory says it sends each image once
without the hold, but not that it keeps the longest step short: why today's messages unheld have long steps is not
known, and the same cause may reach the list. One case needs a rule: an image the page threw away and asked for again
before the server heard it had arrived is skipped; with nothing else coming, after 3 s of silence the page takes the
connection for stuck and moves the rest of the session to the WebSocket. So the page asks again at once for an image it threw away, and if such an image has not started
arriving while later ones do, or nothing arrives for a round trip, it asks once more. Today's messages have their own weakness, four images asked at a time, which would
leave a fast network idle on small images; its fix is already decided in principle (ask as many at once as the link
needs). A list holds at most 1 024 entries; a reader standing still in a series of more than about a thousand images
needs two or three lists, not one. Computing the list is cheap (under half a millisecond for 2 000 frames, measured on
a desktop core, not a phone).

**Your decision** (provisional until the trial). By the longest single step, today's messages held back are the best
measured on the slow test link, two and a half times better than unheld; but the hold is a number tuned on our one test
rig for each link (the number worked out from the link made the scroll four times longer), and it made the whole scroll
14 % longer there. The choices: keep today's messages unheld as what runs until the trial (recommended: nothing else is
shown to work on a link we have not tuned for), or run them held now, which first needs a rule for the hold on any
link. And whether to build the trial of §6: the list without the hold against today's messages at their best, unheld and
held, scored by the longest step first. If the list meets its predictions it replaces today's messages; if today's held
wins and its hold gets a rule, that runs; otherwise today's messages at their best stay.
