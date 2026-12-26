# ORDER-CLAIMS-CHECK, reviewed

*ORDER-CLAIMS-CHECK-REVIEW, 2026-12-26, blind (this session wrote none of the work), as §Reviews of
`docs/queue-measure-2026-12-22.md`, and as an advocate for the owner's design as they stated it: the server always
serves the newest ask first, drops what it has not written, lowers or removes what it has.*

Read: the page `docs/queue/ORDER-CLAIMS-CHECK/page.md` (`201570440`); `claude/order-claims-check` `18e141cd9` (draft PR
936 into `claude/release-v0`); `claude/order-claims-write-ahead` `f7602318a` (draft PR 937 into `claude/list-bounded`);
against `client/transport/downloader.js` (`serveWant`, `ask`, `fail`, `owedAsks`, `watch`),
`client/transport/ts/frame-session.ts` (`requestFrame`, `frame_error`), `client/view/store.js` (`want`),
`server/src/media/read_path.rs` (`TILE_SLOTS`, `FillReader`), `docs/WIRE.md` (§FOD messages) at `claude/release-v0` `f238db911`.

**Fixtures and limits** (the check's, unchanged): one 120-frame series, a 24-frame window, D_min 4, a tick one whole
frame on the wire, no round trip, no loss, no WebSocket; the page's controller and store real in every arm, its
downloader real for `ships` and `newest`, modelled for `named` and `list`. **Behaviour and order only; nothing timed.**

## Rerun

* `node client/transport/ask-order.test.mjs`: passes (three claims in one script). `downloader.test.mjs`: passes.
* `lab/ask-order/trace.mjs` for the four rules × written 4, 2, 1: twelve rows, identical to `lab/ask-order/rows.jsonl`
  once keys are sorted.
* Mutants redone, each killed: the store sends its whole order (1 check fails); `owedAsks` counts only wanted frames
  (2); the stall watch counts from the oldest owed ask (3). Two of mine, each killed: the batch of asks sent farthest
  first (1); the farthest unsent asked instead of the nearest (1).
* Gate: `scripts/gate.sh --quick` on PR 936 merged onto `claude/release-v0` (`ec1828200`, scratch) stops at its
  prerequisites (no `client/transport/wasm/pkg/transport_wasm_bg.wasm`; no `wasm-pack` here, and a worker installs
  nothing). Run by hand on that tree: the comment budget, both node tests and the line-doc size step pass. CI did not run.
* Nothing outside the brief changed: PR 936 adds a test, `lab/ask-order/`, an evidence file, one gate line and the line
  doc; PR 937 touches only `write-ahead.md` §1.

## Claims against the code

* **(1) holds.** `serveWant` sends `unsent.slice(0, askDepth − owed)` of the want in its order (**read**); the steady scroll
  asks only the uncovered edge frame. The counts (4/4, 6/24, 1/24; 48 of 52 farther than every owed) recompute.
* **(3) holds**, as theory: in the `named` and `list` models one rule (the newest want's order, let go what it no longer
  names) does both a scroll and a jump.
* **(4) holds.** P0r's bounds read true: `TILE_SLOTS` = 4 (3 ahead + the one being written), `FillReader` one ahead,
  `ASKS_AHEAD` 8; `pread` into pooled buffers. PR 937's table is the code's.
* **(2) holds in its verdict, not in its numbers.** See B1.

## Findings

**B1 (blocker). The jump in §2 is one form of a jump, and the one that flatters the owner's rule as it stands.** The
fixture jumps ten ticks after the fast scroll, with four asks still owed, so the page sends one ask per landing and
`newest` serves each at once: 2 ticks against 5. A jump from rest, nothing owed, is the common one: the page then sends
four asks in one pass (90, 91, 89, 92); newest-first serves them backwards (92 first), and every landing sends one more
ask, newer than the head, which overtakes it again. The reader's frame 90 waits **24 ticks against 1 for `ships`,
`named` and `list`** (**measured**: the trace with the still part lengthened from 10 to 40 ticks, written 4; the
excerpt below). So the page's "jump 2 against 5", the summary's
"the same gains", and the plain prose's "your rule helps the image you just asked for" are true only with asks owed at
the jump. The verdict stands and grows stronger: with one frame an ask, newest-first needs the want's number (or the
list) for the jump too, not only for the starved near frames. The fix row adds the jump from rest to the trace, the test
or the evidence's table, and corrects §2, its table, the summary line and the plain prose.

