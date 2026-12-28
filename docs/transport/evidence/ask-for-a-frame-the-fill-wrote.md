# An ask for a frame the fill has already written: which side sends it twice

**Question.** On the scheme's check visit the server sent 1.07× to 1.25× the series (*derived*,
[`../../app/evidence/scheme-check-stops-short.md`](../../app/evidence/scheme-check-stops-short.md) §Why the bytes slow:
results). Which side writes a frame twice when the page asks frames its own fill has in flight: (1) the page's
downloader, (2) the server, or (3) the check's trace alone, no reader's gesture?

Read 2026-12-28 by the worker of the row that asked it, from run 52200230052's logs and the source at `d88c05ddec`.

## The reading (*measured*, run 52200230052 at `524dc72cf`; behaviour only)

Fixtures: `dbts_a1` (56 frames, 67 812 443 B), iOS 27.2 simulator on one `xcode-27` runner (3 cores), the app's
scheme through the loopback relay, the check visit `check=1&trace=sawtooth`, 24 visits in 26 relay sessions. Rows:
[`../../app/evidence/scheme-check-stops-short/runs/52200230052-524dc72cf-ios27/host/`](../../app/evidence/scheme-check-stops-short/runs/52200230052-524dc72cf-ios27/host/)
(`relay.log`, `server.out`), counted by [`ask-for-a-frame-the-fill-wrote/twice.py`](ask-for-a-frame-the-fill-wrote/twice.py).

* **Every frame sent twice is one the fill had written and the page then asked: 181 of 181.** Each session opens one
  fill, `stream_frames 0..55` (two sessions of visit 9's redial open none), and the page asks up to 54 frames by name. The server's own count (`session reads`,
  `fill_misses`) says its fill wrote frames `0..k-1`, k from 9 to 19, before an ask ended it; the frames the relay
  carried twice are exactly the asked ones under k (session 1: k = 11, frames 2 to 10 twice). 19 asked frames under
  k came once, the fill's copy cut or the ask's never sent (sessions 2, 9, 15, 17 to 19, 21).
* **The page asks first and the fill's copy comes after.** Session 1: the page asks frames 2 to 5 at .683, after the
  head of frame 2 at .499; the server writes the ask's frame 2 at 26.551 (`ask written`), while the fill's copies of
  frames 5 to 10, written earlier and ranked below every ask, reach the relay 10 to 15 s later (140.473 to 147.007).
* **Why the fill was k frames ahead.** A fill frame's write returns once quinn holds its bytes
  (`link.rs` `send`, `write_frame`), so the fill's loop writes into quinn's send buffer far ahead of the wire, and
  the planner sees the ask only between two of those writes (`planner.rs` `next`). The ask then ends the fill
  ([`../../WIRE.md`](../../WIRE.md) §An ask during a fill) and is served as a new stream, though the fill's stream for
  that frame is still queued.

**Verdict: the server's (2).** It writes an asked frame again while the stream it wrote it on is unacknowledged and not
stopped. The page's ask is the documented way to move a frame ahead of the fill (`downloader.js` `askFor`, "Still
owed by the fill: to the wire"); it cannot know what the server has queued, and PR 774's `owes` guards a different
case (a fill issued while one of its run is in flight), which this branch's base has. Not (3): the sawtooth trace is
a reader scrolling the series while it loads, and any ask for a frame the fill has queued pays the same.

## The fix (`971ad2cd40`)

An ask for a frame whose fill stream the peer has not yet all acknowledged ranks that stream as an ask's and writes
nothing (`link.rs` `Media::ranks_up`, the serve's first step in `pipeline.rs`); the frame is not read again either. A
stream that the peer has acknowledged or stopped is forgotten, so an ask after it is served as before. It relies on
the quinn-proto patch that moves a stream when it is ranked ([`ask-behind-fill-headers.md`](ask-behind-fill-headers.md)).
WebSocket sessions are unchanged.

Test: `an_ask_finishes_ahead_of_the_fill_queued_before_it` (`server.rs`) now also lets every datagram through after
the ask and counts each frame once, 64 streams for 64 frames. It fails with the rank-up disabled ("frame 63 carried 2
times, 65 streams in all") and with the rank-up skipping the write but not re-ranking ("frame 63 was not among the
frames the first datagrams carried"), on a cloud container.

## The count rerun (protocol, 2026-12-28, pushed before the run)

**Decision.** Whether the fix stands in this branch as the product's behaviour.

* **Arms.** `base`, the server at `d88c05ddec`; `fix`, the server at this branch's tip. Same page, relay, runner,
  simulator; the server restarted for each visit on the same port and certificate.
* **Order.** 12 pairs; each pair's order from `random.Random(20261227 + pair)`; 24 check visits
  (`check=1&trace=sawtooth`), the scheme.
* **Counted per visit.** Frames the relay passed twice (`twice.py`); the server's bytes over 67 812 443 B (each path
  session's last `sent_bytes` in the visit); the page's frames received; the server's `ask ranked up` lines.
* **Predictions (*theory*).** `base`: 5 to 12 frames twice a visit, 1.07× to 1.25×, as in 52200230052. `fix`: 0 to 2
  twice a visit (an ask that reaches the server after the relay acknowledged the fill's copy is served again), at most
  1.04×, and as many `ask ranked up` as `base` has frames twice. Both 56 of 56.
* **Outcomes.** A: `fix`'s median twice under a quarter of `base`'s and no `fix` visit short where its pair's `base`
  is whole: the fix stands. B: `fix`'s median at least half of `base`'s: the reading above is wrong, the fix is
  withdrawn and the page corrected. C: a `fix` visit short or waiting on a ranked-up frame where `base` is whole: the
  fix is withdrawn and the lost frame read. Anything between A and B is reported as it is, no verdict.
* **Limits.** Behaviour only: no time from the simulator is an iPhone's, and no wait is compared.
