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
| **the limit** | unsent bytes under the congestion window (`link.rs` `begin_after`) | the buffer under L, a few tens of kB |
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
| **BURST c725**, 282 → 319 ms | stop 20: 18, 19 ahead, 393 ms; stop 25: 22, 23, 24 ahead, 644 ms | stop 20: 18, 19, **21, 22, 23**, 1 010 ms; stop 25: held, 25 ms | §7's "not explained", explained: 20 was begun under list 16 (it is c + 4 there) at that list's band; lists 17–19 began 21–23 above it (*rank*, *limit*); at stop 20 the walk passes over 20, open, so it stays under them. The same frames written ahead held 25 by the next stop |
| **bytes twice, SMALL c725**, 1.072 | 1.000 | 643 or 644 frames arrived for 600, in all 12 visits (VOID ones too), one list at the dial and one at the jump | which frames came twice the rows cannot say (no write tally at this commit). By the code only the *twice* rule can write a frame again; it does when a list naming a frame is read more than that frame's round trip, read at its write, after its delivery. At the dial the round trip read was the empty queue's, 26 ms, and Cubic filled the 725 ms buffer later (L's sessions end at 267 ms; T's, app-limited, at 29 ms). How the jump's list came to be read that late is **not shown** |
| **bytes twice, three gesture visits**, c725 | 1.000 | TURN-CLOCK r3 1.028 (one frame); FLICK r5 1.036 and BURST r2 0.975 with 8 and 3 frames still owed | the first is a frame twice, by the same rule; the other two are frames still arriving at the visit's end, which the measure cannot tell from bytes twice (`list-under-cubic.md` §5) |

**Corrections to `LIST-DESIGN/page.md` §7.** TURN-CLOCK: right, and incomplete — the send window is why 19 lands first
and why nothing landed for 3.4 s; T landed six whole frames by the turn, L three, the rest of its bytes in frames left half
sent. FLICK: right that it is one frame, but its cause is not the deep buffer alone: the deep limit let the extra frame be
written, and per-message begins with newest-first ranks reversed the first four. JUMPS: not "about one frame more ahead"
at the first stop — the same frames, and the new frame's write waited behind a frame being written; one frame more at the
second. BURST: explained (above); "mixed" is one cause seen twice. Bytes twice: the timer, as §7 says, but under a round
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
