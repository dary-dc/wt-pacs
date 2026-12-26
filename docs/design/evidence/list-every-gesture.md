# The whole list at every gesture, naming only what is new, or the list less what is arriving: which, case by case, against what ships?

*Decides:* which of three want messages the list design sends, before it is adopted
([`list-with-a-bound.md`](list-with-a-bound.md)): **whole** (every frame wanted and not held, those arriving included),
**new only** (what no earlier message named) or **less arriving** (whole less the frames whose bytes have begun to land),
each against **what ships** (asks, four owed at most, and runs), on the bounded server and on the server as built (§2). Written 2026-12-26 on `claude/list-every-gesture` (from
`claude/list-bounded` `17ce2dda3`) by a session that wrote none of the page or server code read. The owner's claim, to be
checked rather than agreed with: naming only what is new fails a fast scroll and a short jump, since the reader who runs
from 10 to 19 waits on 11 to 18 while the newest message names 21 to 30.

Labels: **read** (code read, file named), **source** (quoted), **model** (a row of the model below: the order of frames on
the page's real code, no time measured), **derived** (arithmetic shown), **theory** (argued, not run). Nothing here is
timed and nothing here is product code.

## 1 · The rule in five lines

1. The page sends one list each time the frames it wants and does not hold change other than by a landing, at most one per
   step it shows; on a new session it sends it again whole.
2. The list is **whole**: every frame of the memory window wanted and not held, arriving ones included, in the want's order.
3. The server serves the newest list first, in its order; a frame it is writing that the list names is raised to that place.
4. A frame the newest list does not name is let go if none of it is written, else ranked last.
5. The server never writes a frame twice: it skips one it is writing or delivered less than a round trip ago.

Rules 3–5 are the bounded trial's server (`--rank-by-want`, `planner.rs` `walk_step`, `lab_levers.rs` `forget_delivered`;
**read**); rule 2 is the downloader's `wantOnWire: true` (`client/transport/downloader.js` `sendWant`; **read**).

## 2 · What runs

[`lab/ask-order/gestures.mjs`](../../../lab/ask-order/gestures.mjs) drives the page's **real** `Controller`
(`client/view/controller.js`: the want and its order) and its **real** downloader (`client/transport/downloader.js`: what goes
on the wire) through one gesture per process, over a fake session and a model server:

* **ships' asks on the bounded server** (column "ships"): the downloader as built (`askDepth` 4); the server serves asks in
  arrival order above the fill, an ask ends the fill (`planner.rs`), on §1's bounded server: 2 frames written, a better-ranked
  one overtaking a begun one part by part. These are `lab/ask-order/trace.mjs`'s ships rules at `805e20c4c` lines 24–28
  (**read**: "asks in arrival order above the fill, an ask ends the fill"), rewritten in `gestures.mjs` to send part by part,
  where `trace.mjs` delivers a frame whole; `trace.mjs` itself is not on this branch.
* **ships as built** (`built`, added 2026-12-26 by the review's B1): the same asks on the server the product runs. Its send
  window is quinn's 10 MB (`server/src/main.rs:119` `send_window: None`; `lab_levers.rs:39`, **read**: "quinn's own is
  10 MB"; a bound under the congestion window is a lab lever) and stream priority is set only under lab levers
  (`lab_levers.rs` `WantRanks`), so nothing written is overtaken: **5 frames written** at 0.25 Tf (10 MB over 2.15 MB, 4.65,
  rounded up: the fifth part written) and **no bound** at 4 Tf (a frame of 25 kB, a round trip's 100 kB at r40 over 4; 10 MB
  is 400 of them), sent in the order written (**derived**). *Theory, not modelled:* quinn's `send_fairness` (on by default,
  [`write-ahead.md`](../../transport/evidence/write-ahead.md) §1's table) shares the link round robin between streams of one
  priority instead of in order; the stop's frame, the newest written, then lands when the frames ahead of it have, as in
  order, and those ahead land later.
* **whole** and **less arriving**: the downloader's own `wantOnWire: true` and `"lessArriving"`; the server of §1.
* **new only**: the downloader's whole list with every frame already named and not yet landed taken out before it leaves
  (a frame that landed and is wanted again is new again: without that, a return to a place left is never served, a loss of
  the build and not of the message). The server cannot let go what a newer list does not name, since no list says a frame
  is no longer wanted: each frame keeps the rank of the list that named it, newest list first.

**Fixtures.** Series of 120 frames, memory window 24 frames, groups of 1, `askDepth` 4. A frame is 4 parts on the wire,
one part a unit; Tf, one frame's time on the wire, is 4 units. Round trip 0.25 Tf (a large frame: 2.15 MB at r150 is about
0.18 Tf, `list-with-a-bound.md` §1 point 2) or 4 Tf (a small frame on a slow round trip), split half each way. The server
holds at most **2 frames written** (begun, handed to QUIC), each sent part by part in rank order, so a frame can pause;
on the **WebSocket** what is written is sent in the order written. Lists and asks are JSON as the page writes them
(`{op:"want",order:[[a,b],…]}`).

**Limits.** No loss, no congestion control, no decode time, no cache, groups of 1, one series, one viewer, one window size;
the round trip is fixed. A wait is in Tf from the step that shows the frame to its last part landing. "Behind" counts the
frames that landed between the stop and its frame.