```
STILL=40: the trace with `await run(10)` after the fast scroll made `await run(40)`; `newest 4 --trace`, the jump
100  want    at 90: 90 91 89 92 93 94 88 95 …
100  ask     90, 91, 89, 92
101  arrived 92   ask 93
102  arrived 93   ask 94
103  arrived 94   ask 88
 …   each landing asks one more, served before 90, 91, 89
                  jump.last: ships 1, newest 24, named 1, list 1 (with 10 still ticks: 5, 2, 2, 2, as the page has)
```

**m1. "The same gains" holds at the fast scroll's last stop only.** At the stops the reader passes, `named` and `list`
wait up to 7 ticks where `newest` waits 1 and `ships` 4 (the trace's `fast.longest`, written 4): `named` and `list`
serve the want nearest first, so a passed frame waits behind the ones ahead. Passed stops matter less than the last one;
the table should say which stop it counts.

**m2. The drawn examples do not match the trace.** The fast scroll stops on 40, not 41 (10 steady steps + 30 fast). In
the jump, `named` lets nothing go (no `dropped` line at the jump); "52–57 let go" is not in the rows. The fast-scroll
line for `named/list` ("37 40 41 39") is not an order the trace sends. Redraw from `--trace`.

**m3. "A dropped ask is never asked again" covers a silent drop only.** The wire already has a refusal,
`{"op":"frame_error"}` (`docs/WIRE.md`), which ends the ask's waiter (`failWaiter`); today's page then calls
`fail(index, reason)` with `lost` false, so the frame is withheld for the session (`controller.js`: "a `lost` one owed
again, wanted after a pause"). A server that drops with a word is therefore no repair with today's page either, but a
page that treats a "superseded" refusal as `lost` would re-want it after a pause (**theory**, not tested). LIST-PROPOSAL
may weigh it against the want's number.

**For the owner's design (the advocate's note, not a finding).** The page models "lowers" and never "removes" a written
frame; removing (a reset) frees quinn's window but, with today's page, fails the frame the same way as m3, so it changes
nothing here. One one-line page change helps the rule as stated: sending each batch of asks farthest first makes the
newest the nearest. With it the jump from rest waits 1 tick and the fast scroll's stops 1 (**measured**, the same trace,
`serveWant`'s loop reversed, then reverted), but the near frames asked before still starve under each newer ask. So the
page's smallest repair, a want's number with owed asks named again, stays the smallest that repairs both.

## Verdict

One blocker, three minors. The fix row and its review are appended to `docs/queue-measure-2026-12-22.md`:
ORDER-CLAIMS-CHECK-FIX, ORDER-CLAIMS-CHECK-FIX-REVIEW. Not ready to merge: PR 936 and PR 937 wait for the fix's review
(PR 937 itself is right as it stands).

## For the owner, in plain words

The check was right on what it set out to show: the page asks for the nearest image it has not asked yet, the server does
not need to be told "this was a jump", and the missing state between the disk and the network library is real and now
written down. Its verdict on your rule also stands: with one image per request, "newest request first" starves the
images asked just before.

But it tried a jump only in one situation, right after a fast scroll, when the page still had four requests out. In the
usual jump, from rest, the page sends four requests at once; serving the newest first serves them backwards, and each
image that lands triggers one more request that again goes ahead of the one you jumped to. In the check's own model your
image waits 24 image-times instead of 1. So your rule needs the same small addition there too (each request saying
which view it belongs to, or the whole list), and with it the jump is as quick as today's. The page has to say this
before the list proposal leans on it.
