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

### Results (measured, 2026-12-26)

Rig at `09773e50f`, fixture and host as above, A4 and LR, 8 rounds interleaved, r150 SMALL, the rig under
`taskset -c 0-2`. Rows [`jump-begin.jsonl`](../../../lab/want-message/rows/jump-begin.jsonl), table by
`begin_line.py`. **0 of 16 visits voided.** The relay's client→server direction lost and overflowed 0 packets in every
visit. ms after the gesture, frame 599:

| arm | n | jump, median | message written | read by the server | begun, median (range) | the walk at the read | begun after the walk is let go |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A4 | 8 | 815 | 4 (3–6) | 79 (78–81) | 235 (155–895) | in a fill frame's open: 8 of 8 | 0–1 ms |
| LR | 8 | 806 | 4 (2–5) | 79 (77–80) | 179 (88–276) | in the bound's wait: 7 of 8; in an open: 1 | 0–1 ms (bound); 51 (the open) |

**Against the predictions: held**, each one. The page writes the message 2–6 ms after the gesture and the server reads
it one way later (77–81 ms): **neither the page nor the way up holds it**. Then the walk holds it:

* **A4 (today):** the walk is parked in a fill frame's `open_uni` every time the ask is read; quinn's open waits only for
  the peer's stream limit (**read**, quinn 0.11.11 `poll_open`), so the fill has opened every stream the page allows (the frame waiting is the
  103rd or so). The ask's frame is begun the ms that open returns: 76–815 ms after the read. That is the cost of a fill
  with no bound, which opens a stream per frame until the page's credit runs out; the page grants more as it finishes
  streams. The bound removes it (LR's walk never waited for credit at the read but once, 51 ms), so it has no repair of
  its own: it is what the list replaces.
* **LR (the list):** the walk is in the bound's wait, holding the want it has read until the *old* want's unsent bytes
  fall under cwnd: 9–197 ms after the read. **That is a defect of the lab's bound**, repaired in §3.

## 3 · The repair: a message ends the bound's wait

*The repair* (`server.rs` `steps`): a message arriving during the bound's wait goes to the planner at once, so the
frame it asks for is begun over the bound; only the sleep loops back to the bound. It removes the `continue` that sent
the message back to wait; it adds no flag. The bound exists so that a new want's head is not queued behind begun bytes:
holding the head itself, until the old want's bytes drain, defeated it. At most one frame a message is begun over the
bound. The test that said a want waits for the bound (`a_want_arriving_while_the_bound_holds_is_begun_at_once`) now
says its head is begun at once; with the `continue` restored it fails ("the new want's head waited for the bound").

*Predictions, pushed before the run* (theory, from §2): LR's head is begun ≤ 3 ms after the read in at least 7 of 8
visits at r150 (from 9–197 ms), so its begin falls by about §2's 100 ms median; once begun it is sent as before (ranked
first, nothing sent ahead of it). The jump's wait falls by about as much, inside an interval that loss recovery widens
(§2 of `list-small-jump.md`): not a test of the repair. r40: the begin is near one way already, no change. The steps
back and the fill do not move. *Refuted* if the head's begin is not within 3 ms of the read in at least 7 of 8 visits
at r150, or frames are sent ahead of it, or the steps back's median or the fill grow by more than 10 %. *Run:*
LR-before (the binary of `09773e50f`, the stamps without the repair) and LR (this tree) at r150, 8 rounds, and at r40,
6 rounds, interleaved, the rig under `taskset -c 0-2`; rows `jump-begin-repair.jsonl`.

### Results (measured, 2026-12-26)

Rig at `8456fe2c0` (the repair; LR-before the release binary of `09773e50f`), fixture and host as above, the rig under
`taskset -c 0-2`; r150 8 rounds, r40 6, LR-before and LR interleaved. Rows
[`jump-begin-repair.jsonl`](../../../lab/want-message/rows/jump-begin-repair.jsonl); `begin_line.py`,
`jump_line.py --ratio LR/LR-before`. **0 of 28 visits voided.** Medians, ms after the gesture, frame 599:

| link | arm | n | jump | read | begun (range) | sent once | read by the page | relay queue at the begin | sent ahead of it | steps back | every frame viewable, from the first picture |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| r150 | LR-before | 8 | 806 | 80 | 174 (130–456) | 187 | 802 | 247 kB (full in 8 of 8) | 0 | 4.0 | 10.0 s |
| r150 | **LR** | 8 | **269** | 79 | **79 (78–86)** | 96 | 264 | 213 kB | 0 | 4.0 | 10.0 s |
| r40 | LR-before | 6 | 154 | 25 | 38 (26–62) | 60 | 150 | 177 kB | 0 | 4.0 | 11.5 s |
| r40 | **LR** | 6 | **146** | 24 | 24 (22–25) | 48 | 142 | 189 kB | 0 | 4.0 | 11.5 s |

Ratios of medians (95 %, 20 000 resampled medians, seed 1): **r150 LR ÷ LR-before 0.334 (0.297–0.636)**; r40 0.945
(0.743–1.485).

**Against the predictions.** *Held:* the head is begun 0–1 ms after the read in 8 of 8 visits at r150 and 6 of 6 at r40 (LR-before 49–376 and 0–37),
nothing sent ahead of it; r40 does not move; the steps back's median does not move (the slowest step back at r150 is
279 ms against 125). *Not predicted:* the r150 jump falls by 537 ms, not about 100: from its last byte sent once to
its read, LR's head takes 98–626 ms (median 159) against 144–673 (median 520) for LR-before. LR-before's head is begun
when the bound lets go, which is when quinn has just filled cwnd, and the relay's queue was full at that begin in 8 of
8 visits; begun at the read, LR's met a full queue in 2 of 8 (**measured**). That the full queue is what costs the
loss recovery is **theory**, not shown by these rows. *Tripped as written:* "every frame viewable" counted from the
page's start grows 20 % at r40 (15.8 → 19.0 s), because 4 of 6 LR visits and 3 of 6 LR-before visits re-dialled their
opening (first picture 7.4–13.6 s; the list's loss 1, another row's, before any message); counted from the first
picture it is 11.5 s in both arms.

## Verdict, and its scope

**Where the begin waited** (measured, this container, headless Chromium, the userspace relay at 20 Mbit/s each way with
a 170-packet queue, no loss on the link, `bbr-bound`, 600 frames of 50 kB, r150 and r40, SMALL only): not on the page
(the message is written 2–6 ms after the gesture) and not on the way up (read one way later, no packet lost up): **the
walk held it**. Today (A4) it sits in a fill frame's stream open, waiting for the page's stream credit, which a fill
with no bound runs out of: up to 0.8 s. Under the list it sat in the bound's wait until the old want's bytes drained:
**a message now ends that wait** (r150 jump 0.81 → 0.27 s; r40 unchanged). A4's wait is removed by the bound itself,
which the list brings; it gets no repair of its own. *Not run:* B, BURST, JUMP on `dbts_b1`, the turn, `cubic-restart`;
a phone.

## For the owner, in plain words

When you jump far in a series, your request reached our server on time; the server then sat on it. Today's server
was waiting for your browser's permission to open one more stream, because it had already opened as many as the
browser allows for images you no longer needed. Our test server for the proposed design was waiting for its earlier
images to leave before it would look at your request at all. That second wait is fixed: the request now starts its
image at once, and on the slow test link the jump took about a quarter second instead of eight tenths. The first wait
goes away with the proposed design, which never opens that many streams.
