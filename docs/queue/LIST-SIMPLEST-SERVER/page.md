# What the server must hold for the list

2026-12-31, LIST-SIMPLEST-SERVER. Read on `claude/ordered-list` `2b7c5af0da`, against the spec `LIST-DESIGN/page.md` draft 7.
The model is the one LIST-TWO-GAINS used (`lab/want-message/model/model.mjs` on `claude/list-two-gains` `6b5bc3e411`), with
new arms only: [`model/mem.diff`](model/mem.diff), rows in [`model/rows.jsonl`](model/rows.jsonl), tables in
[`model/grid.txt`](model/grid.txt) and [`model/stops.txt`](model/stops.txt) (`model/grid.sh` reruns them). Nothing is built.
Labels: **read** (code at that commit), **sourced** (quoted), **derived** (arithmetic on what is cited), **theory**, **model**
(the stand-in: an order of landings and a count of bytes, never a reader's time).

*Corrected 2026-12-31 (LIST-SIMPLEST-SERVER-FIX), in place, for B1 and m1–m7 of
[`LIST-SIMPLEST-SERVER-REVIEW/findings.md`](../LIST-SIMPLEST-SERVER-REVIEW/findings.md):* §2.1 gains a lines column (B1)
and §5 and *For the owner* restate the choice with it; 3a's twice is 1 to 5 frames, not 1 to 4 (m1); §1's c725 cell is
⌈B ÷ S⌉ (m2); the pseudocode's page sends lists as today (m3); proposed lines for spec §2 rule 1 and §4's `asks.rs` (m4);
the no-fix sentence cites `request_frame` (m5); way 6's cell (m6); 3b's and way 2's never-come counts labelled as the
model's ack order, RFC 9000 quoted (m7). The answer and proposal 3a are unchanged; no model row changed.

*Question:* if the list is the only message that asks for frames, what is the least the server must hold to keep the promises
of the spec's §2, and is the owner's loop, as they describe it, enough? *Decides:* the spec's §4, and what replaces `asks.rs`,
`written` and `forget`.

**Answer in one line:** the loop needs one mark on each frame of the list in its slot, "written", which a newer list keeps
for the frames it still names and drops for the ones it leaves out. Nothing else is held, nothing new goes on the wire. The
cost: a frame that leaves the window and comes back while it is still on its way is sent twice. Avoiding that too needs one
more thing said by the page (§2.3). No rule can avoid it on what the list says alone.

Symbols: R the link's rate (bytes/s), S a frame's bytes, L the QUIC send buffer's limit (64 KB), W the send window (2 MiB in
the build), m the shortest round trip, q the network queue's delay, j the page's lag from a frame's last byte to its code
seeing the frame, Δ the time between two lists.

## 1 · The owner's loop with no memory

**The loop (the owner, 12-31):** one slot for the newest list, and each arrival replaces it. The frame being written finishes.
When there is room, the newest list's first frame is written, then the next, and so on.

**What goes wrong (theory).** The page lists the window's frames *it has not received*. That includes the frames on their way:
written, but not yet seen by the page's code when the list left. So each new list starts again with frames already sent, and
the loop, holding nothing, writes them again. The bytes on their way when a list arrives are bounded by

  B ≤ min(W + S, S + L + R·(m + q + j))   (**derived**: the frame being handed over, the send buffer, the network queue, the
  trip down, the page's lag, the list's trip up)

The loop rewrites the frames among them that the list names, from its head, until the next list comes. That is at most
min(B, R·Δ + S) bytes a list, ⌈that ÷ S⌉ frames. All of it is written first and sent first, so it sits ahead of every frame
the list wants after it.

| (derived) | r40: R 2.5 MB/s, m 40 ms | c725 under Cubic: R 12.9 MB/s, q up to 725 ms |
| --- | --- | --- |
| frames of 2.14 MB | B ≈ 2.3 MB: ≤ 2 frames a list, 0.86 s of link each | B ≤ W + S ≈ 4.2 MB: ≤ 2 frames |
| frames of 50 KB | B ≈ 0.21 MB: ≤ 5 frames a list | B ≤ W + S: ≤ 43 frames |

