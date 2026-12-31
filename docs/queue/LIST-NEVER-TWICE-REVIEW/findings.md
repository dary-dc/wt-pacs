# LIST-NEVER-TWICE-REVIEW: findings

Blind review, 2026-12-31, of `docs/queue/LIST-NEVER-TWICE/page.md` and its `check/` (ledger, at `19b3fa6145`), by a
session that wrote none of it, against its brief in `docs/queue-list-2026-12-30.md` and the code it cites at
`claude/ordered-list` `2b7c5af0da`. Fixtures: the page's checker (3 frames, 3 views, 3 moves, 1 loss, 1 new connection,
2 frames on their way; wider: 4, 2, 1, 3) and LIST-SIMPLEST-SERVER's model rows (`dbts_b1`'s ~2.14 MB and 50 KB frames,
r40 r150 c725 c725q), run in a cloud container: orders and byte counts only, never a reader's time. Nothing built; no
phone, browser or lab host. My checker is [`orders_rev.py`](orders_rev.py): the page's `orders.py` with four ways and one
event added, every original way unchanged.

**Verdict: does not hold yet, two blockers, each one rule of the page's pseudocode; the answer (a field, or a new
connection) and the recommendation stand.**

## What holds

* **The checker reruns exactly** (rerun): `python3 -I orders.py` gives `results.txt` byte-identical (1 min 48 s), and
  `WIDER=1 … build 7-forget R-redial 6-count` gives `results-wider.txt` byte-identical. Every state count and verdict in §3's
  table matches; the seven faults put back are each caught as written.
* **The model's counts** (recomputed from `LIST-SIMPLEST-SERVER/model/rows.jsonl`, arms `leftout` = 3a, `forget` = 7):
  over the 288 rows without loss, 3a writes 131 twice, 7 writes 60, all in TURN-CLOCK on c725 and c725q; 3a's AWAY-BACK
  share is 71 (6 + 6 + 6 + 6 on r40 and r150, 25 + 18 on c725, 4 on c725q); waits and `stuck` identical in all 576 paired
  visits. §1's per-run figures hold: 1 twice at 1.07 in every AWAY-BACK-100 and -300 run on r40 and r150, 3 to 5 at 1.19 to
  1.34 on c725, 0 or 1 on c725q, 0 in every AWAY-BACK-SMALL run.
* **§4's arithmetic** (derived, redone): r40 BDP 100 KB, 3 doublings from 14.72 KB, 197 KB unsent = 79 ms, + 80 ms;
  r150 BDP 375 KB, 5 doublings, 1 419 KB = 0.57 s, + 300 ms; c725q 335 KB, 5, 1 221 KB = 95 ms, + 52 ms. All right.
* **Reading** (read at `2b7c5af0da`): `docs/ARCHITECTURE.md` l. 1423, the cold open, verbatim; `downloader.js` `keep`
  (l. 841, "A frame is kept once its decode did not fail"), `again` → `bytesAgain` (l. 801, 825), `perDecoder: 2` (l. 28),
  `sendList`'s early return on `owed` (l. 618).
* **§2.3's extension is sound** (theory): the page cannot tell written from not written, so naming until landed sends
  unwanted frames and naming once begun leaves the gap; the checker shows both.
* **The simpler form was looked for**: 7′ folds the build's `request_frame` into the list as a cleared bit rather than a
  forced write, which is what removes the build's `unwanted`; I found nothing smaller with a field. B as written is the only
  way without one among those tried.

## Blockers

**B1. A frame that fails on its way is never sent again, under A and under B** (checked, `CUT=1 python3 -I orders_rev.py
7-forget R-redial`): `move to (2,) / redial / arrive list (2,) / write 2 / cut 2` → "wants [2], nothing more will come",
both. The page's rules forget or re-dial only for "a frame it had"; the checker has no event for a frame lost before it
lands, so §3 does not see it. The event is real (read, `docs/WIRE.md` l. 33–36 at `2b7c5af0da`): "The server drops the rest of that
frame, counts it served (a fill goes on past it), and serves the session on; a client that still wants the frame asks
again. A client stops a media stream when it cannot read an envelope there: it fails that frame with the reason
(`invalid frame length N`, or truncated)".
Today that ask is `request_frame`, which ORDERED-LIST-ONLY-BUILD removes; its bit stays set. §1's table lists "a stream
the page stopped" among frames lost *after* landing; it never landed. *Fix:* one page rule, the frame failed on its way is
treated as had: A puts it in `forget`, B re-dials. Checked: `rev:7-forget+cut` holds (35 262 states; wider 589 926),
`rev:R-redial+cut` holds (10 619; wider 57 049). A server rule (clear the bit on `STOP_SENDING`) was not checked and misses
a stream already finished by the server.

**B2. `forget` must be sent once for each time a frame is let go, which the pseudocode does not say** (checked). "On
needing again a frame it had (… evicted): add it to forget" read at the moment the reader needs the frame again also fires
on a jump away and back while the copy that `forget` asked for is on its way: `rev:7-forget-deferred-every` (every listed
frame once had and not held goes in `forget`) finds **twice** and **held**. Read as the checker does (at the loss, "send
at once"), it costs a list for every eviction, which on a device without a store is a list for every landing past the
memory window, against "few messages". *Fix:* the page keeps the frames let go since their last `forget` (a set, cleared
as each is named), and puts in `forget` those the list names: `rev:7-forget-deferred` holds (26 777 states; wider
331 611). The table's page state for 7′ is then that set, not "none"; and `forget` is non-empty in the lists of a return,
which still leaves it empty in nearly every list.

## Minors

* **m1.** §1 puts "the cache, else the wire" in quotation marks, labelled read; no such text is at `2b7c5af0da` (it is
  `bytesAgain`'s behaviour, l. 826–828). Paraphrase without quotation marks.
* **m2.** §4's doubling per round trip is a slow start's; the product's server runs a BBR-based controller
  (`server/src/transport/loss_bound.rs`, `BbrConfig`, read), whose startup is of the same order (theory). Say so beside the
  limits; the figures stay "about".
* **m3.** §3's list of events says "1 frame lost on the page after it landed" as the only loss; with B1 the cut on its way
  joins it, and the *Fixtures and limits* paragraph should name it.

## Fix rows

LIST-NEVER-TWICE-FIX and LIST-NEVER-TWICE-FIX-REVIEW, appended to the queue file; ORDERED-LIST-ONLY-BUILD now also needs
LIST-NEVER-TWICE-FIX-REVIEW done.

## For the owner

The page's answer is right: lists alone cannot keep both promises, and the smallest addition is the `forget` field, with a
new connection as the way without one. I reran its checker and its model figures and got the same results, and I found no
simpler design. But two of the page's rules, as written, would let the build go wrong. First, a frame can fail on its
way, for example when its stream arrives cut short: the page drops it, and since the server has ticked it and the page only
"forgets" frames it actually received, nobody ever sends it again. The fix is one line: treat a failed frame like a
received one and put it in `forget` (or re-dial, in the no-field option). Second, the page must put a frame in `forget`
once each time it lets the frame go, not every time it wants it: otherwise a jump away and back while the replacement copy
is travelling sends it twice, which is the very thing this work was meant to stop. With both rules, the checker finds no
order of events that breaks it. Nothing was built or run on a real link.
