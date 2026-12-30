# The ordered list: its design

Draft 2, 2026-12-30, from the owner's corrections of draft 1 (in git at `c9f704fdd`). This page is the spec: code, tests and
trials are corrected from it, never the reverse. No product code follows until the owner agrees with it. It replaces the rules spread over
`docs/queue/LIST-PROPOSAL/page.md`, `list-every-gesture.md` §1 and `docs/WIRE.md` §The list.
Labels: **decided** (the owner, 12-30), **read** (in code or rows), **measured**, **derived**, **theory**, **open**.

## 1 · Words

| word | meaning |
| --- | --- |
| **the window, D** | the frames around the reader the page keeps decoded, D of them, the reader's own included. A count, not a radius (§6) |
| **the list** | the window's frames the page has not received, in the order it wants them. At most D |
| **written** | the server has given the whole frame to the QUIC library. It cannot be taken back |
| **the buffer** | bytes written and not yet sent on the network, all frames together |
| **the limit, L** | the server writes another frame only while the buffer is under L |

## 2 · What it promises

1. **Order.** The next frame the server writes is the first of the newest list it has not written.
2. **A full link.** The buffer never runs empty while the list has frames to write.
3. **Once.** A frame is written once, unless the page says it needs it again.
4. **A short wait after a jump.** Ahead of the new frame there is only what is already written (**decided**), and the buffer is kept shallow so that this is little.

## 3 · The page

1. It sends the whole list each time the reader moves, D changes, a frame is needed again, or a new connection opens. The newest list replaces the last.
2. It sends nothing when a frame lands: the server knows what it wrote.
3. **`again`**: a frame the page received in this connection and needs once more (let go from memory and wanted back, or its decode failed) is named in `again`, in one message only.
   Without it the server cannot tell such a frame from one still on its way when the list left.

Which frames, and their order, are one thing and travel together. Either can change alone: with a whole series inside the window, every step changes the order and not the frames; at a slow scroll the
frames change at the far end and the rest keep their order. One message covers both, so neither needs its own rule.

## 4 · The server

It keeps the newest list, one bit a frame (*written in this connection*), and one counter. It repeats:

1. **A message arrived?** The new list replaces the old; `again` clears those frames' bits. Nothing is written because of a message (rule 2 alone decides that).
2. **Is the buffer under L?** If not, wait.
3. **Write** the first frame of the list whose bit is clear, whole, and set its bit.

**Priority: first written, first sent (decided).** Each frame's stream ranks one below the one before it, whichever list it came from. The last frame of an old list ends, then the new list's first
begins. No bands by list, no rank changed afterwards. It is what the fill does today (`link.rs` `fill_priority`, **read**).

What happens to a frame when a newer list arrives:

| the frame is | and the new list has it | and the new list does not have it |
| --- | --- | --- |
| **not written** | it waits at its new place | it is never sent: the server forgets it |
| **written, not all sent** | it finishes; it is not written again | it finishes (**decided**) |
| **received by the page** | only if named in `again`: it is written again | nothing to do |

**Why L counts the whole buffer (decided, simpler than draft 1).** Draft 1 counted only the frames *ahead in the list*, because it let ranks change, so some waiting bytes would not have been ahead. With
first written, first sent, every waiting byte is ahead. One number says it all.

**How small L can be (theory).** Large enough to cover the time between "under L" and the next frame being in the buffer: the link's rate × that time. At 100 Mbit/s and 5 ms it is 63 KB (**derived**). It does not
grow with the round trip: bytes sent and awaiting their acknowledgement are not in it. The next frame may be read from disk into memory ahead of time, not written, which keeps that time short.

**What finishing costs (derived).** A frame is written whole, so at a jump up to one frame plus L is ahead: with L small, half a frame on average.

| a frame of 1.64 MB | today, up to 10 MB written ahead | this design, at most | on average |
| --- | --- | --- | --- |
| 20 Mbit/s | 4.0 s | 0.66 s | 0.33 s |
| 100 Mbit/s | 0.80 s | 0.13 s | 0.07 s |