**Which gestures (model, sight lag 0, no loss, 12 cells × 4 links):** the frames on their way are hit only when the next list
still names them. That happens at a slow scroll, at a turn, at the opening and on small frames. It does not happen during the
flick itself, because the window moves past them. Over all cells, 603 frames go twice against 10 when the server remembers
(those 10 are needed: the frames evicted with no store, landing again). Bytes sent per byte needed: up to 1.75, and up to 3.08
at a sight lag of 50 ms. Waits: the turn TURN-CLOCK goes from 0 to 1 429 ms on r40 and from 0 to 1 539 ms on r150, because
the frames written again stand ahead of the turn's frame. Elsewhere waits are up to 0.96 s longer, on c725's RUN and OPEN-SCROLL (`model/stops.txt`). **So the
loop as described is not enough.** It also breaks §2.3 (once) outright.

**Can the page alone avoid it?**
* *Leave out what it listed and has not received* (theory): a list replaces the last, so most frames a list names are never
  written. During a flick, lists come every 16 ms and frames take 0.86 s each. The stop's frame was listed ahead and never
  written, so it would be left out, and come only after a timer. **A frame never, at the stop.** Not viable.
* *Leave out the frames whose stream has begun* (the page's code sees a frame's head as it starts: `frame-session.ts`
  `pumpFramedStream` `onHead`, **read**). Nothing goes on the wire, and it can never leave out an unwritten frame. It leaves
  the frames written whose head has not yet arrived: B′ ≈ min(W, L + R·(m + q + j)) (**derived**). For 2 MB frames on r40 and
  r150 that is under one frame: every cell but OPEN-SCROLL (1.06) goes to 1.00, and TURN-CLOCK to 0 ms (model). For small frames, or under Cubic's
  long queue, it changes almost nothing: up to 1.63 bytes per byte needed, 554 frames twice over the cells (model). **Not
  enough**: the server must hold something.

## 2 · What the server could hold

### 2.1 The ways