**Mutated.** `node lab/ask-order/gestures.mjs --check` pins six claims: (1) the whole list stops a fast run one frame
behind and ships four; (2) new only leaves the stop behind 20 or more frames; (3) less arriving leaves a paused frame last
and whole does not; (4) rule 4: whole lands at most 2 frames for nothing in run-to-19 and jumps-in-a-row (0.25 Tf);
(5) rule 3: whole lands none for nothing in a turn (0.25 Tf); (6) a list crossing a landing sends nothing twice. All hold
on the rule as written (rerun 2026-12-26 at `a36dbe84c`, node 22.24.0). `--mutant oldest-first` (the oldest list first)
fails 1, 2, 3, 5; `no-memory` (no memory of frames delivered) 5, 6; `finish-begun` (a begun frame never pauses) 3;
`no-raise` (rule 3 removed: a written frame keeps the rank it was written at) 5; `no-let-go` (rule 4 removed: the server
keeps every frame any list named) 4, 5. Raw rows, `--all`: [`rows-gestures.jsonl`](../../../lab/ask-order/rows-gestures.jsonl),
[`rows-gestures-finish-begun.jsonl`](../../../lab/ask-order/rows-gestures-finish-begun.jsonl),
[`rows-gestures-no-raise.jsonl`](../../../lab/ask-order/rows-gestures-no-raise.jsonl). Under `no-let-go` (rows not kept,
`--all --mutant no-let-go` regenerates them) whole's frames landed for nothing go 0 → 10 at run-to-19 (0.25), 3 → 13 (4 Tf),
2 → 27 in jumps-in-a-row, 1 → 13 at finger rate, 0 → 13 in a turn, and the server's memory 24 → 37 and 25 → 63: rule 4 is
what keeps both near zero (**model**).

## 3 · Every case

