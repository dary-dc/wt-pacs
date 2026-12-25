# Four claims about asks, lists and the server's order, checked against the code

*ORDER-CLAIMS-CHECK, 2026-12-25, by a session that wrote none of the code read or the claims. Code at `claude/release-v0`
`f238db911`. Labels: **read** (from the code), **measured** (the real page modules driven in node: behaviour and order,
never time), **model** (a server rule written for this page), **derived**, **theory**.*

Outputs: `claude/order-claims-check` (draft PR 936 into `claude/release-v0`): `client/transport/ask-order.test.mjs` (three
tests in the gate, four mutants, all killed), `lab/ask-order/trace.mjs` and its raw rows, `docs/transport/evidence/ask-order.md`.
`claude/order-claims-write-ahead` (draft PR 937 into `claude/list-bounded`): `write-ahead.md` §1 corrected.

**Fixtures and limits.** One reading of a 120-frame series, a 24-frame memory window (*nearby*), D_min 4: an opening on
frame 0, ten steps one frame every two ticks, thirty steps three frames a tick, ten ticks still, a jump to frame 90. A tick
is one whole frame on the wire. No round trip, no loss, no WebSocket, a begun frame sent whole. The page's controller and
store are real in every arm; its downloader is real for today's messages (`ships`, `newest`) and modelled for the two
messages it does not speak (`named`, `list`). The local gate stops at its prerequisites (no `wasm-pack` in the container);
the node tests touched pass; CI did not run.

## 1. "While a reader scrolls, the newest ask is for the frame furthest ahead"

**Partly true, and the owner's reading of the code is right.** The want is nearest first (`wantOrder`, **read**), and the
page sends the nearest frame it has **not yet asked**, D_min at a time (`serveWant`: `unsent.slice(0, askDepth − owed)`,
**read**). So the newest ask is the farthest only of what has been asked, because everything nearer was asked before it.

Asks as sent, from the trace (**measured**; `node lab/ask-order/trace.mjs ships 4 --trace`):

```
tick  gesture  want's misses, in order (owed first)          ask sent   held
  0   opening  0 1 2 … 23                                    —          fill 0–23 rides the dial, no ask
 42   steady   at 7: 24                                      24         0–23 (steps 1–6 wanted nothing)
 44   steady   at 8: 25                                      25
 51   fast     at 16: 29 30 31 32 33                         33         30–32 owed
 56   fast     (33 lands)                                    37         4 owed: one ask per arrival, the nearest unasked
 70   jump     at 90: 90 91 89 92 93 94 88 …                 —          48–51 owed, no longer wanted: nothing sent
 71   jump     (48 lands)                                    90
 72   jump     (49 lands)                                    91         then 89, 92, 93, 94, 88, … in the want's order
```

| gesture | asks | the farthest frame wanted | farther than every ask still owed | nearer than an owed ask |
| --- | --- | --- | --- | --- |
| opening | 0 | — | — | — |
| ten steady steps | 4 | **4** | 4 | 0 |
| fast scroll, then still | 24 | 6 | 23 | 1 |
| jump | 24 | 1 | 21 | 3 |

*The two orders differ* (the ask order against the want's) in no ask: the page always sends in the want's order. What
differs is *which* frames are asked: in a steady scroll inside a held window the only miss is the one frame each step
uncovers at the far edge, so there, and only there, the newest ask is the farthest frame wanted (4 of 4). In a fast scroll
6 of 24, in a jump 1 of 24. Pinned by the test *a step asks only the frame it uncovers*.

## 2. The owner's rule: the newest ask first, drop what is not written, lower or remove what is

With today's messages, one frame an ask (**model** server, **measured** page; ticks the reader waits at the gesture's
last stop, 4 frames written ahead; raw rows `lab/ask-order/rows.jsonl`):

| rule | steady | fast scroll's last stop | jump | frames sent no longer wanted |
| --- | --- | --- | --- | --- |
| ships (what runs) | 0 | 4 | 5 | 4 |
| newest, today's asks | 0 | 1 | 2 | 4, three of them 45 ticks late |
| named (a want's number, owed asks named again) | 0 | 1 | 2 | 4 |
| list | 0 | 1 | 2 | 4 (1 at one frame written) |

Gesture by gesture, under the owner's rule with today's page:

* **Opening.** No ask: the fill rides the dial. Nothing to reorder. Same as today.
* **Steady scroll.** One ask at a time, nothing owed beside it: newest-first changes nothing (0 ticks either way).
* **Fast scroll.** The reader outruns the link. Each new ask is the nearest unasked frame, farther than every owed one, so
  newest-first serves it first: the reader's last stop waits 1 tick instead of 4. But the three nearest owed frames (28,
  29, 31) are overtaken by every newer ask and starve: they arrive at ticks 96–98, after the reader has left them and
  after the jump's whole want. **Nobody asks them again** and nothing fails them; they keep **three of the page's four
  places** for 45 ticks, so the page runs with one ask on the wire. Here that costs nothing, because the model has no
  round trip; on a real link one ask at a time is one frame per round trip plus its own time (**derived**: 1 / (RTT + Tf)
  frames a second; at 150 ms and 50 kB frames on 20 Mbit/s, 20 ms each, 6 frames a second of the link's 50).
* **Jump.** The page sends nothing until one of its four owed asks lands (`owedAsks` counts every ask on the wire, wanted
  or not; tested). Newest-first ranks that landing one first, then the jump's head: 2 ticks instead of 5. The other
  three old frames are still sent, later.
* **Drop what is not written.** With four asks at most owed and a send window of 10 MB, an ask is unwritten only when four
  owed frames exceed the window (above 2.5 MB a frame, **derived**) or the loop is blocked writing. When it happens the
  dropped ask is **never asked again** by today's page while other bytes arrive (tested: the stall watch counts from the
  last byte), and it keeps one of the four places for the session.

