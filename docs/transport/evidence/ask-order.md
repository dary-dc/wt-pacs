# In what order does the page ask, and what would a server that serves the newest ask first do with it?

*Read from the code at `claude/release-v0` `f238db911` and run on it, 2026-12-25, by a session that wrote none of the
code read. Nothing timed: a tick is one whole frame's time on the wire, in a model of the server.*

## What runs

[`lab/ask-order/trace.mjs`](../../../lab/ask-order/trace.mjs) drives the page's **real** `Controller` and `FrameStore`
(`client/view/`) and, for the two rules the page can speak today, its **real** downloader (`client/transport/downloader.js`)
over a fake session, through one reading: an opening on frame 0, ten steps one frame every two ticks, thirty steps three
frames a tick, ten ticks still, then a jump to frame 90. Series of 120 frames, memory window 24 frames (*nearby*), D_min 4.
`--trace` prints each want's misses in order, each ask and each fill as sent, and each arrival.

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
| jump | 24 | 1 | 21 | 3 (the old asks no longer wanted) |

Ticks the reader waits where it stops (**model**; `last` is the final stop of the gesture), `written` 4
([raw rows](../../../lab/ask-order/rows.jsonl), all three depths):

| rule | steady | fast scroll's last stop | jump | frames sent no longer wanted at the jump | asks dropped |
| --- | --- | --- | --- | --- | --- |
| ships | 0 | 4 | 5 | 4 | 0 |
| newest | 0 | 1 | 2 | 4 | 0 (1–2 at `written` 2, 1) |
| named | 0 | 1 | 2 | 4 | 0–3 |
| list | 0 | 1 | 2 | 4 (1 at `written` 1) | 6–19 (none written) |

## Verdict, its scope

1. The page asks the **nearest frame it has not asked**, D_min at a time (`serveWant`: `unsent.slice(0, askDepth − owed)`
   in the want's order). The newest ask is the farthest *wanted* only where a step uncovers one frame: the steady
   scroll inside a held window, 4 of 4. It is farther than every ask *still owed* in 48 of 52 asks, because what is
   nearer was asked before it.
2. With today's asks, `newest` cannot help a jump by itself: four old asks owed block the page's next ask until one
   lands (tested), and in the fast scroll it starves the three nearest owed frames (28, 29, 31 in the trace) behind
   every newer ask, which keeps three of the four places owed and the page at one ask on the wire. An ask dropped
   unwritten is asked again by nobody: the page never re-asks a frame owed while other bytes arrive (tested).
   `named` and `list` give the jump what `newest` gives it, without the starving and without silent drops.
3. No rule here needs to know a jump from a scroll: `list` and `named` serve the newest want's order and drop what it no
   longer names, the same code for both gestures.

*Scope:* the order of frames, one reading, the model's server; no time on any link, no memory, no WebSocket.
