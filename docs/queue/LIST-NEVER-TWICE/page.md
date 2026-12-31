# Never twice, never missing

2026-12-31, LIST-NEVER-TWICE. Read on `claude/ordered-list` `2b7c5af0da`, against the spec `LIST-DESIGN/page.md` §4 as it
stands on the ledger and `LIST-SIMPLEST-SERVER/page.md` (reviewed, fixed, the fix reviewed). Nothing is built.
Labels: **read** (code at that commit), **sourced** (quoted), **derived** (arithmetic on what is cited), **theory**,
**checked** (every order of events, [`check/orders.py`](check/orders.py)), **model** (LIST-TWO-GAINS' stand-in: orders and
bytes, never a reader's time).

*Corrected 2026-12-31* (LIST-NEVER-TWICE-FIX, from [the review's findings](../LIST-NEVER-TWICE-REVIEW/findings.md)): a frame
failed on its way is treated as had, by both proposals (B1); 7′'s page names a frame in `forget` once for each time it let
the frame go, in the first list that names it again (B2); a quotation, the controller and the list of events (m1 to m3).
The answer, the two proposals and the recommendation are unchanged.

*Question:* what is the simplest design, page and server together, in which no frame is sent twice while on its way and
none is ever missing? *Decides:* the spec's §4, and what ORDERED-LIST-ONLY-BUILD builds.

**Answer in one line:** both promises need the page to tell the server one thing more than its lists. The smallest such
thing is the field `forget`, empty in nearly every list, with the server marking every frame it writes for the connection's
life; with no field at all, only a new connection says it, at a cost of a fraction of a second on each return past the
memory window of a device that has no store. Both are checked over every order of events; nothing gentler survives.

Symbols as `LIST-SIMPLEST-SERVER/page.md`: R the link's rate, S a frame's bytes, m the shortest round trip, W the send window.

## 1 · How often, and at what cost

**A jump away and back within a frame's trip.** How often readers do it: **not known**; no telemetry counts it. A frame of
2.14 MB takes 0.86 s on r40 (derived, `LIST-SIMPLEST-SERVER` §1), so the window is that long. Its cost under 3a (the
ticks), **model** over the grid rerun below: 1 frame of 2 MB twice in each AWAY-BACK run on r40 and r150 (1.07 bytes sent
per byte needed), 3 to 5 on c725 under Cubic (1.19 to 1.34), 0 or 1 on c725q, none with small frames. The waits are the
same as without it in every visit: the second copy is written after the frames the reader waits for.

**A frame lost after it landed, by cause** (the causes and their reading are `LIST-ONLY-MESSAGE/page.md` §1's), and whether
the cause can be removed at its root so that the frame is never needed again on the same connection:

| cause | needs the wire again today | removable at the root? |
| --- | --- | --- |
| a failed decode of a keyframe or an exact frame | no: withheld | — |
| a dead or hung decoder, a failed decode inside a group | only with no kept copy | **yes** (theory): today a frame is kept only once its decode did not fail (`downloader.js` `keep`, called after the decode, **read**), so the bytes a dead decoder held are gone (`again` → `bytesAgain` reads the kept copy if the cache has it, else asks the wire, l. 825–828, **read**). Holding the coded bytes in the frame's record until its decode ends serves them again from memory, at most `perDecoder` 2 frames a decoder |
| the exact decoder lost | yes | **yes**, the same way |
| a kept copy refused (gone, wrong digest) | yes | **no**: the device lost it; rare (theory) |
| no store, or a full one: past the 256 MiB kept in memory | yes | **no**: the common case, every return past the memory window in a private window or a web view without storage (156 frames of 1.64 MB) |
| a frame failed on its way, never landed (a stream cut short, an envelope it cannot read): "a client that still wants the frame asks again" (`docs/WIRE.md` l. 33–36, **read**) | yes | **no** at the page: a server framing bug or a stream cut; *corrected 12-31*, it was listed here as a stream stopped after landing |

So keeping coded bytes until the decode ends removes the decoder cases, and a device with a store then needs a landed frame
again only when its disk loses it. A frame failed on its way is, for the server, a frame written: every way below treats it
as one the page had (checked, §3). A device without a store still needs landed frames again on the same connection, as a
matter of course. **The cause cannot be removed for everyone**: some way to ask a landed frame again stays.

## 2 · The ways

Every way below keeps the owner's loop: one place for the newest list, what is written finishes, then the newest list's
first frame not marked. They differ in what marks a frame, what clears the mark, and what the page does.

| way | twice | never | bytes nobody wanted | messages | fields | state, server / page | lines, server / page (about) | WebSocket |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **3a** ticks a list clears (`LIST-SIMPLEST-SERVER` proposal) | **yes**: away and back while on its way | no | the twice | the list | none | a tick per entry / none | 7 / 3, and `landedHere` (6) goes | the same |
| **(a)** 3a, the page naming a frame at the end of its list until it lands | no | no | **yes**: a frame named and never written stays at the end and is written once all else is (checked: `unwanted`); during a flick that is every frame named | the list | none | as 3a / the frames named | 3a's, ≈ 4 | the same |
| **(b)** 3a, the same only once the frame's first bytes have come | **yes**: written, its head not yet here, away and back (checked) | no | the twice | the list | none | as 3a / heads seen | 3a's, ≈ 4 | the same |
| **3b** ticks cleared only once acknowledged | yes, within the page's lag after the ack | **yes**: lost at once, both lists before the ack (checked) | the twice | the list | none | as 3a, and acks | ≈ 16 / 3 | no ack per frame |
| **build** written for the connection, `request_frame` for a frame landed here | no | no | **yes**, narrowly: a request is not withdrawn by a later list (checked) | two | none | n bits / `landedHere` | 7 + 24 (`request_frame`'s arm, **read**) / 6 | the same |
| **R** written for the connection, and **a new connection** for a frame landed here, or failed on its way here, and needed again | no | no | the frames on their way on the old connection, at each re-dial | the list | **none** | n bits / `landedHere` | 7 / 6 kept, ≈ 3 to re-dial, ≈ 5 to hold coded bytes until decoded (theory) | the same: a re-dial |
| **7′** written for the connection, `forget` naming each frame the page let go (lost after landing, or failed on its way), once, in the first list that names it again | no | no | no | the list | `forget`, empty in nearly every list | n bits / the frames let go since their last `forget`: `landedHere` goes, since forgetting a frame not written on this connection does nothing | 14 / ≈ 5, and `landedHere` (6) goes | the same field |
| **6** a count: each frame's head carries its write number, each list the last number up to which every write was seen | no | no, **only if** the page sends its count again at each landing while a frame it lost waits (checked: without that, never) | no | the list, more of them | one in the list **and** one in the envelope (`[4B BE envelope_len][4B BE display_index][coded frame …]`, `docs/WIRE.md` §The envelope, **read**), which the decoders, the WebSocket and the native client share | numbers of the frames under way / the numbers seen | not counted (theory) | the same fields |

*Lines* as `LIST-SIMPLEST-SERVER/page.md` §2.1 counts them, beyond the slot every way needs: **read** where the code exists,
**theory** where it would be written. 7′ differs from that page's way 7 in one rule: the page puts in `forget` a frame it let
go, landed here or not, so it needs no record of what landed in this connection. *Corrected 12-31 (B2):* it names the frame
once for each time it let it go, in the first list that names it again; read as "every listed frame once had and not held",
a jump away and back while the copy `forget` asked for is on its way writes it twice (checked: `fault:7-forget-every-had`).

**Corrections to `LIST-SIMPLEST-SERVER/page.md`** (checked, below): §2.1 way 6 says that a frame seen past a missing one
"waits until the missing one lands: a wait, not twice"; with lists sent only when the want changes it waits for ever, and
the page must send its count again when it rises. The build's `request_frame` can write a frame the newest list has left
out (a request sent, then the reader moves); §2.2 does not show it.

**Why nothing gentler (theory, extending `LIST-SIMPLEST-SERVER` §2.3).** That proof shows a server reading only writes,
lists and acks cannot tell "left out and back" from "landed and lost". The page can tell them apart, so the page's lists
could differ in the two histories: (a) and (b) try it. They fail because the page does not know which frames the server has
written: it knows only what has begun to arrive. Naming every frame that might be on its way names frames never written,
and the server, reading a list, cannot tell those from wanted ones without a field; naming only those begun leaves the
frames written and not yet begun. So the page must say something the list's frames do not: which frame it had (`forget`),
how far it has seen (a count), or that it starts again (a new connection).

## 3 · Proved: every order of events

[`check/orders.py`](check/orders.py) holds each way's server and page rules as a state machine and walks **every** order of
events, breadth first, over 3 frames, 3 views of the want (`0 1`, `2`, `1 2`: away from 0 and 1 and back), up to 3 moves of
the reader, 1 frame lost on the page after it landed, 1 new connection, and up to 2 frames on their way. The events: the
reader moves and the page sends its list; a list arrives and replaces the one in the place (a list replaced before the
loop reads it, and a late list, are orders of these); the loop writes; a frame's head arrives; a frame lands, in any order
among frames; an ack arrives, in any order against lists; a frame is lost on the page after it landed; with `CUT=1`, a
frame fails on its way and never lands (*added 12-31*, B1; it shares the losses' budget); the connection is replaced, which
drops everything on its way. A list is not lost on its own: the control stream is reliable, so a list is lost only with
its connection, which the new connection covers. Faults: **twice**, **held** (written while the page holds it),
**unwanted** (written though the newest list, arrived, does not want it), and **never** (the page wants a frame, and
nothing more can happen). [`check/results.txt`](check/results.txt) gives each fault's shortest order of events;
[`check/results-wider.txt`](check/results-wider.txt) reruns the survivors with 4 moves, 2 losses and 3 frames on their way.

| way | states, `CUT=1` | faults found (checked), `CUT=1` |
| --- | --- | --- |
| 0 nothing | 66 578 | held, twice; never |
| 1 written, nothing more | 23 911 | never |
| 2 written and not acked | 269 184 | held; never |
| 3a ticks | 46 987 | held, twice; never |
| 3b ticks until acked | 130 235 | held, never |
| (b) 3a, named while begun | 3 358 692 | held, twice; never |
| (a) 3a, named until landed | 69 592 | unwanted; never |
| build (a cut frame asked again by `request_frame`, as `docs/WIRE.md` says) | 31 393; wider 456 943 | unwanted |
| **6** count | 132 039; wider 3 522 069 | **never**: its page as written has no rule for a frame failed on its way |
| **7′** `forget` | 36 085; wider 575 871 | **none** |
| **R** a new connection | 10 619; wider 57 049 | **none** |

*Corrected 12-31:* the counts are the rerun with `CUT=1`; "; never" marks a fault that only the cut adds, in a way given no
rule for it. Without the cut, 7′ is 26 777 states, wider 331 611, both holding, and every other row is as before. 6 is not
proposed, and a rule for its count past a frame cut before its head (whose number the page never saw) is not designed here.

**Each known fault put back, and caught (checked):** 3a with one list after a loss (never, held, twice); 3a's ticks cleared
when the loop reads the list, not as it arrives (never, held, twice); `forget` applied when the loop reads (never); `forget`
dropped when the list is otherwise unchanged, as `sendList`'s early return would do (`downloader.js`, the `owed` check,
**read**: never); `forget` with the ticks cleared by lists too (twice); the count as the highest number seen and not the
last with none missing (twice); a new connection that keeps the old marks (never). *Added 12-31:* `forget` for every listed
frame once had and not held (held, twice: B2's reading, `fault:7-forget-every-had`); a cut frame not treated as had, under 7′
and under R (never, each, and only with `CUT=1`).

**Then the model, for bytes and waits** (`LIST-SIMPLEST-SERVER/model`, its `mem.mjs` and `runmem.mjs` over `model.mjs` on
`claude/list-two-gains` `6b5bc3e411`, `grid.sh` rerun 2026-12-31): its 4 608 rows came out **byte-identical** to the
committed `rows.jsonl`. Over every cell without loss, all sight lags and ack delays: way 7 writes 60 frames twice, all in TURN-CLOCK on c725
and c725q, the frames evicted with no store and landing again, which are needed (`LIST-SIMPLEST-SERVER` §1); in AWAY-BACK, 0.
3a writes 131: the same 60, and 71 in AWAY-BACK (§1). Waits under 3a and 7 are identical in all visits, and 7′'s page differs from 7's only by naming in
`forget` frames that did not land here, which changes no write. R and 6 are not in the model: it has no re-dial and no
numbered heads.

## 4 · What a new connection costs (R)

**Sourced:** "A cold open is three round trips to first byte: the QUIC handshake, the CONNECT, and the frame"
(`docs/ARCHITECTURE.md`, **read**); a list on a live connection costs one. And RFC 9002 §7.2: "Endpoints SHOULD use an
initial congestion window of ten times the maximum datagram size", at most 14 720 bytes. So a re-dial costs two round trips
more, then a slow start to R × m, then every byte that was on its way on the old connection, sent again.

| (derived: no loss, doubling each round trip from 14.7 KB, the server's session resumption as today) | r40: 2.5 MB/s, 40 ms | r150: 2.5 MB/s, 150 ms | c725q: 12.9 MB/s, 26 ms |
| --- | --- | --- | --- |
| two more round trips | 80 ms | 300 ms | 52 ms |
| slow start, link time lost | 79 ms (3 round trips to 100 KB) | 0.57 s (5 to 375 KB) | 95 ms (5 to 335 KB) |
| **the first frame later, about** | **0.16 s** | **0.87 s** | **0.15 s** |
| sent again | what was on its way, up to W + S | the same | the same |

A doubling each round trip is a slow start's; the product's server runs a BBR-based controller
(`server/src/transport/loss_bound.rs`, `BbrConfig`, **read**), whose startup grows of the same order (theory), so the figures
stay "about" (*added 12-31*, m2).

On a device with a store that is paid only when its disk loses a frame. Without one, on every return past the memory window.

## 5 · Proposal

**Nothing gives both promises without a field, short of a new connection.** Two proposals, since what to give up is the
owner's choice; the first is recommended.

**A (recommended): 7′, the smallest field.** The cost is one field, empty in nearly every list; the server's mark is a bit
for each frame of the series for the connection's life, 625 bytes at 5 000 frames as bits, 5 KB as the build's `Vec<bool>` (derived).

```
slot (one per session): list, closed, refusal; written: one bit per frame, for the connection   -- under one lock, a Notify
on a list arriving (the reader):
    lock; for f in list.forget: written[f] = false        -- on arrival, never when the loop reads
    slot.list = list.frames; unlock; notify
the loop:
    wait until the QUIC send buffer is under L and what is under way under W
    lock; if closed: end; if refusal: take it, write it, continue
    f = first frame of slot.list with written[f] false; if none: unlock, wait for notify, continue
    written[f] = true; unlock
    write f whole, its stream ranked one below the last written
the page (let_go: the frames let go since their last forget):
    on letting a frame go (a decoder lost, a kept copy refused, evicted, or the frame failed on its way): add it to let_go
    when the want changes but by landing, or a frame let go is wanted: send the list (its order, frames not held) with
    forget, the frames of let_go it names, and take those out of let_go; a non-empty forget is sent even if the frames
    named are unchanged, and a frame let go and not wanted waits in let_go, so an eviction alone sends nothing
```

**B: R, no field.** The page and the server stay as A without `forget`; the page holds a frame's coded bytes until its
decode ends, and keeps `landedHere`.

```
server: as A, without forget
the page:
    when the want changes but by landing: send the list (its order, frames not held)
    a decoder lost: decode again from the bytes still held (no wire)
    on needing again a frame that landed on this connection, or that failed on its way on it: close it and dial a new one;
    its first list asks the frame
    on needing again a frame that came from the store or an older connection: it is named in the list, and comes
```

What each gives up: A, one field on the wire; B, about 0.16 s on r40 and 0.87 s on r150, and the bytes on their way, on
each return past the memory window of a device without a store (§4). A is recommended because B's cost falls on exactly the
devices least able to hide it, and A's field costs nothing when it is empty.

Both pseudocodes as *corrected 12-31*: the cut is B1's rule, `let_go` B2's; nothing else changed.

**Proposed lines for the spec (not edited here):**
* §4, *What it remembers*: "One bit for each frame of the series, *written*, for the connection's life. The loop writes the
  first frame of the newest list not written, and marks it. A list's `forget` clears the bits it names, as it arrives."
* §4, *When is a frame written a second time?*: "Only when the page names it in `forget`: a frame it let go (lost after it
  landed, or failed on its way), named once for each time, in the first list that names it again.
  Checked over every order of events (LIST-NEVER-TWICE §3); `request_frame` and the ticks are not needed."
* §2.3: "A list never makes the server write a frame twice; `forget` does, for a frame the page had."
* §3.3: "A frame the page lets go, or that fails on its way, is kept in a set until a list names it; that list's `forget`
  names it, and it leaves the set."

## Fixtures and limits

The checker is small by design: 3 frames, 3 views, at most 4 moves, 2 losses (after landing, or on the way with `CUT=1`),
1 new connection and 3 frames on their way;
a fault that needs more frames or more steps than that is not excluded by it. It has no time, no sizes and no rates, so it
proves orders, not costs, and its way 2 judges a frame at the write, not at the list's arrival. The model's fixtures are
LIST-TWO-GAINS': `dbts_b1`'s padded sizes (about 2.14 MB) and 50 KB small frames, links r40, r150, c725 (Cubic) and c725q,
D = 15, L = 64 KB; it has no decoders, no cache and no WebSocket, and gives orders and byte counts, never a reader's time.
§4's costs are arithmetic on a slow start with no loss, not on the server's BBR-based startup, and leave out pacing and HyStart; no new connection was timed. How
often readers jump away and back, and how often a store is missing, are not known. No phone, no browser and no lab host were
used.

## For the owner

You asked for a design in which a frame is never sent twice while on its way, and none is ever missing, with few messages,
little state and your loop. I looked at what the page could do differently, as well as the server, and checked each idea
against every order in which its events can happen, with a small program that tries them all.

The trouble is one moment that two different stories share. In the first, a frame is on its way, the reader jumps away and
comes back, and the page's lists drop the frame and then name it again. In the second, the frame has landed, the page loses
it, and its lists drop it and name it again. The server sees the same thing in both, but must send nothing in the first and
send the frame in the second. The page knows which story it is in; the server does not, and lists alone cannot carry it. I
tried making the page keep naming a frame until it lands, so that it is never dropped while travelling: it then names frames
the server never wrote, and the server sends those too. Naming only frames that have begun to arrive leaves a gap before the
first bytes come, and the program finds the frame sent twice in that gap.

So the page has to say one thing more, and the smallest is this. The server ticks every frame it writes and keeps the tick
for the whole connection, so nothing written is ever written again by a list. When the page needs back a frame it had, it
puts that frame in a short field of its next list, `forget`, and the server removes that one tick. Follow the jump away and
back. The reader is on frame 30; the server writes 30 and ticks it. Before 30 lands, the reader jumps to 90: the page's list
names 90 and its neighbours, not 30, and the server writes 90 next. The reader comes back to 30 at once: the list names 30
again, but 30 is ticked, so the server skips it and writes 31. Frame 30, still on its way, lands. Nothing went twice. Now
the other story: much later, with no store on the device, 30 has been pushed out of memory and the reader returns. The page
puts 30 in `forget`; the tick goes, and 30 comes again. The program found no order of events that breaks this, and found
every mistake I put back on purpose.

If you want no field at all, the only way left is a new connection whenever the page needs back a frame it had on this one.
It costs about a sixth of a second on a near link and nearly a second on a far one, each time, and it falls on devices with
no store, every time the reader returns past what memory holds. I recommend `forget`. Nothing was built or run on a real
link: this is the code read, a program that tries every order, the existing model, and arithmetic.

*Corrected 12-31, after the review.* Two of the rules were not right as first written. A frame can fail on its way, for
example when its stream arrives cut short; the server has ticked it, and the page used to forget only frames it had
received, so nobody would have sent it again. Now the page treats such a frame as one it had: it goes in `forget`, or, with
no field, the page dials a new connection. And the page now names a frame in `forget` once for each time it lets it go, in
the first list that wants it back, instead of every time it wants it: the old reading would have sent a frame twice after a
jump away and back while its new copy was travelling. With both, the program again finds no order of events that breaks
either proposal, and it finds both old mistakes when they are put back. The answer and the recommendation do not change.
