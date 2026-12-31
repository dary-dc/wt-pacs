# The ordered list: its design

Draft 6, 2026-12-31, from the owner's corrections of drafts 1 to 5 (in git at `c9f704fdd`, `05ef4650c`, `523bca257`, `1845d9cb04`, `0e0dccd4a`) and the results of LIST-LOSSES-TRACED, LIST-FINISH-OR-CANCEL and LIST-TWO-GAINS. This page is the spec: code, tests and
trials are corrected from it, never the reverse. The owner, 12-30: apply it on a branch, study it and compare it with today; nothing is merged or turned on. It replaces the rules spread over
`docs/queue/LIST-PROPOSAL/page.md`, `list-every-gesture.md` §1 and `docs/WIRE.md` §The list.
**Theory decides, a run checks (the owner, 12-31).** A model or a trial shows that the build does what the theory says and finds what the theory forgot; a figure alone decides no rule here, and one that contradicts the theory is explained before either is changed.
Labels: **decided** (the owner, 12-30), **read** (in code or rows), **measured**, **derived**, **theory**, **open**.

## 1 · Words

| word | meaning |
| --- | --- |
| **the window, D** | the frames around the reader the page keeps decoded, D of them, the reader's own included. A count, not a radius (§6) |
| **the list** | the window's frames the page has not received, in the order it wants them. At most D |
| **written** | the server has begun to give the frame to the QUIC library, and finishes it. It cannot be taken back |
| **the QUIC send buffer** | on the server: bytes written and not yet sent on the network, all frames together. *Shallow* means little is kept there |
| **the network queue** | in the network, at its slowest link: bytes sent and waiting there. Only the congestion controller shortens it. The test link c725 has a long one, 725 ms |
| **under way** | written and not acknowledged: in the QUIC send buffer, in the network queue or on the link |
| **the limit, L** | the server writes another frame only while the QUIC send buffer is under L |

## 2 · What it promises

1. **Order.** The next frame the server writes is the first of the newest list it has not written.
2. **A full link.** The QUIC send buffer never runs empty while the list has frames to write.
3. **Once.** A list never makes the server write a frame twice.
4. **A short wait after a jump.** Ahead of the new frame there is only what is already written (**decided**), and the QUIC send buffer is kept shallow so that this is little.
5. **Whatever the congestion controller (decided).** The four above hold under any controller. L alone does not give this: where the controller fills a long network queue, bytes leave the QUIC send buffer at once and L never binds. So what is under way has its own limit, W, and the server keeps it: today the page does, with its four asks, which is the wrong side for it (§4).
6. **Simpler than today (decided).** The list exists to simplify the messages and the code behind them, on both sides. A new message, field or state in the server must be shown to be the only way. That it also does not load a server or a network already overloaded is **open** (§3).

## 3 · The page

1. It sends the whole list each time the reader moves, D changes, or a new connection opens. The newest list replaces the last.
2. It sends nothing when a frame lands: the server knows what it wrote.
3. **It never lists a frame it has received.** Every setting keeps each decoded frame compressed on the device and reads it from there (**read**), so a frame let go from the window is not asked again. The rare frame whose bytes are lost after they
   arrived (its decode failed, a decoder died, the kept copy was refused) is asked by name with today's `request_frame` in the build (`downloader.js` `toWire`, **read**). **Open:** the owner does not accept a second message beside the list for this; LIST-ONLY-MESSAGE compares the ways.
4. Frames travel as ranges, in order: `[[24,34],[23,20]]`. So a list costs by its runs, not by its frames (**read**: the build sends 35 to 91 bytes a message at D = 15); 2 000 frames in a row are one range.

Which frames, and their order, are one thing and travel together. Either can change alone: with a whole series inside the window, every step changes the order and not the frames; at a slow scroll the
frames change at the far end and the rest keep their order. One message covers both, so neither needs its own rule.

**When a list is sent (decided, 12-31): each time it changes, with no cap.** A list commits the server to nothing; it replaces the last. A cap of one list in flight would add up to a round trip at every jump and need an answer from the server; the owner refuses that cost. Lists carry no number: they travel on one reliable, ordered stream, so the last to arrive is the newest.
On an uplink that loses packets a lost list holds back the ones after it, as a lost ask does today. **Open:** LIST-ON-A-LOSSY-UPLINK.

