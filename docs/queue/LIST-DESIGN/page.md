# The ordered list: its design

Draft 3, 2026-12-30, from the owner's corrections of drafts 1 and 2 (in git at `c9f704fdd` and `05ef4650c`) and the results of LIST-LOSSES-TRACED and LIST-FINISH-OR-CANCEL. This page is the spec: code, tests and
trials are corrected from it, never the reverse. The owner, 12-30: apply it on a branch, study it and compare it with today; nothing is merged or turned on. It replaces the rules spread over
`docs/queue/LIST-PROPOSAL/page.md`, `list-every-gesture.md` §1 and `docs/WIRE.md` §The list.
Labels: **decided** (the owner, 12-30), **read** (in code or rows), **measured**, **derived**, **theory**, **open**.

## 1 · Words

| word | meaning |
| --- | --- |
| **the window, D** | the frames around the reader the page keeps decoded, D of them, the reader's own included. A count, not a radius (§6) |
| **the list** | the window's frames the page has not received, in the order it wants them. At most D |
| **written** | the server has given the whole frame to the QUIC library. It cannot be taken back |
| **the QUIC send buffer** | on the server: bytes written and not yet sent on the network, all frames together. *Shallow* means little is kept there |
| **the network queue** | in the network, at its slowest link: bytes sent and waiting there. Only the congestion controller shortens it. The test link c725 has a long one, 725 ms |
| **the limit, L** | the server writes another frame only while the QUIC send buffer is under L |

## 2 · What it promises

1. **Order.** The next frame the server writes is the first of the newest list it has not written.
2. **A full link.** The QUIC send buffer never runs empty while the list has frames to write.
3. **Once.** A frame is written once, unless the page says it needs it again.
4. **A short wait after a jump.** Ahead of the new frame there is only what is already written (**decided**), and the QUIC send buffer is kept shallow so that this is little.

## 3 · The page

1. It sends the whole list each time the reader moves, D changes, a frame is needed again, or a new connection opens. The newest list replaces the last.
2. It sends nothing when a frame lands: the server knows what it wrote.
3. **`again`**: a frame the page received in this connection and needs once more (let go from memory and wanted back, or its decode failed) is named in `again`, in one message only.
   Without it the server cannot tell such a frame from one still on its way when the list left.

4. Frames travel as ranges, in order: `[[24,34],[23,20]]`. So a list costs by its runs, not by its frames (**read**: the build sends 35 to 91 bytes a message at D = 15); 2 000 frames in a row are one range.

Which frames, and their order, are one thing and travel together. Either can change alone: with a whole series inside the window, every step changes the order and not the frames; at a slow scroll the
frames change at the far end and the rest keep their order. One message covers both, so neither needs its own rule.

## 4 · The server

It keeps the newest list, one bit a frame (*written in this connection*), and one counter. It repeats:

1. **A message arrived?** The new list replaces the old; `again` clears those frames' bits. Nothing is written because of a message (rule 2 alone decides that).
2. **Is the QUIC send buffer under L?** If not, wait.
3. **Write** the first frame of the list whose bit is clear, whole, and set its bit.

**Priority: first written, first sent (decided).** Each frame's stream ranks one below the one before it, whichever list it came from. The last frame of an old list ends, then the new list's first
begins. No bands by list, no rank changed afterwards. It is what the fill does today (`link.rs` `fill_priority`, **read**).

**When a newer list arrives, the old one is discarded whole (decided).** The new list alone says what is sent and in which order; nothing of the old one is carried over or compared. So a frame not written has
no state: it is sent if the newest list names it. A frame written finishes, and is not written again while its bit is set.

**When may a frame be written a second time? Two ways, open for the owner:**

| | the server forgets a frame once it is acknowledged whole (the owner, 12-30) | the page says `again` (proposed) |
| --- | --- | --- |
| rule | a named frame is skipped while in the QUIC library; once acknowledged whole, a list naming it sends it again | a named frame is skipped once written; `again` clears it |
| correct | yes in the usual order. If the page wants a frame back before its acknowledgement arrives, that list is skipped and nothing sends it until another list does | yes, if the page names every frame it lost |
| sends a frame for nothing | when the list crosses the delivery: the browser acknowledges a frame before the page's code has seen it, so a list sent in between still names it; also when the list's packet is lost and comes late (**theory**) | never |
| if it goes wrong | a frame sent twice | a frame that never comes: the page's bug, so the retry timer the page has must name `again` |
| costs | the server follows acknowledgements frame by frame | one field in the message; the server keeps one bit a frame |

The build used the first with one round trip of grace, and 43 of 600 small frames were still sent twice on the link with the long network queue (**measured**; why the list was read so late is not known). LIST-TWO-GAINS and the trial try both.

**Why L counts the whole QUIC send buffer (decided, simpler than draft 1).** Draft 1 counted only the frames *ahead in the list*, because it let ranks change, so some waiting bytes would not have been ahead. With
first written, first sent, every waiting byte is ahead. One number says it all.

