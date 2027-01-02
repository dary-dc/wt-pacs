# The ordered list: its design

Draft 13, 2027-01-02, from the owner's corrections of drafts 1 to 12 (drafts in this file's git history) and the results of LIST-LOSSES-TRACED, LIST-FINISH-OR-CANCEL and LIST-TWO-GAINS. This page is the spec: code, tests and
trials are corrected from it, never the reverse. The owner, 12-30: apply it on a branch, study it and compare it with today; nothing is merged or turned on. It replaces the rules spread over
`docs/queue/LIST-PROPOSAL/page.md`, `list-every-gesture.md` §1 and `docs/WIRE.md` §The list.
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
5. **Whatever the congestion controller (decided).** Not by preference: none we have can be relied on for our links. The four above hold under any controller. L alone does not give this: where the controller fills a long network queue, bytes leave the QUIC send buffer at once and L never binds. So what is under way has its own limit, W, and the server keeps it: today the page does, with its four asks, which is the wrong side for it (§4).
6. **Simpler than today (decided).** The list exists to simplify the messages and the code behind them, on both sides. A new message, field or state in the server must be shown to be the only way. That it also does not load a server or a network already overloaded is **open** (§3).

**The links that count (decided, the owner, 12-31):** those our readers commonly have. Extremely slow links and rare events are not targets: they may be studied, the design must still work there, and nothing is built for them.

## 3 · The page

1. It sends the whole list each time the reader moves, D changes, or a new connection opens. The newest list replaces the last.
2. It sends nothing when a frame lands: the server knows what it wrote.
3. **It never lists a frame it has received.** Every setting keeps each decoded frame compressed on the device and reads it from there (**read**), so a frame let go from the window is not asked again. The rare frame whose bytes are lost after they
   arrived (its decode failed, a decoder died, the kept copy was refused) is asked by name with today's `request_frame` in the build (`downloader.js` `toWire`, **read**). **Open:** the owner does not accept a second message beside the list for this; LIST-ONLY-MESSAGE compares the ways.
4. Frames travel as ranges, in order: `[[24,34],[23,20]]`. So a list costs by its runs, not by its frames (**read**: the build sends 35 to 91 bytes a message at D = 15); 2 000 frames in a row are one range.

Which frames, and their order, are one thing and travel together. Either can change alone: with a whole series inside the window, every step changes the order and not the frames; at a slow scroll the
frames change at the far end and the rest keep their order. One message covers both, so neither needs its own rule.

**When a list is sent (decided, 12-31): each time it changes, with no cap.** A list commits the server to nothing; it replaces the last. A cap of one list in flight would add up to a round trip at every jump and need an answer from the server; the owner refuses that cost. Lists carry no number: they travel on one reliable, ordered stream, so the last to arrive is the newest.
On an uplink that loses packets the stream holds a newer list until the lost one is sent again, about one round trip: never out of order, sometimes late (LIST-ON-A-LOSSY-UPLINK, reviewed, theory and a replay). Today's asks wait the same way, less often: at 1 % loss a flick's last list is late in 8, 13 and 18 % of flicks (r40, r150, c725), today's last ask in 1, 1 and 4 %; the mean cost is 5, 13 and 86 ms a flick.
A datagram is worse: a lost last list is never sent again. A stream for each list, ordered by QUIC's own stream number, brings it to about 1 % for about 60 lines and nothing on the WebSocket. **Decided (the owner, 12-31): the one ordered stream, as built; more only if a measurement on a real link asks for it.**

## 4 · The server

**The loop the owner describes (12-31), the target:** one place for the newest list, each arrival replacing what is there; what is written finishes; when there is room, the first frame of the list there is written, and so on. The build does this, but today's asks share its way in, a queue of eight, so the list needs a place beside that queue (`asks.rs`, about 60 lines, **read**). With the list as the only message the queue goes and the one place is left.