| way | size | who sets / clears | twice | never | a frame lost on the page after it arrived | new on the wire | lines, server / page (about) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **0** nothing (§1) | 0 | — | every list that names a frame on its way | no | comes: it is listed, so written | nothing | ≈ 2: a cursor into the slot's list, reset at each arrival (theory) / 0, and the build's `landedHere` (6) goes |
| **1** written in this connection (the build: `planner.rs` `written`, **read**) | n frames (a `Vec<bool>`, n bytes) | the loop at each write / never | no | **yes**: a frame lost after it arrived is never written again (model: 14 visits with loss; 2 without, the returns past an evicted frame at c725). The page stalls 3 s, then re-dials (LIST-ONLY-MESSAGE §1) | needs `request_frame` (built) or `forget` | nothing, or the field `forget` | 7 (**read**: `written` 2, its init 1, the mark in `next` 3, the filter in `list_step` 1), and `request_frame`'s arm in `decide` 17 and `frame_in_range` 7, shared with the keep part / 6 (**read**: `landedHere` 2, in `arrived` 2, in `sendList` 2), and `askFor` 11 and `requestOnce` 10, shared with the keep part |
| **2** written and not acknowledged (LIST-DESIGN §4 row 2) | ≤ the frames under way | the loop / each frame's acknowledgement (a task already waits on each: `link.rs` `acks`, **read**) | a list sent before the page's code saw the frame but arriving after the ack: 24 and 139 more frames over the cells at a sight lag of 10 and 50 ms, ack delay 0 (model; LIST-TWO-GAINS §5's 26, 105, 45 reproduced exactly) | **yes**: a frame lost at once whose list arrives before the ack (model, in its ack order: 11 visits at an ack delay of 25 ms; RFC 9000 makes that order rarer, below) | comes once acknowledged | nothing. The WebSocket has no ack per frame, so there it is way 1 | ≈ 13: way 1's 7 behind the slot's lock, and ≈ 6 for the ack task in `link.rs` `send` clearing the frame's mark after `stopped()` (theory) / ≈ 2: a list when a loss changes the want (theory) |
| **3a** written, until a list leaves it out | ≤ the list's length: only frames the newest list names stay marked | the loop at each write / **each list as it arrives**, for the frames it leaves out | **a frame left out, then named again while on its way**: in AWAY-BACK (a jump away and back within a frame's trip) 1 to 5 frames of 2 MB, 1.07 to 1.34 bytes per byte needed in that gesture. None in the other 9 cells (model) | no, with the page's two lists below (model: 0 visits) | if any list has left it out since it landed, its mark is gone and it comes. If it was lost before that, the page sends the list without it, then the list with it | nothing | ≈ 7: the mark per entry 1, the merge on arrival 3, "first unmarked" and its mark 3 (theory) / ≈ 3: the two lists on a loss (theory); `landedHere` (6) goes |
| **3b** as 3a, cleared only once acknowledged | as 3a | as 3a, plus the ack | only within the page's lag j after the ack (model: as way 1) | **yes**: the list without it can arrive before the ack (model, in its ack order: 6 to 8 visits at an ack delay of 25 ms; rarer under RFC 9000, below) | as 3a, unless the ack comes late | nothing | ≈ 16: 3a's 7, the ack clearing ≈ 6, and ≈ 3 for the frames left out and not yet acknowledged (theory) / ≈ 3, as 3a |
| **4** only what is in its own or QUIC's send buffer | ≤ L + S | the loop / the frame's last byte sent | everything sent and not yet seen: B ≈ min(W, R·(m + q + j)) a list (theory: way 0 without the S + L term) | no | comes | nothing | not counted (theory only) / — |
| **5** the page says what it *has* (not what it lacks) | as 1 | the loop / a list saying "had" | no | the same hole as 3a, with no two-list way out: a frame lost before any list said "had" is never written again. The list's runs also grow with what was received | as 3a | the list's meaning | not counted (theory only) / — |
| **6** *found*: a count. Each frame's head carries the server's write number; each list says up to which number the page's code has seen every write | ≤ the frames under way | the loop / a list's count | no. When a loss reorders two frames, a frame seen past a missing one and then lost has a number over the count, so it waits until the missing one lands: a wait, not twice (theory) | no | comes: its number is under the count | a field in the list **and** one in the frame head (which the decoders, the WebSocket and the native client share) | not counted (theory only) / — |
| **7** way 1 with `forget` (LIST-ONLY-MESSAGE C) | n bits | the loop / `forget` | no | no | the page names it once in `forget`. The page keeps `landedHere` | a field in the list | ≈ 14: way 1's 7 (**read**), and ≈ 7 for the field in `FodMsg::Want` 2, carried in `Command::List` 1, applied on arrival 2, `written` behind the slot's lock 2 (theory) / ≈ 11: way 1's 6 (**read**), and ≈ 5 for `forget` filled in `sendList` 2, the field in `frame-session.ts` `want` 2 and in `wire.ts` 1 (theory); `askFor` leaves `sendList` |