## 4 · The server

It keeps the newest list, the frames it has *written in this connection*, and one counter. It repeats:

1. **A message arrived?** The new list replaces the old, and a list never waits behind other messages in the server (LIST-MESSAGES-UNDER-OVERLOAD found and fixed that: with eight messages waiting it acted on an old list). Nothing is written because of a message (rule 2 alone decides that).
2. **Is the QUIC send buffer under L**, and what is under way under W? If not, wait.
3. **Write**, whole, the first frame of the list not yet written.

**Priority: first written, first sent (decided).** Each frame's stream ranks one below the one before it, whichever list it came from. The last frame of an old list ends, then the new list's first
begins. No bands by list, no rank changed afterwards. It is what the fill does today (`link.rs` `fill_priority`, **read**).

**When a newer list arrives, the old one is discarded whole (decided).** The new list alone says what is sent and in which order; nothing of the old one is carried over or compared. So a frame not written has
no state: it is sent if the newest list names it. A frame written finishes, and no list makes it be written again.

**When is a frame written a second time? Open.** The owner refused the first way below, 12-30: the list is there to simplify the messages. The branch has it until LIST-ONLY-MESSAGE answers. The three weighed so far:

| | new on the wire | what the server remembers | what goes wrong |
| --- | --- | --- | --- |
| `request_frame` for a lost frame (in the build) | nothing | the frames it wrote, for the connection's life | nothing known; the rare lost frame costs one request, as today |
| a list may resend once the frame is acknowledged (the owner) | nothing | the frames it wrote and are not acknowledged | the browser acknowledges a frame before the page's code sees it; a list sent in between still names it, and it goes twice: 13 to 95 frames over the model's cells at 10 to 50 ms between the two (LIST-TWO-GAINS §5) |
| the page names it in `again` | a field in the list | as the first | a second way to say what `request_frame` says |

The server must remember something in every way: a list names frames still on their way, and only the server knows which those are. This is not the page's knowledge kept twice: the page knows what arrived, the server what left.

**Why L counts the whole QUIC send buffer (decided, simpler than draft 1).** Draft 1 counted only the frames *ahead in the list*, because it let ranks change, so some waiting bytes would not have been ahead. With
first written, first sent, every waiting byte is ahead. One number says it all.

**L = 64 KB up to 100 Mbit/s (theory and model,** LIST-FINISH-OR-CANCEL**):** 1.25 × the link's rate × the time to wake and read the next frame, and not under one batch of 35 KB. At 300 Mbit/s the next frame must be read ahead, or L be about 250 KB.
It does not grow with the round trip: bytes sent and awaiting their acknowledgement are not in it. The server counts it itself (a small patch to the QUIC library, built).

**W, the limit on what is under way (theory, then model;** LIST-UNDER-WAY-LIMIT**, reviewed):** a link at rate R with shortest round trip m, whose receiver acknowledges up to a later, is full while at least R × (m + a) is under way. Anything over R × m only waits ahead of the next frame. So a count of frames cannot be right: four frames of 50 KB are too few, four of 2 MB too many.
W is the QUIC library's own send window, a setting, with each frame handed over in 64 KB pieces, since the library frees room only when a whole piece is acknowledged. It needs no controller and no patch. A limit that follows the measured rate was refused: it needs a patch and leaves the link idle once the round trip lengthens.
**Its size is open.** A fixed W is a ceiling on the link's rate, (W − 64 KB) ÷ (m + 25 ms) (**derived**):

| W | m = 26 ms | 40 ms | 150 ms |
| --- | --- | --- | --- |
| 2 MiB (in the build) | 319 Mbit/s | 250 | **93** |
| 4 MiB | 648 | 508 | 189 |

**What finishing costs (derived).** A frame is written whole, so at a jump up to one frame plus L is ahead: with L small, half a frame on average.

| a frame of 1.64 MB | today, up to 10 MB written ahead | this design, at most | on average |
| --- | --- | --- | --- |
| 20 Mbit/s | 4.0 s | 0.66 s | 0.33 s |
| 100 Mbit/s | 0.80 s | 0.13 s | 0.07 s |

