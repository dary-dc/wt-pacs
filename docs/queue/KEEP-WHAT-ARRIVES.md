state: done
started: 2026-12-10 21:30 UTC
heartbeat: 2026-12-10 21:33 UTC
by: RRLqB65u
outputs: this status file (read only: nothing built, moved or run against the host; no branch, no PR); docs/lines/client.md one entry
## Resume
Done. The review reads this file against `claude/release-v0` `95c78e0e9`.

## Result

Code read at `claude/release-v0` `95c78e0e9` (`client/transport/downloader.js`, `ts/frame-session.ts`, `cache.js`,
`client/view/store.js`, `controller.js`, `view-worker.js`, `client/transport/consumer.js`, `client/viewer/viewer.js`). Labels:
**read** (the code, file and function named), **source** (a document, quoted), **theory**, **derived**, **measured**.
Not read: the WASM transport (`client/transport/wasm`; the product's default is the TS session, `DEFAULT_TRANSPORT`) and the
level series' `parked` rests.

### 1. What happens to a frame that arrives after it left the want

The want moving (a jump, a step, the window sliding) replaces the downloader's `order` and nothing else (`setWant`: "A
want replaces the order and nothing else: what is owed stays owed"). What then happens to a frame still on the wire depends
on how it was asked and when it lands, not on the mode (**read**):

| the frame | where it lands | fate | code |
| --- | --- | --- | --- |
| an **ask** (on demand's only kind; a jump's head in every mode) that left the want | its waiter, always | decoded, handed to the store, kept like any frame; its coded copy written to the cache after the decode | `ask` → `arrived` → `landed` → `inHand`; `keep` → `toCache` |
| a frame of the **ended run** landing **before** the jump's ask lands | the old fill's `onFrame` (the session still holds that fill: no new run is issued while asks are owed) | its record is still `wire`, so decoded and kept as above; decoded last, after the want's frames (`serveKept` ranks frames outside the want after it) | `landed` |
| a frame of the ended run landing **after** the ask lands | the old fill's `onFrame` while no new run is issued | **dropped**: the ask's landing ran `forgetEnded`, which deleted the record; bytes neither decoded nor cached. If the new want still names it, it is asked again ("dropped but stays wanted") | `landed`: `if (rec?.state !== "wire") return` |
| a frame of the ended run landing **after a new run is issued** | the session | **dropped** before the downloader sees it: one fill at a time, and a frame neither owed by the current fill nor waited on goes nowhere | `frame-session.ts` `deliver`; `armFill` replaces `this.fill` ("a later fill simply drops what is still owed") |
| a keep part's frame (`?window=v0`) | as the rows above | before the ask lands: written to the cache coded, not decoded (`keepAhead`); after: dropped the same way | `keptAhead`, `landed` |
| a second copy of a frame in hand (a head that crossed on the run and on its ask) | either | the first decoded, the second dropped: nothing lost | `landed` |

*Corrected 2026-12-10 22:50 UTC (KEEP-WHAT-ARRIVES-FIX, B1; the table above kept):* rows 3 and 4 hold only for a stale frame that no one owes
when it lands. `FrameSession.deliver` routes a frame by its index to whatever owes it now, a waiter or the current fill's
`pending`, not by the stream it came on (**read**, `frame-session.ts` `deliver`). So row 3's drop happens only to a stale frame
landing between the ask's landing (`forgetEnded`) and its own re-request (`serveWant` re-asks it as soon as an ask slot frees,
`askDepth` 4); once it is requested again, the stale copy is taken as that request's frame (decoded and kept by `landed`, its
record being `wire` again) and the request's own copy is the one dropped. Row 4's drop happens only to a frame the new run does
not owe and no ask waits on; a frame the new want still names, path 3's case, is used. Shown by the review's probe
(**measured** there, `docs/queue/KEEP-WHAT-ARRIVES-REVIEW/stray.txt`: run 0-9, then run 1-3; the old copy of 1 is delivered as
`new run:1` and the new copy dropped; the old copy of an asked 5 as `ask:5`; 7, owed by no one, dropped). Either way the frame
crosses the link twice. How many stale frames land inside the window before their re-request is **not measured**.

*Corrected 2026-12-10 22:50 UTC (KEEP-WHAT-ARRIVES-FIX, n3; row 2 above kept):* "decoded last, after the want's frames (`serveKept`)" holds with
a cache, which the viewer always has (`dial-link.js` `cacheOf`); without one `serveKept` returns at once and the decode queue is
in arrival order; and want frames past `take` rank with the frames outside the want (**read**, by `docs/queue/KEEP-WHAT-ARRIVES-REVIEW.md`).

**By mode** (**read**, **theory** where the timing decides):