**What it remembers: open, one proposal (LIST-SIMPLEST-SERVER, reviewed; theory and model).** With no memory each list makes the server send again what is still on its way: up to three bytes sent for one needed. The least that prevents it is **a mark on each entry of the list in its place**: *written*. A new list keeps the marks of the frames it still names; the rest go. A frame lost on the page: a list without it, then a list with it.
No field, no second message, nothing for the connection's life. It gives up one case: a frame left out and named again while still on its way goes twice (1 to 5 frames of 2 MB in a jump away and back; also a turn on c725). It replaces the build's record of every frame written, `request_frame` for a lost frame, and `resend`. **Not accepted (the owner, 12-31):** it still sends that case twice.

**LIST-NEVER-TWICE (reviewed; every order of events checked for a few frames):** lists alone cannot keep both promises, whatever the page does: "left out and back while on its way" and "landed, then lost" look the same to the server, and only the page knows which it is. Two ways hold: one field, `resend`, naming once a frame the page let go and wants back, with one bit a frame in the server for the connection; or no field, and a new connection at each such frame (0.16 to 0.87 s, on devices with no store). **For the owner;** the lists-only branch is built with `resend` so as not to wait (it was called `forget`; the owner renamed it, 01-01). How often (RESEND-HOW-OFTEN, reviewed; reading and arithmetic): eight cases, five of which the page could remove by itself. No series of the repository reaches the commonest, which needs more than 256 MiB of compressed frames and no disk store; the others are failures, and how often they happen is not known.
When it is needed: a frame that landed on this connection and is gone, on a device that cannot store frames, or whose stored copy is gone or damaged. On a live connection QUIC delivers every frame written, so none is lost on its way. The build repeats:

1. **A message arrived?** The new list replaces the old, and a list never waits behind other messages in the server (LIST-MESSAGES-UNDER-OVERLOAD found and fixed that: with eight messages waiting it acted on an old list). Nothing is written because of a message (rule 2 alone decides that).
2. **Is the QUIC send buffer under L**, and what is under way under W? If not, wait.
3. **Write**, whole, the first frame of the list not yet written.

**Priority: first written, first sent (decided).** Each frame's stream ranks one below the one before it, whichever list it came from. The last frame of an old list ends, then the new list's first
begins. No bands by list, no rank changed afterwards. It is what the fill does today (`link.rs` `fill_priority`, **read**).

**When a newer list arrives, the old one is discarded whole (decided).** The new list alone says what is sent and in which order; nothing of the old one is carried over or compared. So a frame not written has
no state: it is sent if the newest list names it. A frame written finishes, and no list makes it be written again.

**When is a frame written a second time? Open.** The owner refused the first way below, 12-30: the list is there to simplify the messages. LIST-ONLY-MESSAGE proposes a field, `resend`, not accepted either; LIST-SIMPLEST-SERVER proposes a mark on each entry (above); the branch keeps the first way until the owner decides. The three weighed so far:

| | new on the wire | what the server remembers | what goes wrong |
| --- | --- | --- | --- |
| `request_frame` for a lost frame (in the build) | nothing | the frames it wrote, for the connection's life | nothing known; the rare lost frame costs one request, as today |
| a list may resend once the frame is acknowledged (the owner) | nothing | the frames it wrote and are not acknowledged | the browser acknowledges a frame before the page's code sees it; a list sent in between still names it, and it goes twice: 13 to 95 frames over the model's cells at 10 to 50 ms between the two (LIST-TWO-GAINS §5) |
| the page names it in `again` | a field in the list | as the first | a second way to say what `request_frame` says |

Why the build remembers at all: a list names frames still on their way, and only the server knows which those are. Whether something smaller, or nothing, does is LIST-SIMPLEST-SERVER's question.

**Why L counts the whole QUIC send buffer (decided, simpler than draft 1).** Draft 1 counted only the frames *ahead in the list*, because it let ranks change, so some waiting bytes would not have been ahead. With
first written, first sent, every waiting byte is ahead. One number says it all.

