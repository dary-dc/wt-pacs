<!-- The evidence file docs/design/evidence/list-losses-traced.md on claude/list-losses-traced at b2dc42c54, copied here as the row's page; its relative links resolve on that branch. -->

# Where the list lost to today, and which of its rules lost it

*Question:* in each case where the built list was slower than today (`list-under-cubic.md` §5), which of its rules caused
it, and does any loss remain under the spec's rules (`docs/queue/LIST-DESIGN/page.md` draft 2 on `claude/work-ledger`)?
*Decides:* a loss that remains is the design's own, and the owner hears it before anything is built; one that goes is the
build's. Written 2026-12-30 on `claude/list-losses-traced` (from `claude/list-under-cubic` `b16e123c4`). Labels: **read**
(in code or rows), **measured** (the rows), **derived**, **theory**, **model** (the stand-in of §2: an order, never a reader's time).

The build's four rules that the spec changes, as the code has them (**read**, `claude/list-under-cubic`):

| rule | the build | the spec (§4) |
| --- | --- | --- |
| **rank** | a band per list, each above every earlier list's, a frame's rank fixed when begun (`link.rs` `walk_priority`) | first written, first sent: each stream one rank below the one before |
| **a message** | ends the bound's wait and a frame is begun at once (`server.rs` `steps`: `plan.push`, then `plan.next` serves without reading the bound again) | replaces the list; only the limit decides a write |
| **the limit** | unsent bytes under the congestion window (`link.rs` `begin_after`) | the buffer under L, set by rate × refill time (§4); the model takes 64 kB |
| **twice** | the walk passes over a frame open, or delivered less than the round trip read when it was written ago, the delivery forgotten at the next list (`planner.rs` `walk_step`, `open_frames.rs`) | a bit a frame, written in this connection, cleared only by `again` |

Under both, quinn's own send window holds what is written and not yet acknowledged to 10 MB (`send_window`, 8 × 1.25 MB,
quinn-proto 0.11.19's default, **read**): a write past it waits, and the server's loop with it.

## 1 · From the rows alone (nothing run)

`lab/want-message/losses.py` over `fixed-tip-gestures.jsonl` and `fixed-tip-small.jsonl` at `b16e123c4`: every kept visit
of every cell where L's median is over T's by more than the rows' 2 ms resolution, each stop's frames landed between its
input and its frame. The rows hold landings, not writes: what was written when, and in which list, is **derived** from
the landing order and the code. Medians over the kept visits; a frame is 2.08–2.20 MB, 0.86 s at 20 Mbit/s, 0.17 s at 103.

| cell | today (T) | the build (L) | the cause, by the code (**derived**) |
| --- | --- | --- | --- |
| **TURN-CLOCK r150**, 4 → 1 302 ms | landed 15–20 before the turn, in order; 17 held at the turn | landed only 19, 20, 21 before the turn (all 6 visits); 15 never; 16, 17, 18 after it, behind 22 and 23 | each step's list named one frame more at its far end, and the message began it (rule *a message*: the congestion window, 0.53 MB, is under one frame, so only messages began frames) at a band above every frame begun before (rule *rank*). Each new frame took the link from the one before, half sent. The fifth, 19, filled the send window, so the loop waited in its write and no newer frame could pass it: 19 landed first, at 3.5 s. 15–18 kept their old bands; at the turn 17 heads the newest list but is open, so the walk passes over it and it stays below 22 and 23 |
| **TURN-CLOCK r40**, 4 → 1 608 ms | as r150 | two modes: 3 visits as r150 (1 161 ms, 22, 23 and 18 ahead), 3 with 24 or 21 also ahead (2 055 ms) | as r150; which frame the send window caught decides the mode |
| **FLICK c725**, 762 → 934 ms | 15–19, then 24: five frames ahead | 15–20 then 24 (all 4 kept visits), the first four reversed (17 or 18 first) | one frame more written before the list for 24 was read: the window (11 MB) never bounds, so frames were written as far as quinn's send window; a message every 16 ms began the next, each above the last (*rank*), so 18 and 17 passed 15 and 16 while quinn paced them out. One frame is 172 ms: the whole loss |
| **JUMPS c725**, 577 → 689 ms | stop 25: 31, 29, 32, 28 ahead, 762 ms; stop 35: 26, 24, 27, 23, 763 ms | stop 25: the same four, 918 ms; stop 35: 26, 24, **33**, 27, 23, 940 ms | at stop 25 the same frames are ahead and it is 156 ms later: today asked four frames and its loop was idle when 25's ask came; the build was writing 33 (list 30's, from its *limit*: the whole list as far as the send window) and 25 waited for that write, a frame's 2.1 MB of room, before it could begin. At 35, 33 itself is ahead |
| **BURST c725**, 282 → 319 ms | stop 20: 18, 19 ahead, 393 ms; stop 25: 22, 23, 24 ahead, 644 ms; stop 30: 27, 28, 29 ahead, 640.5 ms | stop 20: 18, 19, **21, 22, 23**, 1 010 ms; stop 25: held, 25 ms; stop 30: 27, 28, **31** ahead, 867 ms (5 kept visits), 31 past the stop | §7's "not explained", explained: 20 was begun under list 16 (it is c + 4 there) at that list's band; lists 17–19 began 21–23 above it (*rank*, *limit*); at stop 20 the walk passes over 20, open, so it stays under them. The same frames written ahead held 25 by the next stop; at stop 30, 31 was written ahead as 21–23 were at 20 |
| **BURST r40 and r150**, the third burst (a loss the cell's mean hid: 0.805 of T) | 486 and 596 ms | 9 382 and 9 493 ms, in all 6 visits of each (range under 5 ms); the bursts after it held or 1.1–1.2 s against T's 4.2 s | 15 was begun under the first list naming it (c = 5, the list [15]) in that list's band; each later list began 16–25 above it (*rank*), and the walk passes over 15, open, so it waited until all ten were sent: r40 landed 19, 20, 18, 17, 16, 21 … 25, then 15 at 9.96 s. The same frames written ahead held 20 and 25 for the next bursts |
| **bytes twice, SMALL c725**, 1.072 | 1.000 | 643 or 644 frames arrived for 600, in all 12 visits (VOID ones too), one list at the dial and one at the jump | which frames came twice the rows cannot say (no write tally at this commit). By the code only the *twice* rule can write a frame again; it does when a list naming a frame is read more than that frame's round trip, read at its write, after its delivery. At the dial the round trip read was the empty queue's, 26 ms, and Cubic filled the 725 ms buffer later (L's sessions end at 267 ms; T's, app-limited, at 29 ms). How the jump's list came to be read that late is **not shown** |
| **bytes twice, SMALL r40**, 1.001 | 1.078 (T's own: asked again) | 601 frames arrived for 600 in 6 of 12 visits (1.002): one frame twice, within the old page's tie | by the code, as c725's: only the *twice* rule writes again; not traced further |
| **bytes twice, three gesture visits**, c725 | 1.000 | TURN-CLOCK r3 1.028 (one frame); FLICK r5 1.036 and BURST r2 0.975 with 8 and 3 frames still owed | the first is a frame twice, by the same rule; the other two are frames still arriving at the visit's end, which the measure cannot tell from bytes twice (`list-under-cubic.md` §5) |

**Corrections to `LIST-DESIGN/page.md` §7.** TURN-CLOCK: right, and incomplete — the send window is why 19 lands first
and why nothing landed for 3.4 s; T landed six whole frames by the turn, L three, the rest of its bytes in frames left half
sent. FLICK: right that it is one frame, but its cause is not the deep buffer alone: the deep limit let the extra frame be
written, and per-message begins with newest-first ranks reversed the first four. JUMPS: not "about one frame more ahead"
at the first stop — the same frames, and the new frame's write waited behind a frame being written; one frame more at the
second. BURST: explained (above); "mixed" is one cause seen twice, and at r40 and r150 the cell's mean, which counted as a win,
holds a stop 19 and 16 times today's. Bytes twice: the timer, as §7 says, but under a round
trip read when the queue was empty, not one round trip of the visit; the delay in reading the list is not shown.

**Lost to VOID** (the relay late; kept, not counted): c725 only — BURST T/B/L 0/2/1 of 6, FLICK 1/3/2, JUMPS 1/2/3, NORMAL
2/0/1, RUN 0/0/1, TURN-CLOCK 0/0/1, SMALL 4/3/3 of 12. JUMPS L counts 3 visits, FLICK L 4.

## 2 · The model

`lab/want-message/model/`: `model.mjs`, `run.mjs`, `compare.py`. **Real code:** the page's `Controller` and `FrameStore`
(`client/view/controller.js`, `store.js`), imported unchanged, with a pretend clock. **Written from the code:** the
downloader's two want paths (`downloader.js` `sendWant`, and today's `serveWant` asks and runs), without its cache,
decoders or survival; the server's loop, planner and ranks (`server.rs` `steps`, `planner.rs`, `link.rs`), each rule of
the table above switchable; quinn's scheduler (highest priority first), its pacer (5/4 of the window a round trip) and its
send window. **Pretend:** the link, a rate, a one-way delay and a queue with no loss, the window fixed at the rows'
end-of-visit median and the round trip starting at theirs; no disk read time, no decode time, no paint. **Fitted:** the
send window, 6 MB at r40 and r150 and 8 MB at c725, chosen from a scan of 4–10 MB by the number of landing orders matched
(quinn's own is 10 MB; the page's flow-control credit, which also bounds a write, is not read and may be why).

**It gives the landing orders first** (`check.txt`, the rows' commonest first eight frames after the gesture against the
model's, and the stop):

* **Today (T), 17 of 18 cells:** every order the rows' visits share is the model's (where the visit ends before eight
  land, as far as it goes; r40 NORMAL's 16 lands 90 ms after the model's visit ends, its steps not paying the rows' 4 ms
  paint each), and every stop not held within 4 % (RUN, FLICK, JUMPS, BURST at r40 and r150; FLICK, JUMPS, BURST at c725).
* **The build (L):** TURN-CLOCK r150's order whole and its stop 1 170 against 1 302 ms; TURN-CLOCK r40 the first three
  and the fast mode's stop (1 073 against 1 161; the slow mode not given); RUN at r40 and r150 the first two or three, the
  stops within 9 %; JUMPS r40 and r150 whole; NORMAL, RUN and TURN-CLOCK at c725 whole (held). FLICK c725: the stop
  (909 against 934 ms) and the frame more (20) given, the first four in another order; JUMPS c725: the stop (676 against
  689) and 33 ahead given, 33 earlier than the rows have it.
* **Where it proves nothing:** FLICK and BURST at r40 and r150 (the build's order not given, the stops within 7 %), and
  BURST c725 (the build's loss not given: 274 against the rows' 319, today's 282). The bytes twice: the model sends none
  twice in SMALL, and its SMALL opening is not today's (today's page is app-limited by its decoders there, which the model
  lacks), so §1's mechanism for them is not tested.

## 3 · Predictions, written before the arms below were run

The arms: **L** the build; **L+fifo**, **L+waits**, **L+shallow** (L = 64 kB), **L+again**, each the build with that one
rule as the spec has it; **S** the spec's §4 whole. All gestures on all three links. Predicted (**theory**, from §1):

1. **L+fifo** takes TURN-CLOCK's loss at r40 and r150 (frames land in the order written, 15, 16, 17 …; 17 held at the
   turn); it does not take FLICK's or JUMPS' at c725 (the frame more is written ahead, whatever its rank). It gives back
   part of the list's win on RUN at r40 and r150 (the frames begun before the stop are now ahead of it), still under T.
2. **L+waits** takes TURN-CLOCK's loss at r40 and r150 (with the window under a frame, a frame is begun only when the last
   is nearly sent, so near frames finish in turn); nothing at c725, where the bound never holds.
3. **L+shallow** takes none: messages still begin frames past any limit.
4. **L+again** changes no stop; the model cannot test bytes twice (§2).
5. **S** takes every loss of §1 at r40 and r150, and at c725 is within one frame (172 ms) of T on FLICK, JUMPS and BURST:
   what is ahead there is what quinn's send window and the 725 ms queue hold, the controller's, plus at most the one frame
   being written. It keeps the list's wins (RUN, FLICK, JUMPS, BURST at r40 and r150, each under T). Its checks: the link
   never idle with a frame to write, no frame twice, no write with the buffer at L or over.

*Refuted by:* a loss of §1 still there under S beyond one frame; a win of the list lost under S; S's checks failing.

## 4 · Results (model, 2026-12-30)

Run at `9ed444c56` after the predictions (`4fbd0df71`): `node lab/want-message/model/run.mjs > arms.jsonl`, read by
`arms.py` into [`arms.txt`](../../../lab/want-message/model/arms.txt). One visit a cell and arm: the model has no
randomness, so a cell's spread is not given. *Changed after the predictions, before reading any stop:* the check of the
spec's promise 2 counted the link idle with the congestion window or the send window full; it now counts the buffer empty
while a frame is to be written and the send window has room, as §2 of the spec words it. *Also changed after the
predictions, in the same commit (`9ed444c56`), not named here until the fix review asked:* SMALL's stop, from the last
step's wait to the first's (the jump to 599), as `under_cubic.py` `measure` has it; whether a SMALL stop had been read
before is not recorded. **Model** throughout: an order and
the frames ahead are what it gives; its milliseconds are the pretend link's, and only a share of a frame is **derived**
from them.

The stop, ms (JUMPS and BURST their means; SMALL the jump, its first step; a held frame 0, the rows 4):

| link, cell | T | L | L+fifo | L+waits | L+shallow | L+again | S |
| --- | --- | --- | --- | --- | --- | --- | --- |
| r40 TURN-CLOCK | 0 | 1 073 | **0** | **0** | 1 073 | 1 073 | **0** |
| r150 TURN-CLOCK | 0 | 1 170 | **0** | **0** | 1 170 | 1 170 | **0** |
| r40 BURST, third burst | 471 | 9 212 | **471** | 9 212 | 9 212 | 9 212 | **471** |
| r150 BURST, third burst | 581 | 9 322 | **581** | 9 322 | 9 322 | 9 322 | **581** |
| r40 BURST, mean | 2 153 | 1 796 | 1 861 | 1 720 | 1 796 | 1 796 | 842 |
| r150 BURST, mean | 2 171 | 1 848 | 1 880 | 1 741 | 1 848 | 1 848 | 860 |
| r40 RUN | 3 813 | 1 529 | 3 813 | 1 074 | 1 529 | 1 529 | 1 189 |
| r150 RUN | 3 923 | 1 735 | 3 923 | 1 090 | 1 735 | 1 735 | 1 299 |
| r40 FLICK | 4 097 | 2 692 | **4 976** | 1 366 | 2 692 | 2 692 | 1 482 |
| r150 FLICK | 4 207 | 2 898 | **5 086** | 1 380 | 2 898 | 2 898 | 1 592 |
| r40 JUMPS | 3 145 | 958 | 1 397 | 1 359 | 958 | 958 | 1 397 |
| r150 JUMPS | 3 182 | 1 059 | 1 434 | 1 363 | 1 059 | 1 059 | 1 434 |
| c725 FLICK | 739 | 909 | 909 | 909 | 909 | 909 | 909 |
| c725 JUMPS | 563 | 676 | 676 | 676 | 676 | 676 | 676 |
| c725 BURST | 274 | 274 | 274 | 274 | 274 | 274 | 274 |
| r40 SMALL | 139 | 136 | 262 | 147 | 136 | 136 | 162 |
| r150 SMALL | 236 | 232 | 444 | 233 | 232 | 232 | 264 |
| c725 SMALL | 625 | 625 | 625 | 625 | 625 | 625 | 625 |

NORMAL, RUN and TURN-CLOCK at c725 and NORMAL at r40 and r150 are held frames in every arm. The model's BURST gives the
rows' stop by stop (r40 L 0, 0, 9 212, 0, 0, 1 562 against the rows' 2, 4, 9 382, 4, 4, 1 204; T 0, 0, 471, 4 143, 4 158,
4 146 against 2, 4, 486, 4 220, 4 237, 4 224), and JUMPS too (r40 L 906, 991, 977 against 932, 998, 993).