**L = 64 KB up to 100 Mbit/s (theory and model,** LIST-FINISH-OR-CANCEL**):** 1.25 × the link's rate × the time to wake and read the next frame, and not under one batch of 35 KB. At 300 Mbit/s the next frame must be read ahead, or L be about 250 KB.
It does not grow with the round trip: bytes sent and awaiting their acknowledgement are not in it. The server counts it itself (a small patch to the QUIC library, built).

**What finishing costs (derived).** A frame is written whole, so at a jump up to one frame plus L is ahead: with L small, half a frame on average.

| a frame of 1.64 MB | today, up to 10 MB written ahead | this design, at most | on average |
| --- | --- | --- | --- |
| 20 Mbit/s | 4.0 s | 0.66 s | 0.33 s |
| 100 Mbit/s | 0.80 s | 0.13 s | 0.07 s |

What the network itself has queued comes on top, in both; that is the controller's.

**Finish, decided and tested (model):** cancelling or pausing the frame being sent would save 0.2 to 0.5 s a stop at 20 Mbit/s with 2 MB frames, and loses more elsewhere: a cancel 1.1 s when the reader turns back onto the frame, a pause 0.3 to 0.4 s on a run.

## 5 · Two gains, kept apart

* **The list.** The server always knows what is wanted now: nothing passed is sent, no round trip between asks, no frame twice.
* **The shallow QUIC send buffer.** Less is ahead of the next frame, with asks or with the list. It takes about three quarters of what a jump can gain (**model**, 2 MB, 20 Mbit/s).

They are two switches and are studied apart: today; today with the shallow buffer; the list with at most four frames written and not acknowledged, as today's asks; the list with the shallow buffer.
*The owner's prediction (theory):* on a jump the list alone is about the same as today's independent asks, on any link.
**They are not independent under "first written, first sent" (model):** with the build's deep QUIC send buffer that priority alone made a flick 0.9 s slower than today, since everything written goes first. The list therefore needs a bound; the question is which.

## 6 · The window's size, D

* **Today (read,** `client/view/controller.js`**):** D = 256 MiB ÷ the bytes of one decoded frame, the same on every device; 15 for `dbts_b1`. When the reader moves, about 3 frames ahead for each one behind: at D = 15, the reader's
  own, 10 ahead, 4 behind. At rest, both sides alike.
* **The list's length follows from D:** D less the frames already received.
* **D should follow the device's free memory (the owner, 12-24 and 12-30).** An app can: every system reports it and warns (PR 820, a rule, nothing built). A web page cannot: no browser gives free
  memory or a warning; Chrome gives a coarse class of the device (`navigator.deviceMemory`), others nothing (PR 801). So D is one number given to the page by whoever knows: today's constant in a browser, the app's rule in an app.
  The list works with any D, and a change of D is one more list.

## 7 · Where the build lost

LIST-LOSSES-TRACED, reviewed: causes read from every kept visit and the code; the design tried in a model that gives today's order in 17 of 18 cells.

| case, today → the build | cause | under this design (model) |
| --- | --- | --- |
| turning back to frame 17, 40 and 150 ms links: 4 → 1 608 and 1 302 ms | 4 ms is a paint from memory: today 15 to 20 had landed, in order, before the turn. In the build 17 was started, then passed by every later frame, so it had not landed and had to come from the server | gone: 17 is in memory at the turn |
| the third burst, same links: 486 → 9 382 ms, hidden by the cell's mean | the same: the frame begun first waited for ten begun after it | gone |
| flick and jumps, the link with a long network queue: 762 → 934, 577 → 689 ms | one frame more written ahead than today's four asks allow | **stays, one frame (0.17 s).** Under Cubic the bytes leave the QUIC send buffer at once into the network queue, where L does not reach. The deployed `bbr-bound` keeps that queue short; not tried |
| burst, that link: 282 → 319 ms | frames written past the stop | gone |
| 7 % of bytes twice, that link, small frames | §4's timer; not reproduced | not known |

## 8 · To investigate

1. The two gains apart (§5), and the two ways of §4: LIST-TWO-GAINS, then the trial.
2. **Small frames** (600 of 50 KB), where the list won most and the model does not reproduce the rows.
3. **The WebSocket**, whose send buffer is TCP's: how the server reads it.
4. ***Wider* and *whole series***: worth keeping at all? WIDER-AND-WHOLE-WORTH. Until then the list serves *nearby* and *on demand*, and those two keep today's requests.

## 9 · How it is checked

* **A model first:** random runs of gestures against §4's loop and a pretend link with a clock. After every write: it was the first of the newest list (1), the link was not idle (2), no frame twice without `again` (3),
  at most L and one frame ahead (4). The build's faults go back in one at a time and each must be caught.
* **Then the trial**, on the product's viewer under the deployed controller (`bbr-bound`): today as deployed and §5's three others, with a scroll *during the opening fill* added to the gestures, since that is where today sends frames twice.
* **Adopted if** no gesture on any link is slower than today beyond the spread between rounds, and it is faster where today waits seconds.