**L = 64 KB up to 100 Mbit/s (theory and model,** LIST-FINISH-OR-CANCEL**):** 1.25 × the link's rate × the time to wake and read the next frame, and not under one batch of 35 KB. At 300 Mbit/s the next frame must be read ahead, or L be about 250 KB.
It does not grow with the round trip: bytes sent and awaiting their acknowledgement are not in it. The server counts it itself (a small patch to the QUIC library, built).

**W, the limit on what is under way (theory, then model;** LIST-UNDER-WAY-LIMIT**, reviewed):** a link at rate R with shortest round trip m, whose receiver acknowledges up to a later, is full while at least R × (m + a) is under way. Anything over R × m only waits ahead of the next frame. So a count of frames cannot be right: four frames of 50 KB are too few, four of 2 MB too many.
W is the QUIC library's own send window, a setting, with each frame handed over in 64 KB pieces, since the library frees room only when a whole piece is acknowledged. It needs no controller and no patch. **Fixed, unless a dynamic one proves clearly better (the owner, 12-31):** a W that follows the link would be a second controller beside the first, each moving the other. LIST-IN-THEORY §4 worked one out: it needs no patch, but idles the link once the round trip more than doubles, or needs a floor that brings back the fixed one's queue.
**Its size: 6 MiB, fixed, the default wherever the server is (decided, the owner, 01-01, "for now").** A fixed W is a ceiling on the link's rate, (W − 128 KB) ÷ (m + 25 ms) (**derived**):

| W | m = 26 ms | 40 ms | 150 ms |
| --- | --- | --- | --- |
| 2 MiB (the first trial) | 308 Mbit/s | 242 | **90** |
| 4 MiB (in the build) | 637 | 500 | 186 |
| **6 MiB** | 966 | 758 | 282 |

Theory (LIST-IN-THEORY §4, reviewed): under a controller that keeps the network queue short W is never reached, so it costs memory only, and today's 10 MB (quinn's default) would do. Under Cubic on a long network queue every byte over R × m waits there, so a smaller one is better. No fixed W is best at both ends.
**Why 6 (LINK-DATA-AUDIT, LIST-LIMIT-AND-CONTROLLER, LINKS-BY-WHERE-THE-SERVER-IS, reviewed).** What W must be is R × (m + 25 ms) + 128 KB, computed on each tile of Ookla's 2026 Q3 data, so that a fast link is not paired with another's long round trip:

| the server, beyond the nearest one | cellular, median and 90th percentile | Wi-Fi, the same | links 4 MiB fills, cellular and Wi-Fi |
| --- | --- | --- | --- |
| + 0 ms | 0.77, 2.0 MiB | 1.0, 2.1 | 99 %, 99 % |
| + 20 ms | 1.0, 2.8 | 1.6, 3.2 | 96, 96 |
| + 50 ms | 1.4, 3.9 | 2.3, 4.9 | 91, 81 |
| + 100 ms | 2.0, 5.7 | 3.7, 7.7 | 79, 55 |

So the server's distance decides, and it cannot be assumed that the server is in the reader's region (the owner, 12-31): LINKS-BY-WHERE-THE-SERVER-IS (reviewed; Ookla's tiles and RIPE Atlas's paths, no phone) finds that 6 MiB fills at least 89 % of links, phones and fixed, in every Mercosur country for a server anywhere measured in South America at the median path, 81 % at the slowest tenth of paths; 4 MiB falls to 71 %. From Uruguay: Buenos Aires 11 ms beyond, São Paulo 27, Santiago 45, the eastern United States 133. A server on another continent would want 8 to 10 MiB; with 6 nothing breaks, the rate is capped (about 300 Mbit/s from the eastern United States). **W does not fight the controller (theory, read):** what is in flight is the smaller of the two limits, so W can shorten the network queue and never lengthen it. It does not promise a short one: under a controller that fills the queue, at most (W − R × m) ÷ R, 0.3 s at 103 Mbit/s. **Measured since (ORDERED-LIST-ONLY-TRIAL, reviewed; simulated links, `bbr-bound`, no phone):** at c55 6 MiB is 0.17 s slower than 2 MiB on a flick and on a jump, because one or two more passed frames arrive first; at f140 2 MiB is up to 0.33 s slower than today and 6 MiB is not. So W is reached, or nearly, where the theory above said it would not be: LIST-W-CAUSE explains it, LIST-W-ARMS compares the ways. The build keeps 4 MiB, which never ran, until the owner chooses.