What the network itself has queued comes on top, in both; W bounds it here.

**Finish, decided and tested (model):** cancelling or pausing the frame being sent would save 0.2 to 0.5 s a stop at 20 Mbit/s with 2 MB frames, and loses more elsewhere: a cancel 1.1 s when the reader turns back onto the frame, a pause 0.3 to 0.4 s on a run.

## 5 · Two gains: what each gives

LIST-TWO-GAINS, reviewed; a model, no reader's time. The wait at the stop in ms, frames of 2 MB, 20 Mbit/s, 40 ms link:

| gesture | today | today + shallow | the list, four frames under way | the list + shallow |
| --- | --- | --- | --- | --- |
| fast scroll | 3 813 | 3 813 | 3 813 | **1 189** |
| flick | 4 097 | 4 097 | 4 097 | **1 482** |
| jumps | 3 145 | 3 145 | 2 561 | **1 397** |
| bursts | 2 153 | 2 153 | 1 861 | **842** |

* **The list alone** ties with today, and wins on jumps and bursts, as the owner predicted: one message, where today a new ask waits for one of the four to land. It lost once: a scroll during the opening fill at 150 ms, 4 022 against 3 524 ms, because it finishes the opening's frames already written, which today's asks overtake; together with the shallow buffer that scroll takes 1 479 ms (settled, the owner, 12-31). On small frames four under way leave the link idle.
* **The shallow QUIC send buffer alone** changes no wait: the page paces, and each of its four asks must be served whatever the reader does next; the buffer only moves where they wait. It stops frames being sent twice.
* **They go in together.** The gain is in the pair: the list tells the server what is wanted now, the shallow buffer lets it decide late.

So the list alone is not built nor tried further: the model answers it, and a bound of four frames would be code made only to be measured.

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
| flick and jumps, the link with a long network queue, under Cubic: 762 → 934, 577 → 689 ms | six frames ahead of the stop's instead of five. Today never fills the network queue: its page asks four at a time. The list keeps the link full, and Cubic lets up to 11 MB out, so bytes leave the QUIC send buffer at once and wait in the network, where nothing can be taken back and L does not reach | **stays under Cubic with L alone**, one frame (0.17 s); gone with W at 2 MB (400 and 337 ms, model). With the short queue `bbr-bound` keeps (deployed): 739 → **401** and 563 → **337** ms, faster than today |
| burst, that link: 282 → 319 ms | frames written past the stop | gone |
| 7 % of bytes twice, that link, small frames | the build let a list resend a frame once acknowledged; not reproduced | cannot happen: no list resends |

## 8 · To investigate

1. Today and the list side by side in theory, W's size in it (LIST-IN-THEORY); lists on a lossy uplink (LIST-ON-A-LOSSY-UPLINK); the list as the only message: LIST-ONLY-MESSAGE proposes one field, `forget`, for the owner; the trial, ORDERED-LIST-TRIAL, running.
2. **Small frames** (600 of 50 KB), where the list won most and the model does not reproduce the rows.
3. **The WebSocket**, whose send buffer is TCP's: how the server reads it.
4. ***Wider* and *whole series***: the options are in `docs/queue/WIDER-AND-WHOLE-WORTH/page.md` §5, for the owner; WIDER-AND-WHOLE-REMOVAL-DRAFT (PR 1102) shows all that would go. Left open by the owner, 12-31. Until then the list serves *nearby* and *on demand*, and those two keep today's requests.

## 9 · How it is checked

* **A model first:** random runs of gestures against §4's loop and a pretend link with a clock. After every write: it was the first of the newest list (1), the link was not idle (2), no frame twice but for a `request_frame` (3),
  at most L and one frame ahead (4). The build's faults go back in one at a time and each must be caught.
* **Then the trial**, on the product's viewer under the deployed controller (`bbr-bound`), and under Cubic on the link with a long network queue: today as deployed, today with the shallow buffer, and the design, with a scroll *during the opening fill* added to the gestures, since that is where today sends frames twice.
* **Adopted if** no gesture on any link is slower than today beyond the spread between rounds, and it is faster where today waits seconds.
