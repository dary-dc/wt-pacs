# The ordered list: its design, stated

Draft 1, 2026-12-27, for the owner to change. No code follows from it until the owner agrees. It replaces the
rules spread over `docs/queue/LIST-PROPOSAL/page.md`, `list-every-gesture.md` §1 and `docs/WIRE.md` §The list.
Labels: **read** (in code), **measured** (rows named), **derived**, **theory**.

## 1 · The promise

1. **Order.** The next byte the server sends belongs to the earliest frame of the newest list that still has bytes to send.
2. **Full link.** The link never waits while the newest list has bytes to send.
3. **Once.** No byte is sent twice for a frame, a packet lost on the way apart.
4. **A short wait for a new head.** When the reader lands on a frame nobody began, only the bytes already in the network are ahead of it.

Everything below serves one of these four. A rule that serves none is removed.

## 2 · Where a frame can be, and what a new list does to it

| state | what it means | the new list names it | it does not |
| --- | --- | --- | --- |
| **waiting** | no byte given to the QUIC library | takes its place in the new order | dropped |
| **begun, nothing sent** | in the library's buffer, no byte in the network | takes its place in the new order | dropped (its stream is reset) |
| **begun, partly sent** | some bytes in the network, the rest in the buffer | the rest takes its place in the new order | **open A** |
| **sent** | all bytes in the network | nothing: it arrives | nothing: it arrives |
| **held** | the page has it | the page does not name it | nothing |

## 3 · The rules

1. **One list.** The page sends every frame it wants and does not have, in order, each time that order changes other than by a frame landing. The newest list replaces all the others.
2. **One order.** Every frame with bytes left to send, begun or not, stands where the newest list puts it. No rank from an earlier list survives.
3. **When to begin.** A frame is begun when the unsent bytes of the frames *ahead of it in the list* are fewer than a limit W. The first frame has none ahead, so it begins at once; that is the whole rule for a jump.
4. **A message is not a reason to begin.** It changes the order; rule 3 alone decides what begins.
5. **W** is as small as keeps the link full: **open B**.

## 4 · The gestures are five effects

A gesture is a run of lists. What it does to the wire depends only on how the new list's head stands to the old one.

| effect | gestures | what the rules give |
| --- | --- | --- |
| the same head, more at the tail | opening, slow scroll, playback the link keeps up with | nothing changes on the wire: 15, 16, 17 … in order |
| the head moves past frames still owed | fast scroll, flick, a burst, playback faster than the link | the frame on view goes first; the ones passed fall behind it, or are dropped once outside the window |
| the head is a frame nobody began | jump, a jump during the fill, back to a place left | it begins at once, ahead of all; then its neighbours |
| the order turns round | turn back, rocking back and forth | held frames need nothing; the rest are put in the new order, those begun included |
| the list is empty, or ends | all held; another series | nothing is sent; what has no byte sent is dropped |

## 5 · What was built breaks rules 2, 3 and 4

`claude/list-under-cubic` (PR 1041), **read**: a message ends the limit's wait and a frame begins without the limit read
again (`server.rs` `steps`); each list ranks above all earlier ones (`link.rs` `walk_priority`); a begun frame named again
is passed over and keeps its old rank (`planner.rs` `walk_step`). So each message begins one more frame, and the newest and
farthest goes first. No arm isolates the three.

**Measured** (`lab/want-message/rows/fixed-tip-gestures.jsonl`, `dbts_b1`, 2.1 MB a frame, r40, round 2, frames 0 to 14 held):

| gesture | landed, today's messages | landed, the list |
| --- | --- | --- |
| slow scroll 0 → 12 | 15, 16 | none by the visit's end (all 6 visits) |
| fast scroll 0 → 24 | 15, 16, 17, 18, 19 … | 19, 20, 22, 24, 21, 18 |
| turn back 24 → 17 | 15, 16, 17, 18, 19 … | 19, 20, 22, 24, 23, 21, 18, 17, 16 |

At c725 the limit is no limit: it is the congestion window, 10.5 MB at the median under `cubic-restart`, five frames. Today the page
holds at most four frames owed, and the list took that away without putting anything in its place. The stop after a flick is
934 ms against 762 ms.

## 6 · Open, for the owner

* **A. A frame partly sent and no longer named.** *Finish it last*, when nothing named has bytes to send: nothing sent is wasted, its rest holds server memory meanwhile. Or *reset it*: memory back at once, its sent bytes wasted if the reader returns. Proposed: finish last.
* **B. What W measures.** *Unsent bytes against the congestion window* (as built): fills behind a deep buffer. *Unsent and unacknowledged bytes against delivery rate × the shortest round trip*: bounds the network's queue too, whichever controller runs. **Theory:** too small a W leaves the link idle on a fast change of rate. Proposed: the second, its size from a trial.
* **C. Ranks or parts.** *Ranks:* a begun frame is given whole to the library, and its priority changed by each list (`requeue-on-priority` makes that take effect on queued bytes, **read**); rule 3 needs unsent bytes per frame, where today's patch gives the connection's total. *Parts:* the server gives the library at most W bytes at a time, always from the first frame; no ranks, but up to W bytes stay ahead of a new head. To be settled by which is less code for the same landing order.

## 7 · How each rule is checked

* **Before any link:** random runs of lists against the server's real loop, over a pretend link with a clock. After every event: the next byte is the first frame's (promise 1), no byte twice (3), nothing idle (2). The faults of §5 go back in one at a time and each must fail. The earlier model had a server of its own with two frames begun at most, so it could not show them.
* **The gestures:** §4's rows, each with its landing order written before the run, by the same model.
* **On the links:** the same trial as `list-under-cubic.md`, whose rows are the baseline, with one count added: frames that landed while an earlier frame of the newest list was missing.
* **Adopted if** it is no slower than today at any gesture on any of the three links beyond the spread between rounds, and faster where today waits seconds.