The wait at the gesture's stop, in Tf, at a round trip of **0.25 · 4** Tf (**model**). **Ships as built waits exactly as
ships on the bounded server** in all 46 configurations (`rows-gestures.jsonl`, `built` against `ships`), so one column holds
both; at 0.25 Tf it lands one frame more for nothing and one twice in steady-fast and finger-rate (5 against 4, 7 against 6).
Why (**theory**, from the code read): the page owes at most 4 asks and both servers serve them in arrival order, so no ask
overtakes an older one on either; the bounded server's overtaking acts only on a fill, and all four owed frames fit quinn's
window ([`write-ahead.md`](../../transport/evidence/write-ahead.md) §1: "All four owed frames (8.6 MB) fit quinn's 10 MB
window"). The floor, a frame not begun before the stop
with nothing ahead of it, is one round trip and one frame: 1.25 · 5; a frame begun before the stop can beat it. "Owed at
the end": frames of the last window not landed 30 to 50 Tf after the last step. Ships' 3 in steady-fast are still being
asked, four at a time: at a round trip of 4 Tf four owed asks carry 4 frames each round trip and frame, four fifths of the link
(**derived**), the depth the link-sized depth (PR 839) sets.

| case | stop | ships | whole | new only | less arriving | landed ahead of the stop (0.25): S/W/N/L | landed and no longer wanted (0.25): S/W/N/L | owed at the end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| opening | 10 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 | 0/0/0/0 | 0/0/0/0 | — |
| steady-slow | 50 | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 | 0/0/0/0 | 0/0/0/0 | — |
| steady-pace | 60 | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 | 0/0/0/0 | 0/0/0/0 | — |
| steady-fast | 70 | 4.75 · 5.5 | 1.5 · 5.25 | 12.75 · 16.5 | 1.25 · 5.25 | 4/1/12/1 | 4/1/9/1 | ships 3 |
| run-to-12 | 12 | 2 · 5.75 | 1 · 4.75 | 8 · 11.75 | 1 · 4.75 | 1/0/7/0 | 0/0/6/0 | — |
| run-to-15 | 15 | 4.25 · 7 | 1.25 · 5 | 16.25 · 20 | 1.75 · 5 | 4/1/16/1 | 1/0/9/0 | — |
| run-to-19 | 19 | 4.25 · 6 | 1.5 · 5.25 | 27.25 · 31 | 1.75 · 5.25 | 4/1/27/1 | 2/0/10/2 | — |
| run-to-23 | 23 | 4.25 · 6 | 1.5 · 5.25 | 36.25 · 40 | 2 · 5.25 | 4/1/36/1 | 4/1/14/2 | — |
| run-to-19-held | 19 | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 | 0/0/0/0 | 0/0/0/0 | — |
| short-jump-ahead | 18 | 4.25 · 7 | 1.25 · 5 | 20.25 · 24 | 1.25 · 5 | 4/1/20/1 | 0/0/7/0 | — |
| short-jump-back | 10 | 4.25 · 7 | 1.25 · 5 | 21.25 · 25 | 1.25 · 5 | 4/1/21/1 | 0/0/7/0 | — |
| turn | 38 | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 | 0/0/0/0 | 0/0/13/1 | — |
| far-jump | 90 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 | 0/0/0/0 | 0/0/0/0 | — |
| jumps-in-a-row | 70 | 4.25 · 6 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 | 4/1/1/1 | 5/2/31/2 | new only 4 |
| return | 10 | 1.25 · 7 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 | 0/0/0/0 | 0/0/5/0 | new only 3 |
| series-end | 119 | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 | 0/0/0/0 | 0/0/0/0 | — |
| burst-back | 70 | 0 · 3 | 0.25 · 4 | 0 · 3 | 22.25 · 4 | 0/0/0/22 | 0/0/13/0 | — |
| finger-rate | 80 | 4.75 · 5.5 | 1.5 · 5.25 | 14.75 · 18.5 | 1.5 · 5.25 | 4/1/14/1 | 6/1/17/5 | — |

On the **WebSocket** (nothing written is overtaken; **model**):

| case | ships | whole | new only | less arriving |
| --- | --- | --- | --- | --- |
| run-to-19 | 4.25 · 6 | 2.25 · 6 | 27.25 · 31 | 2.25 · 6 |
| short-jump-ahead | 4.25 · 7 | 2.25 · 6 | 20.25 · 24 | 2.25 · 6 |
| turn | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 |
| far-jump | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 | 1.25 · 5 |
| burst-back | 0 · 3 | 0 · 3 | 0 · 3 | 0 · 3 |

Three server rules for a begun frame (**model**, every row where one differs from the rule of §1): **raised** (§1 rule 3:
a written frame the newest list names takes its place in it, so it can pause), **not raised** (`--mutant no-raise`: it
keeps the rank it was written at; rule 4 unchanged) and **finished** (`--mutant finish-begun`: a begun frame is sent before
anything else).

| case | whole: raised → not raised → finished (0.25 · 4) | less arriving, the same | whole's frames for nothing, the same |
| --- | --- | --- | --- |
| steady-fast | 1.5 · 5.25 → 1.25 · 5 → 1.75 · 5.5 | 1.25 · 5.25 → 1.25 · 5 → 1.75 · 5.5 | 1 · 6 → 1 · 5 → 0 · 6 |
| run-to-15 | 1.25 · 5 → 1.25 · 5 → 1.25 · 5 | 1.75 · 5 → 1.75 · 5 → 1.25 · 5 | 0 · 0 → 0 · 0 → 0 · 0 |
| run-to-19 | 1.5 · 5.25 → 1.5 · 5.25 → 1.25 · 5 | 1.75 · 5.25 → 1.75 · 5.25 → 1.25 · 5 | 0 · 3 → 0 · 3 → 0 · 3 |
| run-to-23 | 1.5 · 5.25 → 1.5 · 5.25 → 1.25 · 5 | 2 · 5.25 → 2 · 5.25 → 1.25 · 5 | 1 · 5 → 1 · 5 → 0 · 4 |
| turn | 0 · 0 → 0 · 0 → 0 · 0 | 0 · 0 → 0 · 0 → 0 · 0 | 0 · 3 → 1 · 4 → 0 · 3 |
| burst-back | 0.25 · 4 → 0 · 3 → 0 · 3 | 22.25 · 4 → 22.25 · 3 → 0 · 3 | 0 · 0 → 0 · 0 → 0 · 0 |
| finger-rate | 1.5 · 5.25 → 1.5 · 5.25 → 1.75 · 5.5 | 1.5 · 5.25 → 1.5 · 5.25 → 1.75 · 5.5 | 1 · 9 → 1 · 9 → 0 · 8 |

Finished, less arriving equals whole on the wait, the longest wait, the frames for nothing and the frames owed at the end
in all 46 configurations of `rows-gestures-finish-begun.jsonl`; not raised, it does not (burst-back's 22.25 Tf stays).

The cases the model does not run (**theory**, from the code **read**):

| case | ships | whole | new only | less arriving |
| --- | --- | --- | --- | --- |
| far jump into held frames | 0: nothing is asked | 0: the list names nothing held | 0 | 0 |
| the cache holds part | the cache's frames are read, never asked (`serveWant`: `!cache?.has(i)`) | the same: the list names only what the network brings | the same | the same |
| the next series; a fill left half done | a new view, a new downloader and session (`client/view/view.js`) | the same: the old session's list goes with it | the same | the same |
| a frame refused or failed | the page fails it and leaves it out (`fail`) | the same; the next list leaves it out | the same | the same |
| a frame lost, reset or never landed | a dropped ask is never asked again (`ask-order.md` at `805e20c4c`, its finding 2) | named again by the next list, or at once through `notLanded` | never named again: no list names an owed frame twice | as whole: a reset after the head clears `arriving` and then calls `notLanded` (`frame-session.ts:246–248`), which empties the last list sent and sends again (`downloader.js:534`), so the frame is named in that list; a cut frame is failed for both (`failWaiter`) |
| a reconnect | owed asks re-asked on the new session | the list sent whole on the new session (`sendWant`: `wantSent.session !== session`) | must send whole too: the new server knows nothing, so new only becomes whole | as whole |
| groups with key frames | a frame needs its group's earlier frames (`groupNear`) | the list names the group in order | a group's earlier frames may sit under an older list, below the newest list's: the stall of run-to-19, inside a group | as whole |
| two viewers on one session | none: each view has its own downloader and session (`client/view/view.js`) | — | — | — |
| an old page, a new server | asks and runs stay in the server | the server keeps `frame` and `stream_frames` beside `want` | the same | the same |
| a new page, an old server | — | `want` is a lab lever (`planner.rs` `#[cfg(feature = "lab-levers")]`): the page must know the server takes it, else ask | the same | the same |

**What the server must remember** (**derived**, from §1; the model's most, every case, in brackets): ships, the asks in hand
and the fill's two ends (5). Whole and less arriving: the newest list (at most the window, 24), the frames written (2) and
those delivered within a round trip (1 to 5 here): at most 31 (29). New only: every frame named and not delivered, of every
list since the session began, with the list that named it (64); it grows with the gestures, not with the window.

## 4 · The frame left paused for 9.5 s: the message's, not the arm's

`063cf763a` saw it on r150 BURST: under less arriving, a frame paused by a burst's next want was never named again and
waited behind the walk. **Model:** burst-back reproduces it at a round trip of 0.25 Tf, 22.25 Tf behind 22 frames, under
less arriving only. It is a property of the message under any server that serves the newest list first: a frame that has
begun to land is, by the message's own definition, left out of every later list, so it ranks below everything a later list
names, whether "last" or kept at its old rank. Only a server that never pauses a begun frame avoids it (`--mutant
finish-begun`: 0 Tf; not raising it does not, `no-raise`: 22.25 Tf), and that is a different server rule. Whole names it, so it is raised (0.25 Tf). On the WebSocket it
cannot happen, since nothing pauses. The trial's LR already moved to the whole list at `063cf763a`.

## 5 · The message's own cost

**Bytes up, model** (RTT 0.25 Tf; lists or asks, bytes):

| case | ships | whole | new only | less arriving |
| --- | --- | --- | --- | --- |
| opening | 24, 590 B | 1, 171 B | 1, 171 B | 1, 171 B |
| steady-pace | 28, 760 B | 20, 796 B | 20, 796 B | 20, 796 B |
| run-to-19 | 29, 723 B | 10, 1114 B | 9, 419 B | 10, 1036 B |
| far-jump | 48, 1193 B | 2, 384 B | 2, 384 B | 2, 384 B |
| finger-rate | 56, 1415 B | 40, 3320 B | 40, 1416 B | 40, 2952 B |

A whole list of a 24-frame window is 80–170 B (**model**); it is sent at most once a step and only while a step changes what
is owed, so a scroll inside held frames sends the one or two frames it uncovers (steady: 40 B a list).

**At a finger's rate** (**derived**): a step is at most one painted frame, so at most 60 lists a second on a 60 Hz screen,
120 on a 120 Hz one. At 110 B a list and about 50 B of IP, UDP and QUIC header and tag a packet (**theory**: 20 + 8 + about 20
for a short header and its 16 B tag), 60 × 160 B = 9.6 KB/s, 77 kbit/s; 154 kbit/s at 120 Hz. For scale, the acknowledgements
of the frames coming down: RFC 9000 §13.2.2, **source**: "A receiver SHOULD send an ACK frame after receiving at least two
ack-eliciting packets." At 20 Mbit/s down in 1 200 B packets, about 1 040 ACK packets a second, about 50 KB/s up
(**derived**, 50 B each): the list at 60 Hz is a fifth of what the link already carries up. That downstream cannot ride an
upstream of 256 kbit/s: its ACKs alone are about 416 kbit/s. ACKs are about 2 % of the downstream (50 B per two 1 200 B
packets, **derived**), so 256 kbit/s up carries at most about 12 Mbit/s down with nothing else on it. On a 256 kbit/s
upstream beside 4 Mbit/s down (**derived**): ACKs about 83 kbit/s (32 %), the list at 60 Hz 77 kbit/s (30 %), together
62 %; at 120 Hz the list is 154 kbit/s and together 93 %.

**A larger window** (**derived** from `lab/want-message/forms.mjs`'s table): with 512 frames wanted and none held, a list in
exact order is about 2 KB, two packets; 60 a second is 125 KB/s, 1 Mbit/s up. The list is that long only while much is owed
(an opening, a jump); once the window is held it names what a step uncovers.

**Work at each end** (**theory**): the page already computes the want's order at every step (`wantOrder`); the list adds a
filter and `ranges`, O(window). The server re-ranks at most the window and checks two sets, O(window log window) a list,
against writing a frame of 50 kB to 2 MB.

## 6 · Where it loses to what ships

The whole list waits no longer than ships in every case modelled but burst-back (**model**, §3), against ships on the
bounded server and as built alike, since the two wait the same in every configuration (§3; *corrected 2026-12-26*: this
said "every case modelled but one", and gave only the long round trip):

1. **burst-back: 0.25 against 0 Tf at a round trip of 0.25, 4 against 3 at 4 Tf.** The list obeys each newer list as it
   arrives, a round trip late: frame 70, begun, is moved by each newer list to its place there, behind 71 and 72, which the
   reader had already left. Ships asks 70 first and serves in order. Two repairs tie ships at both round trips (§3's third table):
   * **not raised** (`no-raise`): a begun frame keeps the rank it was written at. It also gains a quarter frame in
     steady-fast (1.5 → 1.25 at 0.25; 5.25 → 5 at 4) and moves no run; it lands one frame more for nothing in a turn (0 → 1;
     3 → 4). It **removes code**: the lab server's `Ranks::raise`, `WantRanks::step` and their two calls (`lab_levers.rs`
     `new_want`, `planner.rs:191`; **read**).
   * **finished** (`finish-begun`): a begun frame is sent before anything else. It gains a quarter frame in the runs
     (run-to-19 1.5 → 1.25; 5.25 → 5), loses as much in steady-fast and finger-rate (1.5 → 1.75; 5.25 → 5.5), lands fewer
     for nothing, and is the one that removes §4's stall for less arriving. It **adds code** (**theory**): the server
     must know a stream has begun to send, which it reads today only as `unsent()`, and lift it above every want.

   With either, the whole list waits no longer than ships in all 46 configurations (`rows-gestures-no-raise.jsonl`,
   `rows-gestures-finish-begun.jsonl`). Whether a begun frame may pause is the owner's question (`write-ahead.md`); a run
   settles which (§7, cell 3).
2. **The WebSocket at a round trip of 4 Tf: ties, not wins** (run-to-19 6 against 6; short jumps 6 against 7). What is
   written cannot be overtaken, so the bound on what is written, not the message, sets the wait. **Accept.**
3. **The message's bytes at a finger's rate on a thin upstream** (§5), and a long list while a large window fills. Ships
   sends 25 B an ask, at most one per landing. Smallest repair, if a run shows the cost: send a list at most once every
   50 ms and always the last one at the stop (at most 50 ms on the stop's list). Until a run: **accept.**

New only loses to ships in every gesture that moves faster than the link fills the window: steady-fast 12.75 against 4.75,
run-to-19 27.25 against 4.25, the short jumps 20 against 4.25 (**model**, 0.25), and it leaves frames owed behind older lists' frames no
longer wanted, which it will not name again (jumps-in-a-row: 4 owed, 31 frames landed for nothing; return: 3). **The owner's claim holds**, with one correction of detail: the stop waits behind
the frames the newest messages named (24 to 36 here, the window's front edge as it moved), then behind the older lists'
frames 12 to 18 on their way down; under a server that served the oldest message first instead, it would wait on 11 to 18.
Either way it is the message, not the server's order: no list after the first says that 19 matters most. No repair keeps it
"new only": the repair is the whole list.

Less arriving ties whole but in burst-back (22.25 against 0.25 at 0.25), and that loss is §4's: it stays when a begun
frame is not raised (22.25) and goes when it is finished (0).

## 7 · The cells a run must settle

Each with its prediction (**theory**, from §3 to §6), for the gestures' trial on `lab/want-message/`'s rig:

1. **A normal scroll inside held frames, whole against ships** (the owner's question: does the whole list cost anything
   there?). Prediction: a tie within 5 % on the stop's wait and on bytes down; bytes up below ships' (§5: 20 lists, 796 B,
   against 28 asks, 760 B, at pace). Refuted by whole over 1.05 × ships on the wait.
2. **The fast scroll that stops inside the window (10 to 19) and the short jump, r40 and r150**: whole against new only
   against ships. Prediction: new only over 3 × whole's wait; whole at RTT + Tf + at most one begun frame; ships at RTT + Tf +
   the owed asks' frames (up to 3 Tf more), the same on the bounded server and on the server as built (§3). Refuted by new
   only within 1.5 × whole, or by ships as built over 1.10 × ships on the bounded server at the stop.
3. **burst-back and a burst on r150: raised, not raised, finished.** Prediction: not raised and finished each tie or beat
   raised on the stop's wait (within 0.25 Tf on scrolls, a frame's time better on a burst at a long round trip); only
   finished removes a wait over 3 Tf on a frame begun under less arriving. Refuted by either over 1.10 × raised on a
   scroll's stop. If the two repairs tie, not raised is the one with less code.
4. **The thin upstream** (256 kbit/s up): bytes and packets up a second during a flick at 60 Hz, and the stop's wait,
   whole against ships. Prediction: under 80 kbit/s up for a 24-frame window and no change in the stop's wait over 5 %;
   refuted by a wait over 1.10 × the same flick on a full upstream.
5. **The WebSocket path once, for behaviour**: whole and ships tie at a long round trip, whole ahead at a short one.

## 8 · Verdict, its scope

On the page's real controller and downloader, the model's server and §2's fixtures: the **whole list** waits at or within
a quarter frame of the floor in every gesture but one, never longer than what ships (on the bounded server or as built)
but in burst-back, by a quarter frame at a short round trip and a frame at a long one, which either repair of §6 removes.
**New only** fails every fast gesture and leaves frames owed forever: **rejected**. **Less arriving** turns on the server's
rule for a begun frame (*corrected 2026-12-26*: this rejected it outright):
* if a begun frame may pause (raised, or not raised): **rejected**, since it loses by the whole walk (22.25 Tf), as the
  trial's LR already is; *corrected 2026-12-26 by the run (§11):* on the rig's server, which raises a begun frame and resets
  one unwanted, less arriving tied the whole list in every cell but r40's turn and never stalled past 2.4 s; the rejection holds in the model only;
* if a begun frame is finished: it **ties whole** on every modelled wait, and the choice is made on what the model does
  not separate. A frame lost while arriving does not: a reset clears `arriving` before `notLanded` sends the list again, so
  both name it at once (§3, **read**). Bytes favour less arriving, about 9 % fewer up (finger-rate 2 968 against 3 256 B; run-to-19
  1 018 against 1 114; 0.25 Tf, **model**); code favours whole, one filter fewer on the page and nothing the server must
  infer from a frame's absence. *Recommended:* whole, since 9 % of the list's bytes is under 3 % of a 256 kbit/s upstream (§5).

*Scope:* order only, no time on any link, no loss, no decode, one window of 24 frames, groups of 1; the server as built is
modelled as in order (quinn's round robin is theory, §2); §5's bytes are derived, not measured.

## 9 · For the owner

Three ways for the page to tell the server what it wants were checked against every gesture, on the page's own code with a
model of the server and of the round trip; nothing was timed. Sending **the whole list every time** works: when you stop,
the frame under your finger is the first thing the server sends, at one round trip and one frame's time, or a quarter frame
more. Sending **only what is new** fails exactly as you said: the newest messages name the far edge of the window, so the
frame you stopped on waits behind it, 7 to 36 frames in these runs; and a frame it named once and lost is never named again.
Sending **the list less what is arriving** works until a frame half-sent is paused; then it is never named again and waits
behind everything, the 9.5 s seen in the trial. If the server always finishes a frame it has begun, that cannot happen and
it ties the whole list, sending about 9 % fewer bytes up; the whole list is still the simpler one. "What ships" was checked twice,
on the trial's better server and on the server the product runs, and waits the same on both. The whole list loses to it in
one place: a short burst, by a quarter frame on a fast round trip and a frame on a slow one, because the server moves a
frame it has begun behind newer asks the reader has already left. Two fixes tie: leave a begun frame where it was (it takes
code out of the server) or always finish it (it also rescues the list less what is arriving); whether a begun frame may
pause is your open question. Its cost is upstream: about 80 kbit/s while a finger flicks at 60 Hz; on a thin upstream of
256 kbit/s that is close to a third, beside the acknowledgements' own third; only a large window during a fill makes it big.
The run should check the normal scroll, the 10-to-19 stop, the burst under the three rules, and a thin upstream.

The reader opens at 10 and, two frames' time later, runs to 19 in a quarter frame a step (**model**, RTT 0.25 Tf, window 24):

```
ships         asks 4 nearest not asked:  …13, 15  (owed when the reader is at 19)   then 19 is asked
              lands 15 … 19:  the stop waits 4.25 Tf behind 12 8 13 15
whole         at 19:  19 20 18 21 22 23 17 24 25 26 16 …   (the list names every frame owed)
              lands 16 (begun) then 19:  1.5 Tf
new only      at 11…19:  24 25 26 27 28 29 · 30 · 31 · 32 · 33 · 34 · 35 · 36   (19 was named at 10, under the first list)
              lands 32 36 35 34 33 31 30 24 25 … 29, then 12 … 18 of the first list, then 19:  27.25 Tf
less arriving at 19:  19 20 18 21 22 23 24 25 26 16 …   (17, arriving, left out)
              lands 17 (begun) then 19:  1.75 Tf
```

## 10 · The gestures' trial (pre-registered 2026-12-26, before any counted row)

*Decides:* whether §8's verdict (the whole list; new only rejected; less arriving only if a begun frame is finished)
holds on the product's viewer and transport, and whether the whole list costs anything at a normal scroll. Outcomes:
(a) §7's predictions hold: the list design sends the **whole** list; (b) whole is refuted on a cell: that cell names what
the design must change before the list is adopted; (c) new only or less arriving beats whole at a stop: §8 is retracted
in place and the run's winner goes to the proposal. Written by the session that runs it; the rig and the arms were
built by others but for new only's page key and the cells below.

**Rig.** `lab/want-message/run.mjs` (from `claude/list-bounded` `c140423ad`, every arm loading the lab levers), headless
Chromium, the TS client, one 4-core cloud container, the userspace relay at 20 Mbit/s each way, no loss, links r40 and r150
(round trips 40 and 150 ms). Fixture `dbts_b1`: 50 padded frames of 2.08–2.20 MB, Tf about 0.86 s at 20 Mbit/s, so the
round trip is 0.05 Tf (r40) and 0.17 Tf (r150): §7's short round trip at two values; the 4 Tf case needs small frames and
is not run (it is §2's model only). Every gesture starts 3 s after the opening fill, frames 0–14 held (the uncounted pilot, `rows/gestures-pilot.jsonl`, 9 visits).

**Arms** (page key; server):
* **S**, what ships as built: today's asks at depth 4; the server with no lever.
* **A4**, the same asks on `bbr-bound` (the bounded trial's arm): §7 cell 2's "ships on the bounded server".
* **W**, whole (`wantOnWire: true`); **LA**, less arriving (`"lessArriving"`); **N**, new only (`"newOnly"`, built here:
  a list names only what no earlier list of the session named and has not landed, and a want with nothing new sends
  none; `downloader.test.mjs`, mutated twice; a third mutant, a landed frame left named, survived it until a test
  was added 2026-12-26: a landed frame wanted again is named again). All three on the bounded trial's LR server: `--want-skips-open --congestion
  bbr-bound --begin-under-cwnd --rank-by-want --reset-unwanted` (§1's rules 3–5 and the bounded trial's best order).
  **N's limit, named:** that server replaces its walk with each newer list (`planner.rs`, a want replaces the last walk),
  so a frame named only by an older list is never served; §2's model kept every list's frames. N here is new only on a
  server that keeps none, run for behaviour; that its numbers bound the model's new only from above is **theory**, not
  measured.

**Cells** (`run.mjs` `CELLS`; a step of 215 ms is a quarter of Tf):
* **NORMAL**: 0 to 12 a step at a time, each waited for, then 100 ms: a normal scroll inside held frames (§7 cell 1).
* **RUN**: 0 to 24 at 215 ms a step, the stop's wait at 24 (§7 cell 2, §3's run-to-19 at its pace).
* **FLICK**: 0 to 24 at 16 ms a step, 60 Hz (§7 cells 2 and 4).
* **JUMPS**: 30, then a short jump back to 25, then forward to 35, each waited for (§7 cell 2's short jumps).
* **TURN**: 0 to 24 at 215 ms, the wait at 24, then back down at 215 ms; the stop's wait at 18. *Corrected 2026-12-26:*
  written "down to 17", run as `up(17, 23).reverse()`, which ends at 18 (the rows' `gestures`).

**Sets**, each interleaved by `lab/order.mjs` (seeded by round), every set's rows pushed as they land:
1. `ARMS=S,A4,W,LA,N CELLS=RUN,FLICK,JUMPS LINKS=r40,r150 RUNS=4 STEP_MS=15000` → `rows/gestures.jsonl`.
2. `ARMS=S,W,LA CELLS=NORMAL,TURN LINKS=r40,r150 RUNS=4` → `rows/gestures-normal.jsonl`.
3. `ARMS=S,W CELLS=FLICK LINKS=r40,r40-thin RUNS=4` → `rows/gestures-thin.jsonl`; `r40-thin` is r40 with 256 kbit/s up.
4. *Withdrawn before any counted row, 2026-12-26:* the WebSocket set. The rig's page on `client=ws` with the server under
   `--websocket` and the relay on TCP reached no session in a 60 s pilot; the cause was not found in the row, and the rig
   keeps no WebSocket mode. Owed (§11).

**Measures.** The stop's wait (the last step's, from its input to its frame shown; for JUMPS each step); bytes up (the
page's messages, `telemetry.sent`); on the thin link also the relay's client→server tally; **frames for nothing**: frames
whose last byte landed after the gestures began, never shown, between the gesture's first and last positions (passed
over), with their bytes; frames twice (the server's `frames_twice`). Medians by arm, link and cell; a VOID visit (the
relay's lateness rule) is kept and reported, not counted; a step not shown in `STEP_MS` is reported as a miss at that cap.

**Predictions and what refutes them** (§7, mapped):
1. NORMAL: W ties S within 5 % on the stop's wait (or within 17 ms, one display frame, as the waits are a few ms) and
   on bytes down; W's bytes up below S's. *Refuted* by W over 1.05 × S and more than 17 ms over it.
2. RUN, FLICK, JUMPS: N over 3 × W's stop wait; W at most RTT + 2 Tf (one begun frame ahead: 1.8 s at r40, 1.9 s at r150);
   S up to 3 Tf over W. *Refuted* by N within 1.5 × W, or by S over 1.10 × A4 at the stop.
3. Less arriving on a server that pauses a begun frame (this one): LA at least W's wait in every cell, and over W + 3 Tf
   in some visit of RUN, FLICK or TURN (§4). *Refuted* by LA under 0.90 × W on any cell's median, or by no LA visit over
   W's median + 3 Tf.
4. Thin upstream: W's page bytes up during FLICK under 80 kbit/s; W's stop wait on r40-thin not over 1.10 × W on r40.
5. WebSocket: withdrawn with set 4.

**Set 5, TURN-CLOCK** (pre-registered 2026-12-26 by the fix of the review's B1, before its first counted row; the rig,
the arms and sets 1–3 are as above). TURN waits at 24 before it turns, so each arm turns at its own time: S, waiting
2.6–2.8 s longer at 24, has that long to land 15–18 (§11). TURN-CLOCK turns on the clock: one gesture 0 → 24 → 17 at 215 ms
a step, no wait at 24, the stop's wait at 17, so every arm inputs 17 at the same moment (about 6.5 s after the first input).
`ARMS=S,W,LA CELLS=TURN-CLOCK LINKS=r40,r150 RUNS=4` → `rows/gestures-turn-clock.jsonl`, interleaved by `lab/order.mjs`
(3 arms, period 6: 4 rounds are not balanced by position). Measures: the stop's wait at 17, the time from the first input to
17 shown, and the time 17 was input (the same moment if the cell does what it says).
*Decides:* whether a reader who turns back at the same moment waits longer under the list. Outcomes: (i) **the list loses
the turn**: W's median wait at 17 over S's by more than one step (215 ms) and over 1.10 × S on a link; LIST-PROPOSAL leads
with it and §6's repairs are owed; (ii) **no loss**: W within that, or below; §11's turn loss is retracted in place and the
proposal does not lead with it. LA is reported beside W, not decided on.
*Prediction* (theory, §11's): the list ranks frames ahead of the reader before those behind, so W and LA land 17 after S:
outcome (i) on r150 at least. *Refuted* by outcome (ii) on both links.

**Not run here, named.** §7 cell 3 (a begun frame raised, not raised, finished): the server has no lever to keep a begun
frame's rank or to finish it, and building two is a server change of its own (appended as its own row). The 4 Tf round
trip. Anything on a phone: every number here is a cloud container's, between arms interleaved on it, and no wait is a
reader's on a phone.

## 11 · Results (2026-12-26), the verdict, its scope

Run as §10 pre-registered (`9920ce10d`, amended `ab5992449` before any counted row), on `claude/list-every-gesture`.
Rows: [`gestures.jsonl`](../../../lab/want-message/rows/gestures.jsonl) (set 1, 120 visits),
[`gestures-normal.jsonl`](../../../lab/want-message/rows/gestures-normal.jsonl) (set 2, 48),
[`gestures-thin.jsonl`](../../../lab/want-message/rows/gestures-thin.jsonl) (set 3, 16),
[`gestures-turn-clock.jsonl`](../../../lab/want-message/rows/gestures-turn-clock.jsonl) (set 5, 24, pre-registered at
`66e5d7120`; its 2-visit pilot was not kept); the uncounted pilot,
[`gestures-pilot.jsonl`](../../../lab/want-message/rows/gestures-pilot.jsonl). `python3 lab/want-message/gestures.py <rows> --steps`
gives every number below. No visit VOID, none failed, no step missed its cap. **Measured**, ms, median of 4 visits.

**Fixtures and limits.** One 4-core cloud container, headless Chromium, the TS client, the userspace relay at 20 Mbit/s
each way, no loss; `dbts_b1`'s 50 padded frames, 2.08–2.20 MB, Tf about 0.86 s; links r40 and r150; one viewer. Nothing
here is a phone's time, and the container is not shown to saturate: the relay's lateness rule passed every visit. 4
visits a cell: a ratio near 1 is a tie, not a win, and 4 rounds of a Williams order (period 10 for 5 arms, 6 for 3) are
not balanced by position. The server's `session written` tally is not used: 4 of N's 40 rows in set 1 hold two sessions'
tallies, two of them identical (8 frames, 17 010 257 B, rounds 2 and 3), which points at the rig reading a stale log line
(the relay is per visit, so a left session carries no bytes into the next); frames twice are counted from the page's
landings. *Corrected 2026-12-26:* first written as W's rows and as a session ending inside the next visit.

| link, cell (the stop) | S (as built) | A4 (bound) | W whole | LA less arriving | N new only |
| --- | ---: | ---: | ---: | ---: | ---: |
| r40 RUN | 4 027 | 4 025 | **1 427** | 1 796 | 6 050 |
| r150 RUN | 3 955 | 4 234 | **1 784** | 1 889 | 7 970 |
| r40 FLICK | 4 242 | 4 244 | 1 395 | **1 363** | 5 677 |
| r150 FLICK | 6 091 | 4 464 | 1 990 | **1 802** | 7 254 |
| r40 JUMPS, back to 25 | 4 213 | 4 409 | 1 677 | **1 543** | 9 476 |
| r40 JUMPS, on to 35 | 4 345 | 4 346 | 1 774 | 1 607 | **1 551** |
| r150 JUMPS, back to 25 | 3 629 | 4 343 | 1 676 | **1 316** | 11 015 |
| r150 JUMPS, on to 35 | 3 994 | 4 344 | **1 481** | 1 683 | 1 881 |
| r40 NORMAL (each step) | 4.5 | – | 4.5 | 4.0 | – |
| r150 NORMAL | 4.0 | – | 4.0 | 4.5 | – |
| r40 TURN, at 18 (each arm turns at its own time) | 4.5 | – | 4.0 | 1 118 | – |
| r150 TURN, at 18 (each arm turns at its own time) | 4.0 | – | 1 312 | 948 | – |

Frames landed for nothing (passed over, never shown), median: S and A4 4–8 a cell in set 1 (8.7–17.5 MB: JUMPS 8, RUN 5–6,
FLICK 4), S 1–3 in TURN; W 0–2 (at most 4.4 MB); LA 0–1; N 0–6. Frames twice: none in any list arm; S 1–2 in TURN. Bytes up, the page's
messages: NORMAL W 280 against S 148–204; FLICK W 1 132 against 370; JUMPS 369 against 592.

**Each prediction.**
1. NORMAL: W ties S on the wait (4.0–4.5 ms each, frames held) and on bytes down (none passed over). **Holds.** Its side
   claim, W's bytes up below S's, is **refuted**: W sends 280 B against 148–204 (S asks nothing for held frames).
2. N over 3 × W: RUN 4.24, 4.47; FLICK 4.07, 3.65; the jump back 5.65, 6.57. **Refuted on the forward short jump**: N 0.87 ×
   W (r40) and 1.27 × (r150), within 1.5 ×, since 35 is a frame no list had named, so it is new and goes first. W within
   RTT + 2 Tf (1.8, 1.9 s): holds in every cell but r150 FLICK (1 990 ms, 90 ms over). S ÷ A4 at the stop: 0.84–1.00 in
   every cell but **r150 FLICK, 1.36: refuted** there (the product as built waits 1.6 s longer than its asks on the
   bounded server). S over W by up to 3 Tf (2.6 s): 2.6–2.8 s at r40, 4.1 s at r150 FLICK.
3. LA at least W, a stall over W + 3 Tf somewhere: **refuted**. No LA visit of 40 waited over 2.4 s, so none over W + 3 Tf;
   LA's medians are 0.72–1.26 × W's, under 0.90 × on r150 TURN (0.72) and the r150 jump back (0.79), but on r40 TURN, where
   2 of 4 LA visits waited 2.2 s for 18 and W none (median 1 118 against 4 ms). The 9.5 s pause §4 explains did not recur
   on this server (it raises a begun frame and resets an unwanted one); with 4 visits a cell, LA and W tie but at r40's turn.
4. Thin upstream (256 kbit/s up): W's FLICK stop 1 455 against 1 442 ms on r40 (1.01 ×). **Holds.** The page's 1 132 B
   over the 384 ms flick is at most 24 kbit/s (**derived**: every byte inside the flick), under 80. The relay's client→server
   tally on r40-thin (§10's measure, first left out): S overflowed the 256 kbit/s upstream queue in 3 of 4 visits (233–259
   packets of 6 744–7 475 sent), W in none (3 528–4 422 sent); S's stop 4 600 ms against 4 394 on r40 (1.05 ×). What S sends
   up there is not the page's messages (370 B) but the transport's own; that they are the acknowledgements of a heavier
   download (32 400 packets down against W's 27 300) is theory, not shown.
5. Withdrawn (§10).

**The turn, both stops** (*corrected 2026-12-26*, the review's B1). First written as "found, not predicted: on r150 TURN
both lists lose to what ships, 1.3 s and 0.9 s against 4 ms", with a theory (the list ranks the frames ahead before those
behind). That compared the second stop only, and TURN turns only once 24 is shown, so each arm turns at its own time:
S waits 2.6–2.8 s longer at 24, and lands 15–18 meanwhile. **Measured**, the same rows, median of 4, ms:

| link | arm | wait at 24 | wait at 18 | first input to 18 shown |
| --- | --- | ---: | ---: | ---: |
| r40 | S | 4 028 | 4.5 | 10 169 |
| r40 | W | 1 345 | 4.0 | **7 487** |
| r40 | LA | 1 538 | 1 118 | 8 592 |
| r150 | S | 4 575 | 4.0 | 10 717 |
| r150 | W | 1 763 | 1 312 | **9 281** |
| r150 | LA | 1 309 | 948 | 8 735 |

From the gesture's first input, both lists show 18 sooner than what ships, on both links, and 24 sooner at the first stop:
these rows show no turn a list loses. Whether a reader who turns back **at the same moment** waits longer under the list
is set 5's question.

**The turn on the clock** (set 5, TURN-CLOCK). Every arm input 17 at 6 464–6 467 ms after the first input, so the cell
turns every arm at the same moment. **Measured**, median of 4, ms (each visit):

| link | S (as built) | W whole | LA less arriving |
| --- | ---: | ---: | ---: |
| r40, wait at 17 | 5.0 (5, 4, 5, 5) | 4.5 (5, 4, 4, 5) | 414 (4, 5, 927, 822) |
| r150, wait at 17 | 4.0 (4, 4, 4, 5) | 4.0 (5, 4, 4, 4) | 1 558 (1 228, 1 312, 1 874, 1 804) |

Frames passed over for nothing: S 2 (r40) and 4 (r150), W 1, LA 1–1.5. Outcome **(ii), no loss**: W ties S at 17 on both
links, every visit within 1 ms. The prediction (the list ranks the frames ahead before those behind, so 17 lands later
under it) is **refuted** for the whole list on both links. **Less arriving loses the turn**: on r150 in all 4 visits
(1.2–1.9 s), on r40 in 2 of 4 (0.8–0.9 s); why is not shown (theory: a frame begun before the turn is left out of its
list as arriving, and the server ranks it below the frames named). No fix is owed: less arriving is not the form
proposed, and this is one more reason against it (§8's choice between the two).

**Verdict, its scope.** Outcome (a), the whole list's bound missed by 90 ms at r150 FLICK only, and, for less
arriving, (c). *Corrected 2026-12-26:* first written as (b), on the turn. On the rig's links, frames and server: the **whole list**
waits 2.2–3.1 × less than what ships at a run's, a flick's and a short jump's stop, lands 0–2 frames for nothing where
ships lands 4–8, ties a normal scroll and a turn taken at the same moment (set 5), and costs nothing measurable on a 256 kbit/s upstream.
*Corrected 2026-12-26 (the review's B1):* first written as "it loses one cell, the turn on r150, by about 1.3 s, which the
design must answer before the list is adopted"; that was TURN's second stop, reached at each arm's own time, and from the
first input the list shows 18 sooner on both links; on the clock it ties. **New only** loses every stop but a jump to a frame no list named: rejected as §8 says, on a
server that keeps no older list (§10's limit), so the run bounds it from above. **Less arriving** ties the whole list at every stop but the turn, which
it loses on the clock (1.6 s against 4 ms on r150, half its visits on r40); it is not rejected by the stops, and §8's
conditional rejection is corrected in place, but the turn weighs against it. The choice between them is the code's (§8), not the
wait's. Not shown: §7 cell 3, the 4 Tf round trip, the WebSocket, loss, a phone. **Still needs a phone:** every wait
above as a reader's (the radio's round trip and its idle promotion, the phone's paint and decode), and the flick's
message rate at a phone's touch rate.

## 12 · For the owner (the gestures' trial)

We ran the page you ship and a server, through a simulated 20 Mbit/s line, with four ways to say what the viewer wants.
Sending the whole list every time is much better than today when you move fast: you stop and the image is there about
three times sooner (1.4 to 2 seconds instead of 4 to 6), and it downloads far fewer images you flew past. When you scroll
slowly through images already loaded, there is no difference you could see, and a thin upload line does not slow it.
Sending only what is new is as bad as you said: when you stop, you wait up to 11 seconds. The list without what is already
arriving did about as well as the whole list at a stop, but when you run forward and turn back, the image you turn back to
took one to two seconds on the slower line where the whole list and today show it at once; the whole list is also
simpler. *Corrected 2026-12-26:* we first wrote that any list makes you wait a second and a bit when you turn back on the
slower line. That was wrong: our test let today's viewer wait longer before turning, which gave it time to fetch the image.
Turning at the same moment, the whole list shows it as quickly as today, on both lines. None of this was on a phone; a
phone's own line and screen are still to be tried.
