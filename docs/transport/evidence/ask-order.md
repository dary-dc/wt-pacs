# In what order does the page ask, and what would a server that serves the newest ask first do with it?

*Read from the code at `claude/release-v0` `f238db911` and run on it, 2026-12-25, by a session that wrote none of the
code read. Nothing timed: a tick is one whole frame's time on the wire, in a model of the server.*

## What runs

[`lab/ask-order/trace.mjs`](../../../lab/ask-order/trace.mjs) drives the page's **real** `Controller` and `FrameStore`
(`client/view/`) and, for the two rules the page can speak today, its **real** downloader (`client/transport/downloader.js`)
over a fake session, through one reading: an opening on frame 0, ten steps one frame every two ticks, thirty steps three
frames a tick, ten ticks still, a jump to frame 90 with four asks still owed, then sixty ticks still, nothing owed, and a
**jump from rest** to frame 60 (*added 2026-12-26*). Series of 120 frames, memory window 24 frames (*nearby*), D_min 4.
`--trace` prints each want's misses in order, each ask and each fill as sent, and each arrival; each row gives the asks
owed as each gesture begins (`owedAtStart`).

The server is a **model**, four rules, each with `written` frames handed to QUIC ahead of the wire (4, 2, 1):

* **ships**: `planner.rs` and `link.rs` as built: asks in arrival order, above the fill; an ask ends the fill.
* **newest**: the newest ask first; asks not yet written are dropped when a newer one arrives; written ones go below it.
* **named**: the page keeps D_min asks named, each new want naming them again; the server serves the newest want's
  order and drops the unwritten asks it no longer names. Page side modelled.
* **list**: the page sends each want's misses whole; the server serves them in order, drops what is unwritten and no
  longer named, and ranks what is written and no longer named below. Page side modelled.

**Limits.** No round trip: an ask reaches the server in the tick it is sent, so a page that keeps one ask on the wire
costs nothing here and a whole round trip a frame on a real link. A written frame is sent whole once begun (quinn, as
patched, pauses one at packet granularity: `write-ahead.md` §1). One reading, one series size, no loss.

[`client/transport/ask-order.test.mjs`](../../../client/transport/ask-order.test.mjs) pins the page's three facts below in
the gate, each test mutated.

## Results

Asks against the want they were sent under (**measured** on the real page, `ships`; the page sends the same under `newest`):

| gesture | asks | farthest frame wanted | farther than every ask still owed | nearer than an owed one |
| --- | --- | --- | --- | --- |
| opening | 0 (one fill, 0–23, rides the dial) | — | — | — |
| ten steady steps | 4 (steps 1–6 want nothing) | 4 | 4 | 0 |
| fast scroll, then still | 24 | 6 | 23 | 1 |
| jump, four asks owed | 24 | 1 | 21 | 3 (the old asks no longer wanted) |
| jump from rest, none owed | 24 (the first four in one pass: 60, 61, 59, 62) | 1 | 24 | 0 |

Ticks the reader waits where it stops (**model**), `written` 4, then 2 and 1 where they differ
([raw rows](../../../lab/ask-order/rows.jsonl)). *Last stop* is the gesture's final stop (`last`); *passed stops* the
longest wait at a stop the reader passed in the fast scroll (`longest`), not counting stops never held:

| rule | steady | fast scroll's last stop | fast scroll's passed stops | jump, asks owed | jump from rest | frames sent no longer wanted at the jump | asks dropped at the jump |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ships | 0 | 4 | 4 | 5 | 1 | 4 | 0 |
| newest | 0 | 1 (2, 2) | 1 (2, 2), 3 never held (2, 2) | 2 (3, 3) | **24 (24, 1)** | 4 (3, 2) | 0 |
| named | 0 | 1 (2, 2) | 7, 1 never held (13, 8) | 2 | 1 | 4 (2, 1) | 0 (2, 3) |
| list | 0 | 1 (2, 2) | 7, 1 never held (13, 8) | 2 | 1 | 4 (2, 1) | 6 (8, 9), none written |

*Corrected 2026-12-26.* This table had one jump, the one with four asks owed, and gave it as *the* jump; and it did not say
which stop of the fast scroll it counted. The jump from rest is the common one (**theory**: a reader who stops to read
leaves nothing owed), and there `newest` is far worse than what ships. Under `newest` at `written` 2 and 1 the page
begins the jump from rest with 1 and 2 asks still counted owed: asks the server dropped in the fast scroll, never answered.

## Verdict, its scope

1. The page asks the **nearest frame it has not asked**, D_min at a time (`serveWant`: `unsent.slice(0, askDepth − owed)`
   in the want's order). The newest ask is the farthest *wanted* only where a step uncovers one frame: the steady
   scroll inside a held window, 4 of 4. It is farther than every ask *still owed* in 72 of 76 asks, because what is
   nearer was asked before it. From rest the page sends D_min asks in one pass, in the want's order: 60, 61, 59, 62
   (pinned by the test's *the first four asks are the want's first four*).
2. With today's asks, `newest` hurts the common jump and helps only the other. From rest it serves the batch of four
   backwards (62 first), and every landing sends one more ask, newer than the head, which overtakes it again: the head,
   60, waits 24 ticks against 1 for `ships`, `named` and `list` (`written` 4 and 2; 1 at `written` 1, where the head is
   handed to QUIC before the newer asks arrive and is sent whole, which quinn as patched would not do: **theory**).
   With four asks owed, four old asks block the page's next ask until one lands (tested), and then `newest` serves the
   jump's head next: 2 ticks against 5. In the fast scroll it starves the three nearest owed frames (28, 29, 31 in the trace) behind
   every newer ask, which keeps three of the four places owed and the page at one ask on the wire. An ask dropped
   unwritten is asked again by nobody: the page never re-asks a frame owed while other bytes arrive (tested).
   `named` and `list` give both jumps and the fast scroll's last stop what `ships` or `newest` gives at best, without the
   starving and without silent drops; at the stops the reader passes they wait longer (7 ticks against `ships`' 4 at
   `written` 4), because they serve the want nearest first and a passed frame waits behind the ones ahead.
   *Corrected 2026-12-26:* this point said `newest` gives a jump 2 ticks against 5, true only with asks owed at the jump.
3. No rule here needs to know a jump from a scroll: `list` and `named` serve the newest want's order and drop what it no
   longer names, the same code for both gestures.

*Scope:* the order of frames, one reading, the model's server; no time on any link, no memory, no WebSocket.