**SMALL is not the rows'.** The rows' jump, medians (**measured**, `fixed-tip-small.jsonl`, `under_cubic.py`): r40 T 1 160
(126–1 174, two modes), L 126; r150 T 588, L 587; c725 T 240, L 240; bytes per byte needed r40 T 1.078, L 1.001; r150 T
1.074, L 1.000; c725 T 1.000, L 1.072. The model gives neither arm: its T is 139, 236, 625 and its L 136, 232, 625, its
bytes per byte needed 1.000 in every arm and link, and `check.txt` holds no SMALL line (its SMALL opening is not today's,
§2). In it S's jump is over T's and L's at r40 (162 against 139, 136) and r150 (264 against 236, 232), and L+fifo's near
twice (262, 444): a sign inside a model that does not give the cell, nothing about readers.

**S's checks**, on every cell and link: the buffer never empty with a frame to write and room for it (0 ms at r40 and r150;
1–3 ms at c725, the model's 1 ms tick); the most unsent at any write 64 kB less one byte at most (L 64 kB; at c725 at
most 13 kB: there the send window, not L, held the writes); a frame landed twice only at c725 TURN-CLOCK, 5 frames, each
let go from the store and named in `again`, in T, L and S alike (today asks them again too).

**The predictions.** 1 (L+fifo): TURN-CLOCK taken, c725 not, **held**; "part of RUN's win given back, still under T"
**refuted**: RUN is T's to the millisecond and FLICK is slower than T (4 976 and 5 086 against 4 097 and 4 207), and it
takes BURST's third-burst loss, not predicted. 2 (L+waits): **held**, and it keeps BURST's 9.2 s. 3 (L+shallow): **held**,
identical to L. 4 (L+again): **held** for the stops; bytes twice untested. 5 (S): every r40 and r150 loss taken, **held**;
c725 within one frame of T, **held** at 170 ms on FLICK (one frame is 172) and 113 ms on JUMPS; the list's wins kept against
T, **held**; but against the build S gives back 0.44 and 0.38 s on JUMPS and holds frame 25 no longer (BURST's last two
bursts 1.5 s where the build held them), not predicted.