**So the owner's rule does not work as it stands with today's messages**: it is right for the frame asked last and wrong
for the frames asked before it, which it starves or drops without a word. The smallest repair is the one the brief names:
every ask carries the want's number and the page names again, under the new number, the owed asks still wanted. The
server then serves the newest want in the page's order and lets go only what the newest want does not name. That is
`named`: the same 1 and 2 ticks, no frame starved, none dropped that is still wanted. Naming every wanted frame instead of
four is the list, which behaves the same here and differs only in how many frames the server knows ahead (for its reads
and its window). Both need the page to stop counting a let-go frame as owed: a message saying so, or the next want.

## 3. "The list tells the server a jump from a scroll, for free"

**The server does not need to know.** For **order**, it serves the newest want's order: the jump's head is first in the
jump's want, the next frame ahead is first in a scroll's. For **dropping**, it lets go what the newest want no longer
names: after a jump that is the old frames, in a scroll it is the frames behind the window. The same code does both, in
`named` and `list` (**model**). It is the newest-*ask* rule that would need a jump signal, because without one it cannot
tell the fast scroll's starved near frames (still wanted) from a jump's old ones (not wanted). With the list the
distinction is implied by what is named; "for free" is true only in that sense, and nothing should be built on a flag.

## 4. "A frame read from disk and not yet handed to QUIC is a state of its own"

**The owner is right: `write-ahead.md` §1 lacked it.** Corrected on `claude/order-claims-write-ahead` (draft PR 937). Every
place a frame's bytes can be, file to page (**read**, `claude/release-v0`):

```
 file ──pread──▶ read buffers ──write_all_chunks──▶ quinn send buffer ──▶ UDP socket ──▶ network ──▶ browser ──▶ page queues ──▶ decoder
 (page cache)    P0r                              P1                     P2                         P3
```

| place | bound | who may overtake or drop there | what letting go wastes |
| --- | --- | --- | --- |
| P0 names only: page's unsent asks; asks channel and `in_hand` | page D_min 4 owed; channel 8, `in_hand` 8 (`ASKS_AHEAD`) | the page reorders freely; the server serves `in_hand` first come | nothing |
| **P0r read, not handed** | fill: 1 frame read ahead (`FillReader`) + the frame being written; asks: up to 3 (`TILE_SLOTS` − 1) + the one being written. At 2.15 MB: ≤ 4.3 MB / ≤ 8.6 MB | nobody: the loop writes in the planner's order and reads a new ask only between frames; an ask ends the fill and its read-ahead is abandoned (`settle`) | a disk read (usually the page cache); no network byte |
| P1 in quinn, unsent | the send window, 10 MB a session (quinn's default) | quinn sends by rank at packet granularity (requeue patch); a reset gives the bytes back | the bytes already sent of that frame |
| P2 socket and network | the kernel's send buffer (not read), cwnd | nobody | the bytes in flight |
| P3 browser and page | the browser's flow control (not read); the downloader's queues | the page's queues reorder by the want's place; a frame no longer near goes to the cache | nothing on the wire |
| WebSocket | one TCP stream: the writer, then the kernel's send buffer | nobody past the write | everything written |

The frame store reads by `pread` into pooled buffers (`frame_store.rs`, `read_path.rs`), never through a memory map: the
bytes in P0r are our copies, counted in the session's memory, while the kernel's readahead (`FILL_WINDOW`, 4 MiB) is
page cache and not ours.

**When are memory-driven drops needed, if the server is told only of bytes?** (**derived**) Only when what it has
written and not sent outgrows what it will hold: with today's page, four asks owed and a 10 MB window, one jump of 2.15 MB
frames leaves up to 8.6 MB paused in P1; a second jump before those drain (8.6 MB at the link's rate, 3.4 s at 20 Mbit/s)
fills the window and the new want waits for room again. So: needed with newest-first and paused frames, past one jump a
drain time on large frames; never needed on frames whose four owed fit many times in the window (under 0.5 MB), nor
under the list, which lets go of what is not named before memory is short. P0r needs none: it is bounded at four frames.

## For the owner, in plain words

You were right on two of the four. The page asks for images nearest first; it only looks as if it asks for the farthest
first because, while you scroll slowly through what is already loaded, the one image it is missing is the one at the far
edge. And there is a state we had left out: an image read from disk and waiting to be handed to the network library. It is
small (one to four images) and nobody can reorder it, so it costs at most one image's wait, but it belongs in the account
and is now in it.

Your rule, newest request first, helps the image you just asked for, but with the page as it is it hurts the ones asked
just before: while you scroll fast they are pushed back again and again, arrive long after you passed them, and keep
three of the page's four places busy, so the page then asks for one image at a time. And an image the server quietly
drops is never asked again. Add one thing, each request saying which view it belongs to with the still-needed ones named
again, and your rule works: same speed for the new image, nothing starved, nothing lost. Sending the whole list is the
same thing written once. In neither case does the server need to be told "this was a jump": what is named says it.

A fast scroll (each number one image's time on the link, in the order sent; you stop on 41):

```
today       … 37 38 39 40 41            41 waits 4: the four asked before it come first
newest      … 37 38 39 40 41            41 waits 1, but 28 29 31 stay owed and come 45 images later
named/list  … 37 40 41 39               41 waits 1; what you passed comes after, nothing left owed
```

A jump to image 90 (48–51 owed, no longer wanted):

```
today       48 49 50 51 90              90 waits 5
newest      51 90 … 48 49 50 later      90 waits 2: the page could not ask 90 until 51 landed
named/list  49 90 … 52–57 let go        90 waits 2: one written image finishes first, whole here; quinn would pause it
```
