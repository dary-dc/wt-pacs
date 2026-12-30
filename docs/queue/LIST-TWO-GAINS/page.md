<!-- The evidence file docs/design/evidence/list-two-gains.md on claude/list-two-gains at 8912d8c77, copied here as the row's page; its relative links resolve on that branch. -->

# The list and the shallow buffer, each without the other

*Question:* what does each of the two gains of `docs/queue/LIST-DESIGN/page.md` (draft 3, `claude/work-ledger`) §5 give
without the other, by gesture and link? *Decides:* whether they go in together or apart, and which bound the list needs.
Then the two ways of §4 to write a frame again, *acknowledged* and `again`. Written 2026-12-30 on `claude/list-two-gains`
(from `claude/list-finish-or-cancel` `b309ed7152`). Labels: **read** (code, rows), **sourced** (quoted), **theory**,
**derived**, **model** (the stand-in of [`list-losses-traced.md`](list-losses-traced.md) §2: an order, never a reader's time).

The four arms of §5, and one for reference:

| arm | the page | the server writes the next frame while |
| --- | --- | --- |
| **T**, today | asks, at most four owed, and the fill of a run (`downloader.js` `serveWant`) | always: what is asked is written at once, as far as quinn's send window |
| **T+shallow** | as T | quinn's unsent bytes are under L = 64 kB; a message does not end the wait |
| **list+4**, the list alone | the list (`sendWant`) | under four frames are written and not acknowledged whole, as today's four asks; §4 otherwise (first written first sent, a message only replaces the list, finish, `again`) |
| **S**, the spec | the list | quinn's unsent bytes are under L = 64 kB (§4 whole) |
| *list, unbounded* | the list | always, as far as the send window (the earlier `S+deep`) |

## 1 · Theory: what is ahead of the stop's frame

*Ahead* is what the link carries before the stop's frame: frames written before it and not landed. A frame is 2.08–2.20 MB
(`dbts_b1` padded), 0.86 s at 20 Mbit/s (r40, r150) and 0.17 s at 103 (c725). **Theory**, from the rules and the model's
code, written before any run of this page:

* **T.** The page bounds today, not the server: it owes at most four asks, and asks a frame only when one lands. Every
  frame asked is written and none is withdrawn, so at a stop the owed asks are ahead, up to four, in the order asked.
* **T+shallow.** The same four owed asks are still ahead: the shallow buffer holds them in the server instead of in quinn,
  but first asked is still first written. It changes something only where the server has written what was not asked
  one by one: **the fill**, a run written whole when nothing is owed. There the shallow buffer writes one frame ahead of
  the link instead of the send window's three to four, so a scroll during the opening fill passes fewer written frames,
  and fewer are asked again while their fill copy is on its way (today's double send,
  [`fill-frame-asked-in-the-page.md`](../../transport/evidence/fill-frame-asked-in-the-page.md) on `claude/fill-frames-twice-release`).
* **list+4.** At most four frames written and not acknowledged: at a stop those are ahead, as T's four owed asks are.
  The server writes the next when an acknowledgement frees a place; T's page asks the next when a frame lands, and that
  ask reaches the server when the acknowledgement does (both one way after the landing). Both take the first frames of the
  page's same order (`controller.js`'s misses). **So list+4 should equal T on every 2 MB gesture, on every link** — the
  owner's prediction. It would not: (a) where T's fill writes a run past four (the opening, NORMAL after rest), list+4
  writes four; (b) on small frames, where four frames are under the link's bytes in flight (r150: 2 500 B/ms × 150 ms =
  375 kB against 4 × 50 kB; c725: 12 875 B/ms × 26 ms = 335 kB, more with its queue), list+4 leaves the link idle and T's
  fill does not; (c) a frame acknowledged is not yet landed by one way, so list+4 frees a place one way later than a
  landing would: nothing, since T's ask takes that same way to arrive.
* **S.** Ahead is the frame being written when the stop's list arrives (finish), at most L besides, and what the network
  holds: under the congestion window. At r40 and r150 the window is 0.29 and 0.53 MB, a quarter frame: about one frame
  ahead, half of it on average. **At c725 under Cubic** the window (11 MB) is over the send window (8 MB fitted), so
  everything written is in flight at once and L never binds ([`list-losses-traced.md`](list-losses-traced.md) §4): ahead is
  the send window, about four frames, one more than T's.
