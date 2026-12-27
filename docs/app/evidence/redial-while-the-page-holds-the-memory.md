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
| `slow` 5000 (×2) | 12, 12 | 2.79, 2.64 | 378, 334 | 43 and 44 of 56 arrived, all exact; the check's 300 s deadline ended both still filling |

* **The page re-dials a live link it holds full itself.** With each decode 5 s late the memory filled behind the place
  the page held and the stall watch took the silence for a dead link: twelve `wt-pacs/1` handshakes a visit, each
  re-dial's session sent its window and dropped, 2.6 to 2.8 bytes sent for each byte needed, and the fill so slowed by
  its own re-dials that it did not end in 300 s. The prediction held on the dials and the bytes; it was refuted on
  *exact*: the fill did not end (*measured*).
* **A decode 1 s late fills the memory too, without a re-dial**: the writer waited 400 and 476 times, yet no place was
  held 3 s, so one dial and the fill's bytes (*measured*). Where between 1 s and 5 s a decode starts the re-dials is not
  measured.
* So the earlier 1.76 is not the lever's alone: a page whose oldest held frame waits 3 s or more makes the same waste.