What the network itself has queued comes on top, in both; that is the controller's.

## 5 · The gestures

| gesture | what happens |
| --- | --- |
| opening, slow scroll, playback the link keeps up with | the list grows at its far end; frames arrive in order: 15, 16, 17 … |
| fast scroll, flick | frames passed and now **outside** the window, not written: never sent. Passed but still **inside**: sent later, at their new place, behind those ahead of the reader (**decided**). Written: they finish |
| jump | the buffer finishes, then the frame jumped to, then its neighbours |
| turning back | frames the page holds are not in the list: it already has them. The missing ones are ordered from the reader in the new direction. Written ones finish where they are |
| everything held, or another series | the list is empty; the buffer finishes and the server waits |

## 6 · The window's size, D

* **Today (read,** `client/view/controller.js`**):** D = 256 MiB ÷ the bytes of one decoded frame, the same on every device; 15 for `dbts_b1`. When the reader moves, about 3 frames ahead for each one behind: at D = 15, the reader's
  own, 10 ahead, 4 behind. At rest, both sides alike.
* **The list's length follows from D:** D less the frames already received.
* **D should follow the device's free memory (the owner, 12-24 and 12-30).** An app can: every system reports it and warns (PR 820, a rule, nothing built). A web page cannot: no browser gives free
  memory or a warning; Chrome gives a coarse class of the device (`navigator.deviceMemory`), others nothing (PR 801). So D is one number given to the page by whoever knows: today's constant in a browser, the app's rule in an app.
  The list works with any D, and a change of D is one more list.
* **Open:** the *wider* and *whole series* settings keep compressed frames beyond the window. Proposed: the same list, longer, the window first.

## 7 · Where the build lost, and what this design does about it

Read 12-30 from every visit kept in `lab/want-message/rows/fixed-tip-gestures.jsonl` (`claude/list-under-cubic`, PR 1041). The build began one more frame at every message, ranked each new list above the
earlier ones, and used the congestion window as its limit. Causes are **derived** from the landing order; LIST-LOSSES-TRACED checks them.

| case, today → the build | what the rows show | here |
| --- | --- | --- |
| turning back, 40 and 150 ms links: 4 → 1 608 and 1 302 ms | nothing landed for 3.4 s, then 19 first; 15 never, 17 and 18 only after the turn. Today: 15, 16, 17 … and 17 was held. Each step put a farther frame ahead of the nearer one half sent | first written, first sent |
| a flick, deep buffer: 762 → 934 ms | six frames ahead of the stop's instead of five; one frame is 172 ms | a shallow buffer: one or two ahead |
| jumps, deep buffer: 577 → 689 ms | about one frame more ahead | the same, to check |
| a burst back, deep buffer: 282 → 319 ms | mixed: one stop 393 → 1 010, the next 644 → 25 | not explained |
| 7 % of bytes twice, deep buffer, small frames | the build guesses with a timer of one round trip whether a frame named again was in flight (`open_frames.rs`) | `again` (**theory**) |

## 8 · To investigate

1. **Finish, pause or cancel** a frame written and no longer wanted. *Finish* is the design. *Pause*: the new frame passes ahead of the rest, which goes later; nothing is lost. *Cancel*: the rest is never sent; what was sent, the disk
   read and the copy are lost if the reader returns. The most either can save is §4's table. LIST-FINISH-OR-CANCEL.
2. **L's size**, and whether a shallow buffer gives most of the gain. The same row, then a trial.
3. **The WebSocket**, whose buffer is TCP's: how the server reads it.

## 9 · How it is checked

* **A model first:** random runs of gestures against §4's loop and a pretend link with a clock. After every write: it was the first of the newest list (1), the link was not idle (2), no frame twice without `again` (3),
  at most L and one frame ahead (4). The build's faults go back in one at a time and each must be caught.
* **Then the trial** of `list-under-cubic.md`, under the deployed controller (`bbr-bound`), both arms with the fix for frames sent twice.
* **Adopted if** no gesture on any link is slower than today beyond the spread between rounds, and it is faster where today waits seconds.
