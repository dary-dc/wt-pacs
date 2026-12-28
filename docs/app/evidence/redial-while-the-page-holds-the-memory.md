# Does the page re-dial a live link while it holds the shared memory full itself?

*Protocol pushed 2026-12-27 by one session before any counted run; results are added below it as they land. Labels as in
`CLAUDE.md`: **source**, **theory**, **derived**, **measured** (an emulator or a runner shows behaviour and order; no
time from one is a phone's, and none is quoted here).*

## The decision

[`app-links-in-the-whole-app.md`](app-links-in-the-whole-app.md) §Results, the memory full: 1.76 bytes sent for each byte
needed, the page re-dialling four times behind a lab lever (the carrier's first wake held, the ring made 2 MiB). Does the
product's page make that silence itself, on a link that is alive, when it is the page that holds the shared memory?

| outcome | leads to |
| --- | --- |
| the page re-dials while its own decode holds the memory | a fix where the silence is known, its test failing without it, mutated; the held visit rerun |
| it does not | the waste is the lever's alone, said beside the 1.76 |

## What the code does (*derived*, at `a11f87362`)

* **A place is the page's from its landing to its decode's answer.** `app-session.ts` `placed` hands a whole envelope to
  the session in place; `downloader.js` keeps it in the frame's record while queued and in `d.held` while a decoder has
  it; it goes back (`releaseWireBuffer` → `{"link":"read"}`) on the decoder's answer, a record dropped, or a decoder
  replaced. A frame kept past the decode path is copied out (`owned`).
* **The app writes again only once every older place is back** (`lab/viewer-shell/android/carrier/src/lib.rs`
  `Places`): the oldest place the page holds stops the writer, however many younger ones are back. The writer takes a
  place after reading the envelope's head from the stream (`read_envelope`), so a writer waiting in `take` has bytes in
  hand: the link is alive.
* **The stall watch counts any silence** (`downloader.js` `watch`): no landing for `stallMs` (3000) while frames are
  owed takes the session for dead, closes it and dials again. A landing is any `at` notice (every 64 KiB of an envelope).
* So the page re-dials whenever the oldest place it holds stays held 3 s or more while frames are owed: a decode that
  slow, or one queued that long behind the frames the view wants first. Each re-dial's session is sent up to its
  connection's receive window before flow control stops it, and that window is lost with it.

## Protocol

Fixture: the demo's first set `dbts_a1` (56 frames, 67 815 143 bytes told whole in the earlier visit), `series-server`
`--raw-quic` on the runner, `lab/page-whole/android` on GitHub's Linux runner's API 36 x86_64 emulator, the Chromium
snapshot's WebView as `app-links-whole-app.yml` installs it, link `journal` (shared memory with its journal), the
product's ring size (`Carrier.RING_BYTES`, 16 MiB, no ring lever), the viewer's check fill (`?check=1`).

**The lever** is on the page's side: visit `slow` injects, before the app gives its port, a wrapper of the main
window's `Worker.postMessage` that names `lab/page-whole/android/slow-decoder.js?ms=M` as the downloader's
`decoderWorker`; that worker is `client/decode/decoder.js` with every `decode` message handed on `M` ms late. Nothing
of the carrier is held.

**Arms**, two rounds of three in an order seeded before the run (`20261228`): `fill` (no lever), `slow` with `M` 1000,
`slow` with `M` 5000 (under the decoder's 10 s deadline, over the 3 s stall). The seed gives `slow` 1000, 5000,
`fill`, 5000, 1000, `fill` (`.github/workflows/page-redials-full-memory.yml`, push to this branch only).

**Counted, per visit**: the `wt-pacs/1` ClientHellos in the capture of the server's port (the dials), the server's UDP
bytes over 67 815 143 (bytes sent for each byte needed), the ring's `waits`, and the fill exact by digest.
`redials.py` reads the rows.

**Predictions** (*derived*, above). `fill`: one dial, the ratio as the earlier fills (1.02 to 1.18). `slow` 5000: the
memory full within the first frames, its oldest place held about 5 s, so two dials or more and a ratio above the
fill's; exact. `slow` 1000: the oldest place held about 1 to 2 s, so one dial (*theory*: a frame queued in the downloader behind
frames the view wants first would hold its place longer). **Refuted by** `slow` 5000 with one dial (the watch does not take the
page's own hold for a dead link: outcome two), or `fill` with more than one.

**If the page re-dials**, the fix and its check are decided before they run: the app tells the page when its writer
waits for a place (`{"link":"full"}`), and the session counts itself heard until the page gives a place back or a
byte lands; a test in `client/contract` that fails without it, mutated; `slow` 5000 rerun as written beside `fill`,
and the fix's page side removed as its mutant (re-dials expected back).

## Results

**Run 52184243935** at `b33013de2`, before the fix (*measured*; API 36 x86_64 emulator, the snapshot's WebView
162.0.8232.0, `dbts_a1`, one runner; behaviour only). Rows: [`run-52184243935/`](redial-while-the-page-holds-the-memory/run-52184243935/rows.jsonl),
read by `redials.py`.

| visit | dials | sent for each byte needed | the ring's waits | fill |
| --- | --- | --- | --- | --- |
| `fill` (×2) | 1, 1 | 1.024, 1.027 | 0, 0 | 56 of 56 exact |
| `slow` 1000 (×2) | 1, 1 | 1.025, 1.026 | 400, 476 | 56 of 56 exact |
| `slow` 5000 (×2) | 12, 12 | 2.79, 2.64 | 378, 334 | 43 and 44 of 56 received, all exact, when the check's protocol ended |

* **The page re-dials a live link it holds full itself.** With each decode 5 s late the memory filled behind the place
  the page held and the stall watch took the silence for a dead link: twelve `wt-pacs/1` handshakes a visit, each
  re-dial's session sent its window and dropped, 2.6 to 2.8 bytes sent for each byte needed (*measured*). The prediction
  held on the dials and the bytes. *Corrected 2026-12-27, after the rerun*: first read as the fill slowed by its own
  re-dials so far that it did not end; it is the lever's pace: the check's protocol (`lab/viewer/check-view.js`) ends
  about 70 s in, before a fill decoded 5 s a frame can, and the fixed page received the same 44 (below). Every frame
  received was exact.
* **A decode 1 s late fills the memory too, without a re-dial**: the writer waited 400 and 476 times, yet no place was
  held 3 s, so one dial and the fill's bytes (*measured*). Where between 1 s and 5 s a decode starts the re-dials is not
  measured.
* So the earlier 1.76 is not the lever's alone: a page whose oldest held frame waits 3 s or more makes the same waste.

**Run 52186702654** at `045645a28`, the fix (`7ed62c9a1`) and its mutant (*measured*, the same fixture, one runner).
Rows: [`run-52186702654/`](redial-while-the-page-holds-the-memory/run-52186702654/rows.jsonl), the mutant's in `mutants.jsonl`.

| visit | dials | sent for each byte needed | the ring's waits | fill |
| --- | --- | --- | --- | --- |
| `fill` (×2) | 1, 1 | 1.025, 1.024 | 0, 0 | 56 of 56 exact |
| `slow` 1000 (×2) | 1, 1 | 1.029, 1.025 | 448, 447 | 56 of 56 exact |
| `slow` 5000 (×2) | 2, 1 | 1.24, 1.11 | 335, 509 | 44 and 44 of 56 received, all exact, when the protocol ended |
| `slow` 5000, the page ignoring `full` (the mutant) | 13 | 2.78 | 342 | 44 of 56 received, all exact |

* **The fix holds**: with each decode 5 s late the page dialled once in one visit and twice in the other, against twelve
  before it and thirteen with its page side removed; the bytes sent for each byte needed fell from 2.6–2.8 to 1.1–1.2.
  The fill and 1 s arms did not move. The one re-dial left, and the 0.1–0.2 above the fill's ratio, are not read from
  these rows. *Corrected 2026-12-28*: both are gone after the hold's fix below (one dial, 1.03 and 1.04, run
  52192429911); the 1-dial visit's 1.11 wrote 73 722 108 bytes into the ring for 67 812 891, about 5.9 MB twice on one
  dial with no session closed mid-visit, so a frame sent again on the same session (*derived*; its cause not read).
* **The fix** (*derived*): the app's writer, waiting in `take` for a place the page holds, tells the page
  `{"link":"full"}` each time it waits (`lib.rs`); `frame-session.ts` counts the session heard while that holds, until a
  byte lands or the page gives a place back, from when the quiet counts again. *Corrected 2026-12-28*: the app told
  `full` also when its memory was full of its own unfinished envelopes, and a landing ended the hold; both changed
  below. A writer waits only after reading an
  envelope's head, so the link it vouches for is alive. Nothing in the stall watch changed.
* **Checks**: the carrier's test (`a_reader_waits_for_a_held_place_to_come_back`) fails without the notice; two contract
  clauses on the shared and journal links (`client/contract/fake-app.ts`): a session whose app waits on the page's held
  frame is heard, and one nothing reaches is quiet; mutated three ways (the page ignoring `full`; `stats` reading the
  last byte; every session heard), each failing a clause. Not covered by a test: a place given back ending the hold
  (*corrected 2026-12-28*: covered now, below).

**Run 52192429911** at `a31a59b96`, the hold fixed, 2026-12-28 (*measured*; the same fixture and workflow as written,
one runner). Rows: [`run-52192429911/`](redial-while-the-page-holds-the-memory/run-52192429911/rows.jsonl), the
mutant's in `mutants.jsonl`, read by `redials.py`.

| visit | dials | sent for each byte needed | fill |
| --- | --- | --- | --- |
| `fill` (×2) | 1, 1 | 1.024, 1.028 | 56 of 56 exact |
| `slow` 1000 (×2) | 1, 1 | 1.035, 1.025 | 56 of 56 exact |
| `slow` 5000 (×2) | 1, 1 | 1.025, 1.044 | 44 and 44 of 56 received, all exact, when the protocol ended |
| `slow` 5000, the page ignoring `full` (the mutant) | 12 | 2.83 | 44 of 56 received, all exact |

* **No re-dial is left on a decode 5 s late**: one dial in both visits, against 2 and 1 at `045645a28` and twelve with
  the page side removed; the bytes sent for each byte needed 1.03 and 1.04, within 0.02 of this run's fills, and the
  ring was written 67 812 891 bytes in each, the series once (*measured*, two visits). The ring's `waits` now counts a
  take that waited once, not each wake: 42 and 43 here, not comparable with the tables above.
* **The hold, fixed** (*derived*): the app tells `full` only when the oldest place, the one its writer waits for, is
  told whole, so the page holds it; a place told whole wakes the waiters, so a writer that began waiting behind the
  app's own unfinished envelope says so once the page holds it (`lib.rs` `Places::waits_on_page`). The page's hold
  is on the places it was given and has not given back (`app-session.ts` `portLink`'s `held`): a `full` sets it only
  while that count is above zero, and the give-back that brings it to zero ends it; not another envelope's landing. The
  writer, woken by every give-back, tells `full` again while still short. Before, a `full` with the page holding
  nothing could leave a path that died then unwatched until QUIC's idle timeout (*theory*, not run), and a landing
  could end the hold while the writer still waited, the likely re-dial above.
  *Corrected 2026-12-28:* at `dfb9f72c3` that "before" still held by a narrower door, and this bullet said any
  give-back, an unwanted frame's included, ended the hold. The carrier tells `at` after waking the writer, so a writer
  woken by a frame no one wanted could tell `full` after the page had given that frame back: the hold was set with
  nothing held (*derived*; shown by a contract clause, not on the emulator). The count closes it; the rerun above is
  unaffected, since only when the stall watch may fire changed (*derived*).
  *Corrected 2026-12-28, again:* the count was per dial, but the places are the app's, one set for every dial of a gift
  (`lib.rs` `Places`), and the downloader gives every frame back through its newest session. After a re-dial while a
  decoder held a frame of the ended session, the new session's `full` was dropped (its count 0) and that frame's
  give-back left its count one short: a slow decode after a re-dial could re-dial again (*derived*; shown by contract
  clauses, not on the emulator). The count is now the gift's (`app-session.ts` `holds`): a place delivered by any of
  its sessions and not given back counts, a `full` on a dial sets its session's hold while the count is above zero,
  and the give-back that brings it to zero ends the hold of every open session of the gift. No counted path's bytes
  changed, so no rerun (*derived*).
* **Checks**: the carrier's `a_writer_tells_full_only_when_the_page_holds_the_place_it_waits_for` (fails with
  `waits_on_page` always true, as at `36319b366`, and with the wake on a place told whole removed); seven contract
  clauses on the shared and journal links (81 and 85 pass): a session whose app's memory is full of another dial's
  unfinished envelope goes quiet; a second envelope's landing keeps the hold; a place given back ends it; a `full`
  with the page holding nothing sets none, before an unwanted frame or after one given back (the carrier's order);
  one of two held places given back keeps it; the last ends it. On `36319b366`'s page and fake app the first two fail.
  On `dfb9f72c3`'s page the `full` after an unwanted frame and the one-of-two clause fail; with `full` taken whatever
  the count, both `full` clauses fail; with any give-back ending the hold, the one-of-two clause fails.
  Three more on both links (84 and 88 pass): after a re-dial, a `full` while the page holds the ended session's place
  sets the hold; that place given back through the new session, a `full` while it holds its own sets it; the last place
  given back through the ended session ends the new session's hold. On `f8992b741`'s page the first two fail (quiet
  19.8 s and 171 ms), and so with the count per dial again; with the hold ended only for the session the place went
  back through, the third fails. The earlier re-dial clause now gives the old frame back through the new session, as
  the downloader does.

## Fixtures and limits

* One emulator image on GitHub's runner, the snapshot's WebView 162; no phone, no time quoted.
* One series of 56 frames; the decode held by a lab decoder at 1 s and 5 s a frame; where between them a decode starts
  the re-dials is not measured.
* Bytes are the capture's UDP payloads of the server's port, over the series' 67 815 143 as the earlier page counts them.
* Two visits an arm a run; each rerun is one run. Run 52191576034 at `e42a1efe8` (the carrier's change alone) ran on the
  same push trigger and is not counted.

## In plain words, for the owner

When the page inside the app is slow to decode, it keeps pieces of the shared memory busy and the app has to stop
reading the network. The page saw that pause, thought the connection had died, and dialled again, up to twelve times,
each time throwing away what the server had just sent: almost three times the bytes. The app now tells the page "I am
waiting for you", and the page no longer takes its own slowness for a dead connection. On the emulator the re-dials fell
to one or two and the bytes to about 1.1–1.2 times what was needed. Two loose ends of that fix are closed: the app said
"waiting for you" even when it was only waiting for itself, which could have hidden a dead connection, and the page
stopped believing it too early. With both fixed the slow page dials once and receives about 1.03–1.04 times what it
needs, as a fast one does, on this emulator and this one series.