**c725 is the send window's, not any rule's.** Every arm of the list gives the same stop there, and it moves with the
fitted window alone: S's FLICK is 739 at 6 MB (T's), 909 at 8 MB, 1 078 at 10 MB (quinn's own); JUMPS 563, 676, 789.
Under Cubic with its 725 ms buffer the congestion window (11 MB) is over the send window, so everything written is sent at
once and L never binds (13 kB at most unsent at a write); what is ahead at a stop is what is in flight, which T keeps
smaller by asking four frames at a time.

## 5 · Case by rule, and what remains under the spec

| case (§1) | rank | a message | the limit | twice | gone under S |
| --- | --- | --- | --- | --- | --- |
| TURN-CLOCK r40, r150 | **causes it**: fifo alone takes it | **causes it**: waiting alone takes it | not alone | no | **yes** (model) |
| BURST's third burst r40, r150 | **causes it**: fifo alone takes it | no | no | no | **yes** (model) |
| FLICK c725 | no | no | no | no | **no**: the send window's (model; 8 MB fitted) |
| JUMPS c725 | no | no | no | no | **no**: as FLICK |
| BURST c725 (the rows' 282 → 319) | not given by the model | | | | not shown |
| bytes twice, SMALL c725 | | | | **by the code**: only the timer writes again | **theory**: `again` leaves nothing to guess; not modelled |
| SMALL r40, r150 (the list's win, not a loss) | | | | | **not shown**: the model gives neither today's SMALL nor the build's (§4) |

**What remains under the spec** (model's frames, time **derived** from a frame's 0.86 s at 20 Mbit/s and 0.17 s at 103):

* **r40 and r150, the six gesture cells** (SMALL is not one): one frame ahead of a stop, the one being sent when its list arrives, which finishes
  (decided): RUN 20, FLICK 15, JUMPS 31 and 26, BURST 16, 21, 26 (today: four). Its rest is 0 to 0.86 s, half on average;
  in the model JUMPS waited 0.78 s of it (the jump came 0.1 s after 31 began), against the build, whose newest list passed
  the frame in flight. No stop of the six gesture cells under S is slower than today's (SMALL: below).
* **c725, FLICK and JUMPS:** at a fitted 8 MB send window, one frame more than today ahead, 0.17 s; none at 6 MB, two at 10 MB.
  It is not L's: §4 of the spec leaves what is in flight to the controller, and under `cubic-restart` with this buffer what
  is in flight is the send window. A loss that remains, then, but of the controller and the window, under the spec as
  written; whether `bbr-bound` keeps less in flight than today's asks is not modelled.
* **The gestures the list won:** in the six gesture cells, none lost under S against today. Its SMALL wins (the jump at
  r40, 126 against 1 160 ms; bytes per byte needed 1.000–1.001 against 1.074–1.078 at r40 and r150, **measured**) are
  **not shown** under S: the model gives neither today's SMALL nor its bytes (§4). Against the build, S's finish costs JUMPS 0.4 s a stop
  and the frames it no longer writes ahead cost BURST's last bursts 1.5 s, while it takes the build's 9.2 s.
  **The rule that loses a win:** first-written-first-sent *without* the other rules (L+fifo) loses FLICK to today by
  0.9 s at r40 and r150: every message still begins a frame, now behind all the others.

## 6 · Scope

The rows: `dbts_b1`'s 50 frames padded to 2.08–2.20 MB and 600 frames of 50 000 B, three simulated links (r40, r150 at
20 Mbit/s with a 170-packet queue; c725 at 103 Mbit/s with a 725 ms buffer), `cubic-restart` and not the deployed
`bbr-bound`, no loss, no phone, one 4-core cloud container per set; c725 cells lost visits to VOID (§1). The model: one
visit a cell; no loss, no disk or decode time, a window and round trip fixed from the rows, a send window fitted (§2); it
gives today's orders and stops, the build's at TURN-CLOCK r150, JUMPS and BURST stop by stop at r40 and r150, and the
stops' sign everywhere but BURST c725, and nothing about SMALL (neither arm's jump nor bytes) or bytes twice. No time from the model is a reader's.

## For the owner, in plain words

We looked at every place where the ordered list, as built, was slower than today, and found which of its rules caused
each. Two rules of the build did most of the harm: each new list was put ahead of everything sent before, and each
message started one more image whatever the limit. Together they starve the images the reader asked for first. That is
why turning back waited 1.3 to 1.6 seconds, and it also hid a worse case the averages did not show: in a burst of quick
steps, one image waited 9.4 seconds on both slow test links, where today waits half a second. A simulation that
reproduces today's behaviour on every gesture test, and the build's on most, says the written design (images sent in the order
they were started, a small buffer, a message only replacing the list) removes all of these on the slow links, and in
the six gesture tests is never slower than today there. The many-small-images test, where the list helped most (its
jump about a second faster on one slow link, and, on the slow links, almost no image sent twice where today sends 7 to 8 % again), the
simulation does not reproduce, so it shows neither that the design keeps that win nor that it loses it; on the gesture
tests the design is about half a second slower than the build on a jump, because an image already being sent is
finished. On the fast cellular test link, with its very large network buffer, the design is still one
image (about a sixth of a second) slower than today on a fast scroll or a jump, at the network library's send window
as the simulation fitted it (none at a smaller one, two at the library's default). That one is not the list's doing: it is
how much the network library lets the server send ahead under that congestion controller, which the design leaves to
the controller. The deployed controller is a different one and was not simulated, so that case is open.

## Proposed lines for `LIST-DESIGN/page.md` (not edited there)

* **§7, BURST row:** "a burst, slow links: one stop 486 → 9 382 ms (r40) and 596 → 9 493 (r150), hidden by the mean (0.805);
  c725 282 → 319 ms" | "15 begun under the first list naming it stayed under every later list's frames; c725: frames written
  ahead under the deep limit" | "first written, first sent (the model: gone)".
* **§7, TURN-CLOCK row, add:** "the send window caught the fifth frame begun, so 19 landed first; T had six frames whole by the
  turn, the build three".
* **§7, FLICK and JUMPS rows:** "here: not the buffer's L: what is in flight under the controller and quinn's send window"
  in place of "a shallow buffer: one or two ahead" and "the same, to check".
* **§4, after "How small L can be":** "quinn's send window, bytes written and not yet acknowledged (10 MB by default), bounds
  what is ahead too: where the congestion window is over it (Cubic on a deep buffer) everything written is in flight at once,
  L never binds, and what is ahead at a jump is the send window (the model at c725: one frame more than today at 8 MB)."