* **On demand** (`?fill=0`): every frame is an ask, so nothing it asked is dropped; a frame that left the want is decoded
  and kept. Only the duplicate head is dropped.
  *Corrected 2026-12-10 22:50 UTC (KEEP-WHAT-ARRIVES-FIX, n4; the bullet above kept):* the first frame asked before the session opens
  rides the dial as a one-frame fill (`serveWant`'s `whole`), not an ask; nothing is dropped by it (**read**, by `docs/queue/KEEP-WHAT-ARRIVES-REVIEW.md`).
* **Fill mode**: a jump ends the run; what lands before the ask is kept, what lands after it is dropped. Which frames land
  before is the link's and the server's (**theory**): with one shared stream (P) the old run's frames ahead of the ask
  arrive first and are kept; with ranked streams (A, asks first) the ask tends to land first, so the stale frames
  RANKED-DEEP-CAUSE measured crossing (two frames, 0.93 MB, at DEEP18, `docs/queue/RANKED-DEEP-CAUSE.md` Result item 1,
  **measured** there) are the ones dropped. Not timed here.
* **`?window=v0`**: as fill mode, for both the decode part and the keep part.

**Kept** means: decoded in the view's store until its budget (256 MiB of decoded frames, `controller.js` `VIEW_MEMORY`) lets it
go, the frame outside the want and farthest from the reader first (`store.js` `#farthest`); and coded in the cache, which
evicts nothing (on OPFS unbounded; in memory where OPFS refuses, up to 256 MiB, then later frames are simply not kept:
`cache.js` `MEMORY_BYTES`, `remember`). Two other refusals are on purpose and lose nothing the view needs: a level picture
arriving after its whole is held, and a view frame for a slice already shown exact (`controller.js` `take`).

*Corrected 2026-12-10 22:50 UTC (KEEP-WHAT-ARRIVES-FIX, n2; the paragraph above kept):* "decoded in the view's store until its budget ... lets
it go" is not always so: a frame outside the want arriving at a full store is the first `#farthest` picks, so `hold` may evict
it at once (**read**, `store.js` `hold`, by `docs/queue/KEEP-WHAT-ARRIVES-REVIEW.md`); its coded copy stays in the cache.

Checked (**measured**, this container, node 22): `client/transport/downloader.test.mjs` passes at `95c78e0e9`; its
*aLateFrameOfAnEndedRunIsStillWanted* is the drop in the third row: frame 1 of a run ended by a new want, landing after the
ask, is not delivered from that copy and reaches the consumer only by being asked again.

*Corrected 2026-12-10 22:50 UTC (KEEP-WHAT-ARRIVES-FIX, m1; the paragraph above kept):* the test does not pin the drop. It asserts only that all
ten frames reach the consumer; a mutant of `landed` that keeps the late frame passes the whole file (**measured** by the review,
`docs/queue/KEEP-WHAT-ARRIVES-REVIEW/mutant.diff`, `mutant.txt`). Instrumented, the original re-asks frame 1 (asks `9 ... 2, 1`)
and the mutant does not (asks `9 ... 2`): the drop is real, the test's claim of it is not. §3's "the test above would then
assert the read, not the re-ask": it asserts neither today.

### 2. Whether a document already states the rule

* **Stated as the owner's requirement, 2026-11-30** (`docs/client/evidence/cache-plan.md` §11, **source**): "once a frame is
  held, it is never fetched again; the cache replaces the refetch paths, it does not sit beside them."
* **This exact path named and left open**: §11.1's table lists it as path 3, "a late frame of an ended run, dropped on
  arrival and asked again | `downloader.js` `arrived`: `rec?.state !== \"wire\"` returns | bytes that arrived and were never
  decoded"; the cache's one rule closes "paths 1, 2, 4, 5 and 6", and path 3 was handed to WINDOW-REFETCH-DIAGNOSIS (§11.7).
  That row's status file never mentions it (searched: "path 3", "late frame", "ended run"); it fixed path 2 and explained
  the rock and the backward waits. **So path 3 is open, not rejected.**
* **Chosen once, for a bug, not as a rule**: `docs/client/evidence/ask-order-during-fill.md` §Experiment 2 (**source**): the
  dropped frame used to leave the want too and was never asked again, so a 5 Mbit/s visit stalled at 92-93 of 100; "Now it
  is dropped but stays wanted". That fixed the stall by re-asking, not by keeping.
* **Named as the change a scroll-ahead arm would need**: `docs/client/evidence/what-a-scroll-ahead-asks.md` (**source**): "the
  client drops frames an earlier run had written ahead (a frame no fill owes, `frame-session.ts` `deliver`), so they are sent
  again ... Keeping those frames is the change F would need before it could win."
* No document rejects keeping them with a reason (searched `docs/`, the ADRs, `docs/queue*`).

### 3. What keeping every arrival would change and cost (theory and derived; nothing built)

* **The change** (**theory**): two places. The session hands a frame no fill owes to a stray callback instead of nowhere
  (`deliver`; the WASM handle's equivalent not read), and `landed` writes a frame without a `wire` record to the cache coded,
  as `keepAhead` already does for the keep part, instead of returning. A dropped frame the new want still names is then read
  from the cache, never asked again (`serveWant` already skips frames the cache holds). A few lines each; the test above
  would then assert the read, not the re-ask.
  *Corrected 2026-12-10 22:50 UTC (KEEP-WHAT-ARRIVES-FIX, B1 and m1; the bullet above kept):* "never asked again" holds only for a frame
  dropped before its re-request (§1's correction); a frame already re-requested is used on arrival, so keeping strays saves no
  crossing for it, and nothing on the client cancels the re-request. The test asserts neither the re-ask nor a read (§1, m1).
* **Memory**: none in the view: stray frames are kept coded, not decoded, so the store's 256 MiB budget and its eviction
  order do not change. The cache gains at most the bytes on the wire at a jump: at DEEP18, what the server had written
  ahead, 6.45 MB (P) to 7.38 MB (A) (**measured** in RANKED-DEEP-CAUSE, one DBT volume on the relay); on a clean link far
  less (**theory**). Where OPFS refuses, each such jump spends that much of the 256 MiB memory store (about 35 such jumps,
  **derived**), after which later frames are not kept, today's behaviour.
  *Corrected 2026-12-10 22:50 UTC (KEEP-WHAT-ARRIVES-FIX, n1; the bullet above kept):* "about 35" mixed MiB and MB: 256 MiB = 268.4 MB,
  / 7.38 MB = 36.4, / 6.45 MB = 41.6 (**derived**): about 36 to 42 such jumps.
* **Eviction**: the cache has none in this release (`cache-plan.md` §11.7, *provisional*, the owner's answer pending); keeping
  stray frames adds bytes the reader may never return to, which is the case for eviction there, not a new one.
* **What it buys** (**theory**): a frame the new want still names lands once instead of twice (path 3); a frame the reader
  returns to later is read locally; the scroll-ahead arm F loses the cost that document names. How often a dropped frame is
  wanted again is **not measured**: RANKED-DEEP-CAUSE's jumps never re-asked one (no index written twice in 100 visits), so the
  bytes there are only spent link time.
  *Corrected 2026-12-10 22:50 UTC (KEEP-WHAT-ARRIVES-FIX, B1; the bullet above kept):* "lands once instead of twice (path 3)" holds only for a
  frame landing between the ask's landing and its re-request; a frame landing after its re-request is already used today, and
  its second crossing is on the wire whichever copy is used. That share is **not measured**.
* **What it does not change**: the stale bytes still cross; only the server not writing ahead (W, the send window following
  the congestion window) or resetting a stream saves the link time (RANKED-DEEP-CAUSE item 3).
* **A related choice** (**read**): a frame of the ended run that lands *before* the ask is decoded even outside the want,
  taking decoder time after the want's frames; keeping it coded only would save that decode. Not weighed here.

### Fixtures and limits

Code reading at one commit; one unit test run (node, no browser). No link, no phone, no timing; the RANKED-DEEP-CAUSE numbers
are one DBT volume (`dbts_b1`, `-q8-g8`) on the container's relay at DEEP18 only. The WASM transport and the level series'
rests not read.

### For the owner

Today a frame that reaches the browser is not always kept. If you ask for frames one by one (on demand), everything that
arrives is kept, even when you have moved on. In fill mode and in the window mode, a jump ends the running download, and the
frames the server had already sent are kept only if they arrive before the frame you jumped to; any that arrive after it are
thrown away unread, and if they are still needed they are downloaded again. Your rule, "once a frame is held it is never
fetched again", was written into the cache plan on 11-30, and this case was listed there as the one path the cache did not
yet close and handed to a later row that never took it up. Nothing argues against keeping them: the change is small (hand
the frame to the cache coded, as the window mode already does for frames it fetches ahead), costs no decoded memory, and at
worst adds a few megabytes to the cache per jump on a slow, deeply buffered link. It does not save the link time those frames
took; that is what the send window following the congestion window does. Nothing to decide unless you want it built: it
would be a build row and its review.

*Corrected 2026-12-10 22:50 UTC (KEEP-WHAT-ARRIVES-FIX, B1; the words above kept):* "any that arrive after it are thrown away unread, and if they
are still needed they are downloaded again" is too broad. A late frame is thrown away only if it arrives before the browser has
asked for it again; once it has been asked again, the late copy is simply used and the second copy is the one wasted. Either way
the frame crosses the link twice, so the cost is as described. But keeping late frames in the cache would save the second
download only for frames that arrive in that short gap, and how often that happens is not measured.