* **With the network queue short, as `bbr-bound` keeps it** (bottleneck queue p50 51 ms, p99 55, on the `deep` 725 ms link,
  **measured**, `docs/queue/CONTROLLERS-SAME-START/page.md` on `claude/work-ledger`): the window is about rate × (26 + 51) ms,
  0.99 MB at 103 Mbit/s. T, T+shallow and list+4 keep their four frames ahead (quinn queues the rest in its buffer, in
  order); S keeps the frame being written and under 1 MB in flight, about 1.5 frames. The frame c725 lost under S goes.

By gesture (2 MB frames, the rows' cells, `lab/want-message/run.mjs` CELLS; frames ahead of the stop's frame, **theory**):

| gesture | T | T+shallow | list+4 | S, r40 r150 | S, c725 Cubic | S, c725 short queue |
| --- | --- | --- | --- | --- | --- | --- |
| NORMAL, TURN-CLOCK | 0 (held) | 0 | 0 | 0 | 0 | 0 |
| RUN, FLICK | up to 4 passed frames | = T | = T | about 1 | the send window, T + 1 | about 1.5 |
| JUMPS | 3 (the jump to 25 behind 31, 29, 32) | = T | = T | about 1 | T + 1 | about 1.5 |
| BURST | up to 4 | = T | = T | about 1 | T + 1, where not held | about 1.5 |
| a scroll during the opening fill | the fill's written frames, and some sent twice | fewer, one or two | ≤ 4, none twice | about 1, none twice | the send window, none twice | about 1.5, none twice |

**What it decides (theory):** the shallow buffer gives nothing alone on today's asks but at the fill, since the page
already bounds them at four; it gives its gain through the list, which writes one frame at a time from a known order.
The list alone equals today. So they go in together, and the bound the list needs is L where the controller keeps the
network queue short; under a controller that floods the queue, only a bound on what is in flight (four frames, or the
send window) holds what is ahead.

## 2 · Predictions, written before any run of this page

On the model of `claude/list-finish-or-cancel` with the arms above, the cells of `run.mjs`, the links r40, r150, c725 and
**c725q** (c725 with the window held at 0.99 MB, srtt 77 ms: the short queue), and one cell more, **OPEN-SCROLL**: from the
dial, the reader steps 1, 2, … 8 every 215 ms from 300 ms, 2 MB frames, nothing held.

1. **list+4 = T** within 5 % or one frame's time, whichever is larger, on the stop of every 2 MB gesture cell on r40, r150
   and c725. *Refuted by* a cell outside it.
2. **T+shallow = T** within the same on every gesture cell but OPEN-SCROLL; on OPEN-SCROLL, fewer frames landed twice.
   *Refuted by* a gesture cell outside it, or as many twice.
3. **OPEN-SCROLL under T** lands at least one frame twice at r40 and r150 (today's double send, which the model must show,
   or it proves nothing of it); every list arm lands none.
4. **S under list+4** by at least one frame's time on RUN, FLICK, JUMPS at r40 and r150; **over** it at c725 by up to one
   frame (the send window); **under** T and list+4 at c725q by at least one frame on FLICK and JUMPS.
5. **SMALL:** list+4 leaves the link idle with a frame to write (the model's promise-2 count over 0 ms) at r150 and c725.
6. **Acknowledged against `again`** (§4 of the spec): with the page seeing a frame when it lands (0 ms), the two give the
   same stops and none twice. With the page seeing it *later* than the browser acknowledges it (§5), *acknowledged* lands
   frames twice on FLICK and BURST (lists every 16 or 30 ms) and `again` none; neither leaves a frame never sent in these
   gestures, whose page names every frame it lost in `again`.

## 3 · The model's changes for this page (before any run)

In `lab/want-message/model/`: the limit may count frames written and not acknowledged (`limit: { frames: 4 }`); the
limit may hold today's asks too (`T+shallow`); a rule `twice: "acked"` (a frame skipped while in quinn, forgotten once
acknowledged whole); a link may delay each acknowledgement (`ackDelay`) and the page's sight of a landed frame (`seen`);
the link `c725q`; the cell `OPEN-SCROLL`.