**The one loss the theory finds:** a jump while the window is still filling. Today's ask passes the fill's frame being sent; the list finishes it first, half a frame and L later: 1.27 against 0.84 s with 2 MB at 20 Mbit/s. **Accepted (the owner, 12-31), with no exception to the finish rule.** On the other side, a flick's stop: 1.27 against 3.6 s.

**What finishing costs (derived).** A frame is written whole, so at a jump up to one frame plus L is ahead: with L small, half a frame on average.

| a frame of 1.64 MB | today's asks, four owed | this design, at most | on average |
| --- | --- | --- | --- |
| 20 Mbit/s | 2.6 s | 0.66 s | 0.33 s |
| 100 Mbit/s | 0.52 s | 0.13 s | 0.07 s |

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

1. For the owner, on LIST-DECISION-PAGE: adopting lists only, `resend` (RESEND-FINAL-EVALUATION first; they lean to yes) and W. A stream for each list was tried with loss on the uplink (LIST-A-STREAM-EACH, reviewed, a relay, no phone): on fresh runs a stop came a frame late in 1 of 48 flicks on one stream and 0 of 48 on a stream each, so **the one ordered stream stays**. quinn's BBR read about half the link's rate in a model; the fix is reviewed and holds (PR 1108, not merged, no real link run yet).
   **The trial (ORDERED-LIST-TRIAL, reviewed, one rerun owed under Cubic; simulated links, no phone):** the design, with W at 2 MiB, is slower than today on no gesture measured and 2.2 to 2.9 s faster on fast scrolls, jumps and bursts at 20 Mbit/s, 0.3 to 0.5 s on the fast links. The shallow buffer alone loses up to 0.5 s.
   The version with lists only (**decided**, the owner, 12-31) is built, PR 1110, 702 product lines fewer; its trial (reviewed) keeps 25 of the first trial's 28 gains; the three not kept are a third burst at r150, now a tie, and two of 1 to 4 ms.
2. **Small frames** (LIST-SMALL-FRAMES; 600 of 50 KB), where the list won most and the model does not reproduce the rows.
3. **The WebSocket** (LIST-ON-A-WEBSOCKET), whose send buffer is TCP's: how the server reads it.
4. ***Wider* and *whole series***: the options are in `docs/queue/WIDER-AND-WHOLE-WORTH/page.md` §5, for the owner; WIDER-AND-WHOLE-REMOVAL-DRAFT (PR 1102) shows all that goes. **Decided (the owner, 12-31): both are gone**, PR 1102, merged into `claude/release-v0` on 01-01. Until then the list serves *nearby* and *on demand*, and those two keep today's requests.
5. **Series of several GB**, the target (the owner, 01-02), with no fixture yet: `docs/queue-large-series-2027-01-02.md`. There the memory copy of 256 MiB is always passed, so a page with no disk store needs `resend` in ordinary use.
6. **Cubic on a long queue** (LIST-UNDER-CUBIC-AGAIN), **the exact press** (LIST-EXACT-PRESS), **the native client** (LIST-ONLY-NATIVE-PORT).

## 9 · How it is checked

* **A model first:** random runs of gestures against §4's loop and a pretend link with a clock. After every write: it was the first of the newest list (1), the link was not idle (2), no frame twice but for a `request_frame` (3),
  at most L and one frame ahead (4). The build's faults go back in one at a time and each must be caught.
* **Then the trial**, on the product's viewer under the deployed controller (`bbr-bound`), and under Cubic on the link with a long network queue: today as deployed, today with the shallow buffer, and the design, with a scroll *during the opening fill* added to the gestures, since that is where today sends frames twice.
* **Adopted if** no gesture on any link is slower than today beyond the spread between rounds, but for the jump while the window is still filling (§4, accepted), and it is faster where today waits seconds.