All rows: **model** for its counts, over 12 cells (LIST-TWO-GAINS' 9, plus AWAY-BACK at 100 and 300 ms and AWAY-BACK-SMALL),
4 links, sight lag 0, 10 and 50 ms, ack delay 0 and 25 ms, and with and without four frames lost at once
(`model/grid.txt`). Waits under 3a, 3b and 7 are identical in all 576 visits. The two-list rule of 3a moves no wait.

*Lines* are counted by function at `claude/ordered-list` `2b7c5af0da`, as §5 counts 3a: **read** where the code exists,
**theory** where it would be written. They leave out what every way has: the slot (≈ 20 with a `Mutex` and a `Notify`;
`watch` alone would do for 0 and 1, §3) and `list_frames` (21, **read**).

*The ack order (m7).* The model lets a list arrive before the ack of a frame already received at any ack delay. The client's
QUIC usually puts the ack in the list's own packet, **sourced** (RFC 9000 §13.2): "When sending a packet for any reason, an
endpoint SHOULD attempt to include an ACK frame if one has not been sent recently." The order stays possible (a SHOULD, an
ack "sent recently", and the server's tasks reading ack and list apart), so §2.3 and the choice of 3a over 3b stand; the
never-come counts of 2 and 3b are the model's ack order, not a measure of the client's.

### 2.2 The orders of events

| order of events | 0 | 1 | 2 | 3a | 3b | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| the list leaves before the page's code sees the frame | twice | ok | twice if it arrives after the ack | ok: named, so still marked | ok | ok | ok |
| a list replaced in the server before it is read | ok | ok | ok | ok **only if the marks are cleared as each list arrives**, not when the loop reads it. Otherwise a list leaving the frame out is lost, and the two lists fail | as 3a | ok: the count only grows | ok if `forget` is applied on arrival |
| a frame left out, then wanted again while on its way | twice | ok | ok before the ack, twice after it but before the page's code sees it | **twice** | ok before the ack | ok | ok |
| a frame received and lost at once | ok | **never** | never if the list arrives before the ack | ok with the two lists | never if they arrive before the ack | ok | ok |
| a new connection | ok: all state is per connection. The frames on their way on the old one did not arrive, so they are listed and written again in the new one, rightly | ok | ok | ok | ok | ok | ok |

### 2.3 Why no rule gets both on the list alone (theory)

Take two histories. In *left out and back*, the frame is on its way, the reader jumps away and back, and the page sends a list
without it, then a list with it. In *lost at once with two lists*, the frame lands, the page loses it, and the page sends a
list without it, then a list with it. The server sees the same thing in both: a write of the frame, the same two lists, and an
acknowledgement whose time against the lists depends on the lag j and the network, not on which history it is. The first wants
the frame skipped and the second wants it written. So any rule that reads only writes, lists and acknowledgements gets one of
them wrong: twice (3a), or never (3b, 2). Both are kept only if the page says something more: `forget` (7), a count (6), or a
second message (`request_frame`, as built). This is the proof spec §2.6 asks for before a new field is added. Whether that
proof is worth the field is the owner's choice (§5).

## 3 · The place for the newest list

**Today (read):** `asks.rs` (86 lines without its test) puts every message in a channel of `ASKS_AHEAD` = 8, keeps a list
beside it once the channel is full, and the planner takes up to eight asks in hand.

**A single slot.** tokio's `watch` is the shape of "replaced before read", **sourced** (tokio 1.53.3, `sync/watch.rs`):
"A multi-producer, multi-consumer channel that only retains the *last* sent value", and "Only the last value sent is made
available to the [`Receiver`] half. All intermediate values are dropped." But its receiver only reads the value. Under 3a
the reader clears marks and the loop sets them, so both sides write to the slot. So the slot is a `Mutex` with a `Notify`,
**sourced** (`sync/notify.rs`): "If `notify_one()` is called **multiple** times before `notified().await`, only a **single**
permit is stored." That is what a slot needs: any number of arrivals wake the loop once. About 20 lines (theory). `watch` alone
would do for ways 0 and 1, where only the loop holds state.

**What still uses the queue once the list is the only message (read):** the peer's goodbye (`Command::EndSession`) and a
failed read (`Failed`) become the slot's `closed`. A list naming a frame out of range (`list_frames`) becomes a refusal kept in
the slot for the loop to write, since the loop owns the control stream. The opening ask `?ask=fill:A-B` is the first list,
`[[A,B]]`. `Frame`, `Fill` and `EndStream` are not needed. **But** the *wider* and *whole series* keep part still asks with
`stream_frames` and `request_frame` until the owner decides it (spec §8.4). The lossless frame moves into the list only under
LIST-ONLY-MESSAGE's C′. Until both are settled the queue stays for them, and the slot sits beside it as it does now.

## 4 · Correct, efficient, scale (for 3a, the proposal)

**Correct (theory, from §5's loop):**
1. *Order.* The loop takes, under the slot's lock, the first entry not marked in the slot, which is the newest list. A frame is
   marked when it is taken, under the same lock, so a list arriving meanwhile sees it marked.
2. *A full link.* The loop waits only for room or for a list with an unmarked entry. An entry still marked has been written,
   and every list since has named it: it is on its way, or lost before the page's two lists arrived. Neither is a frame to write.
3. *Once* holds **except** for the frame left out and named again while on its way (§2.2). That is the one change to §2.3 this
   proposal asks of the owner.
4. *A short wait after a jump* and 5. *W* are untouched: room is decided by L and W alone, as in the build.
6. *Simpler:* see §5.

**Efficient (derived):** each list costs O(D): its frames take the marks of the entries they share with the list they replace,
through a set of the old list's marked frames, which has at most D entries. Each write is O(1) amortised: a cursor walks past
marked entries. Memory: the list in the slot, at most D entries of a frame number and a bit. At D = 15 that is about 75 bytes;
with a whole series of 5 000 in the window, about 25 KB. The build holds `written` (n bytes, a `Vec<bool>`), the expanded list,
and up to eight asks.

**Scale (derived):**

| | 1 session | 100 | 1 000 |
| --- | --- | --- | --- |
| slot, D = 15 | 75 B | 7.5 KB | 75 KB |
| slot, a series of 5 000 in the window | 25 KB | 2.5 MB | 25 MB |
| the build's `written`, series of 50 / 5 000 | 50 B / 5 KB | 5 KB / 0.5 MB | 50 KB / 5 MB |
| QUIC's own: what is under way, up to W = 2 MiB a session | 2 MiB | 200 MiB | 2 GiB |
| lists while moving, ≤ one per reader step (16 ms), 35 to 91 B each (spec §3.4) | ≤ 5.7 KB/s up | ≤ 0.57 MB/s | ≤ 5.7 MB/s |

Whichever way is chosen, its state is two to five orders of magnitude under what QUIC itself holds. At 1 000 sessions of
20 Mbit/s the host would need 20 Gbit/s: its network saturates long before the slot matters, and nothing here is claimed
past that. Which way to choose is decided by correctness and by lines, not by memory or work.

## 5 · Proposal

**Way 3a: the owner's loop, with one mark per entry of the slot's list.**

```
slot (one per session): list = [(frame, written)], closed, refusal     -- under one lock, with a Notify
on a list arriving (the reader):
    lock; was = {f : (f, true) in slot.list}
    slot.list = [(f, f in was) for f in the list's frames]              -- a frame it leaves out loses its mark
    unlock; notify
the loop:
    wait until the QUIC send buffer is under L and what is under way under W
    lock; if closed: end; if refusal: take it, write it, continue
    f = first entry of slot.list not written; if none: unlock, wait for notify, continue
    mark f written; unlock
    write f whole, its stream ranked one below the last written
the page:
    as today, when the want changes but by landing: send the list (its order, frames not received)
    on losing a frame it had (decode, decoder, kept copy, a stream it stopped): send the list without it, then with it
```

**Against the build (read on `2b7c5af0da`; line counts by function, about, not from a diff):**

| goes | comes |
| --- | --- |
| `asks.rs`, 86 lines: the channel of eight and the list beside it | the slot: a `Mutex`, a `Notify`, about 20 lines |
| `planner.rs` `written: Vec<bool>` for the connection | one bit per entry of the slot's list, and the merge on arrival (3 lines) |
| the planner's `in_hand`, `push`, `asks_ahead`, `Next::Tiles`, `fill_step` and `Fill`, `Command::Frame`, `Fill` and `EndStream`, once the keep part and the lossless frame no longer ask (§3) | `list_step` stays as "first unmarked" |
| the page: `landedHere` and `askFor` for frames landed here, and the `priority !== "ask"` filter in `sendList` (`downloader.js` l. 611–616) | the page's two lists on a loss, about 3 lines |
| `forget` is never added: no field | — |

What is given up: a frame left out and named again while on its way goes twice. It costs at most what was on its way, B, and
in the model 1 to 5 frames of 2 MB in a jump away and back within a frame's trip, and nothing in the other gestures. If the
owner wants none at all, the cheapest way that keeps it is way 7, `forget` (one field, a connection's bits, `landedHere` on the
page). §2.3 shows there is no way without a field or a second message.

**The choice in lines (§2.1, about, beyond the slot both need):** 3a is ≈ 7 on the server and ≈ 3 on the page, and the page's
`landedHere` (6, **read**) goes. Way 7 is ≈ 14 on the server and ≈ 11 on the page, a field on the wire, and keeps
`landedHere`. Way 7 costs about 15 lines and one field more, for no twice in AWAY-BACK.

**Proposed lines for the spec (not edited here):**
* §2, rule 1 (*Order*): "The next frame the server writes is the first of the newest list it has not marked written."
  As drafted ("…it has not written") it no longer holds under 3a: AWAY-BACK writes a frame it has written.
* §4, the loop the owner describes: "(`asks.rs`, 86 lines before its tests, **read** at `2b7c5af0da`)" in place of "about
  60 lines".
* §4, *What it remembers*: "Each entry of the list in the slot carries one mark, *written*. A list arriving keeps the mark of
  every frame it shares with the one it replaces and drops the rest. The loop writes the first entry not marked, and marks it."
* §4, *When a newer list arrives*: "…the old one is discarded whole, but for the marks of the frames the new one still names."
* §2.3: "A list never makes the server write a frame twice, but for a frame it left out and names again while that frame is on
  its way."
* §3.3: "A frame whose bytes are lost after they arrived: the page sends the list without it, then with it. No other message."

**No fix row:** this row reads and proposes for the owner, and finds no defect in the build. The build's `written` with
`request_frame` keeps every promise, the lost frame asked by name (`downloader.js` `sendList` and `askFor`, **read**). §2.2
does not tabulate that: its column 1 is way 1 without `request_frame`, and shows **never** for a frame lost at once. Its review, LIST-SIMPLEST-SERVER-REVIEW, is already in the queue.

## Fixtures and limits

The model's fixtures are LIST-TWO-GAINS', unchanged: `dbts_b1`'s padded sizes (about 2.14 MB) and 50 KB small frames, the
links r40, r150, c725 (Cubic) and c725q, D = 15, L = 64 KB, and its send window per link. It is a stand-in: the page's
controller and store are real, but the downloader is rewritten from the code, and there are no decoders, no cache and no
WebSocket. It gives orders and byte counts, never a reader's time. The added arms change only the server's skip rule, the
page's loss at once (four chosen frames) and the page's two lists. In the model every list is read on arrival, so "replaced
before read" (§2.2 row 2) is argued and not modelled. Way 4, way 5 and way 6 are theory only. No phone, no browser and no lab
host were used.

## For the owner

You asked whether your loop is enough: one place holding the newest list, the frame being written finishing, then the
newest list's first frame, and so on. Almost. The one thing it lacks is this. The page lists the frames it does not have yet,
and that includes the ones already on their way. So without anything else, each new list makes the server send those again.
In the model that happens at slow scrolls, turns and small frames: up to 3 bytes sent for each one needed, and a turn that
waits 1.4 s instead of nothing. The page cannot fix this alone without sometimes never asking for the frame the reader stops on.

The smallest addition I found keeps everything inside your loop. Each frame of the list in that one place gets a tick once it
has been written. When a new list arrives, the frames it still names keep their tick and the rest lose it. The server writes
the first frame without a tick. Nothing else is kept, no new message, no `forget`, nothing for the whole connection.

Follow one flick. The reader flicks from 1 to 24. Lists arrive every 16 ms. The server is still sending frame 15, which it
started before the flick. It finishes 15, because what is written finishes. When there is room, it looks at the newest list,
the one around 24: frames 24, 25, 23 and so on, none ticked. It writes 24 and ticks it. The page's next list, sent before 24
has landed, still names 24. So 24 keeps its tick and is not sent again, and the server goes on to 25. Frame 24 lands, the page's
next list no longer names it, and the tick goes. If the page later loses 24, for example because a decoder died, it sends one
list without 24 and one with it. The first removes the tick, the second asks for 24, and 24 comes again.

What you give up: if the reader jumps away and back so fast that a frame was still on its way, that frame comes twice. In the
model that is 1 to 5 large frames in that gesture alone. Having neither "twice" nor "never" in every order of events needs the
page to say one more thing, `forget` or a count. Lists alone cannot tell "it left and came back" from "it arrived and was
lost". In code, the ticks are about 7 lines on the server and 3 on the page, and the page's 6 lines that remember what
landed go; `forget` is about 14 on the server and 11 on the page, keeps those 6, and adds a field to the list. That choice is
yours. Nothing was built or run on a real link: this is reading the code, arithmetic, and the model.
