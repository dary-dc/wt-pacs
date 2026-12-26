# Where does a jump's begin wait?

*Decides:* the repair of the time from a gesture to the jumped frame's begin: at r150 (one way 75 ms) frame 599 is
begun 112–1 166 ms after the gesture under today's asks (A4), 80–699 under the list (LR), 87–350 under LR before the
rank's repair (**measured**, [`list-small-jump.md`](list-small-jump.md) §3's rows); at r40 24–45 (one way 20).
*Leads to:* the page's send late (the client's repair); the way up (the controller's or the relay's: said so, no repair
here); the server's read or its walk (repaired here). Written 2026-12-26 by LIST-JUMP-BEGIN-CAUSE on
`claude/list-jump-begin` (from `claude/list-small-jump` `336701659`). Labels: **read** (code at that commit),
**measured** (rows), **derived** (arithmetic on rows, shown), **theory**.

**Fixtures and limits.** As `list-small-jump.md`: one 4-core cloud container, headless Chromium, the TS client with
`?view=worker`, `series-server` with `lab-levers` under `--congestion bbr-bound`, one userspace relay a visit at
20 Mbit/s each way, 170-packet queue, no loss on the link; 600 frames of 50 000 B; cell SMALL (from 1 s after the first
picture, a jump to frame 599, then 15 steps back). No time here is a phone's.

## 1 · One line of time from the gesture to the begin, before any run

What each place does with the message (**read**):

* **The page.** The slider's input becomes an ask (A4) or a want (LR) written on the one control stream
  (`client/transport/ts/session.ts` `sendFod`); nothing on the page holds it but the worker's message hop.
* **The way up.** The relay's client→server direction carries the message and the page's acknowledgements: 0 packets
  lost or overflowed in every visit of §3's rows (**measured**, `relayTally`). Predicted: 75 ms.
* **The server's read.** A task of its own reads the control stream and hands each message to the walk's channel
  (`server.rs` `read_asks` → `forward`); it waits on nothing the walk does. Predicted: ≈ 0.
* **The walk** (`server.rs` `steps`) takes a message only between frames, and a frame's serve awaits its stream's open
  and its write into quinn (`link.rs` `Media::send`). Two waits hold it:
  * **A4: a fill frame's `open_uni`**, which waits for the page's stream credit (QUIC's `MAX_STREAMS`). The ask
    arrives while the walk is parked there and is begun the moment that open returns.
  * **LR: the bound** (`--begin-under-cwnd`, `begin_after`), which re-checks each 1 ms while the newest want's unsent
    bytes `U` reach cwnd. A message arriving meanwhile is pushed to the planner's hand, but the want is applied
    (`Ranks::new_want`, which makes it the newest) only in `plan.next`, after the wait: **the new want waits until the
    old want's `U` falls under cwnd**.

The rows already place both (**derived**, `lab/want-message/rows/small-jump-repair.jsonl`, r150, 12 visits an arm; ms
after the gesture). A4: in 12 of 12 visits the frame begun before 599 (frame 102 in 9, 137–145 in 3) was begun
62 ms to 1.15 s *before* its stream opened, and **599 is begun within 1 ms of that open's return** (110–1 164): the walk
sat in the open. In the 3 slow visits the open returned in the same ms as an acknowledged frame. LR: the frame begun
before 599 was written and opened 14–187 ms before the gesture or 31–71 after, and nothing else was begun until 599:
for 160–700 ms the walk begun nothing, the bound's wait being the only place it loops without a frame. At r40 the same
opens return 7–20 ms after the gesture, before the ask arrives, and LR's `U` is mostly under cwnd: the begin is the
one way and a few ms.

| term, r150 | A4 | LR |
| --- | --- | --- |
| page, the gesture to the message written | ≤ 5 | ≤ 5 |
| way up | 75 | 75 |
| server's read | ≈ 0 | ≈ 0 |
| the walk, arrival to the begin | the open's wait for stream credit: 0 to ≈ 1 000 | the old want's `U` ≥ cwnd: 0 to ≈ 600 |

*Predictions for the stamps* (theory): the message is written ≤ 5 ms after the gesture and read by the server
75–90 ms after it in at least 7 of 8 visits an arm; A4's walk is in an open asked before the read in at least 6 of 8,
and 599 is begun ≤ 2 ms after it returns; LR's walk is in the bound's wait at the read in at least 6 of 8, and 599 is
begun ≤ 2 ms after the first check that finds the old want's `U` under cwnd. *Refuted* if the read is later than
95 ms after the gesture in more than 2 of 8 (the page or the way up), or the walk is in neither wait at the read.

## 2 · Stamps, one cell, A4 and LR interleaved

*Protocol, pushed before the first counted run.* Debug lines, lab only: the server's read of each message
(`message read`, `server.rs` `read_asks`), the bound's wait as it begins and ends (`bound wait began`/`ended`,
`steps`); with the stamps that exist (`frame begun` before the stream's open, `frame opened` after it); on the page,
each write of under 4 KiB asked of a stream's writer, in every worker (`run.mjs` `UP`). The relay's drops as before
(`QUEUED=1`; the client→server direction's tally in `relayTally`). Arms A4 and LR in `lab/order.mjs`'s order; r150
SMALL; 8 rounds; the rig under `taskset -c 0-2`; rows `lab/want-message/rows/jump-begin.jsonl`, table by
`lab/want-message/begin_line.py`. A voided visit is reported, not counted. A pilot of one visit an arm (not counted)
checked that every stamp lands. *What decides:* §1's predictions and refutations, read on the 8 visits an arm.
