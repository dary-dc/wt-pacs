# An ask for a frame the fill has written, on the release: sent twice, and what answering it with the fill's stream is worth in the page

Asked 2026-12-28, when an app branch's server was found writing such a frame twice (the app branch's
`docs/transport/evidence/ask-for-a-frame-the-fill-wrote.md`, PR 1090). This page is the release's: its server, its page.
Labels: **source**, **derived**, **theory**, **measured**.

## The fault on the release (*measured*, 2026-12-28)

`claude/release-v0` at `8f4e57e668`, with PR 1090's four tests ported and the server's code unchanged (`d900429e62`):
`an_ask_finishes_ahead_of_the_fill_queued_before_it` fails "frame 63 carried 2 times, 65 streams in all", and
`an_ask_that_arrives_while_the_fill_carries_its_frame_is_not_written_again` fails "frame 0 carried 2 times". The release
writes an asked frame on a new stream while the fill's stream for it is still on its way: `pipeline.rs` `serve` reads and
writes every ask, and nothing in `link.rs` knows which fill streams are unacknowledged. One cloud container, raw QUIC on
loopback through the tests' relay, quinn's client.

## The fix

As PR 1090's, cut to the release's `link.rs`: each fill stream written whole is kept by frame (`FillStreams`); the
session's ask reader marks an ask as it arrives when that frame's fill stream is neither acknowledged whole nor stopped
(`read_asks`); when the ask is served, a stream still on its way is ranked as the ask's and nothing is written, one
delivered since the mark answered it, and any other is written again (`Link::fill_answers`, the serve's first step in
`pipeline.rs`). WebSocket sessions are unchanged. Tests, each failed by a mutant (`docs/queue/FILL-FRAMES-TWICE-ON-RELEASE/mutants.txt`
on `claude/work-ledger`): the four above, `an_ask_after_the_fill_delivered_its_frame_is_written_again`,
`an_ask_after_the_fill_stream_is_stopped_is_written_again`.

## Every case where the page asks again, and what it gets (*source*: `client/transport/downloader.js`, `client/transport/ts/frame-session.ts` at `8f4e57e668`)

The owner's rule: a repeated ask always gets its frame. A frame delivered, stopped or reset is written again; only a copy
still on its way answers the ask.

| the page asks again because | the fill's copy, when the ask reaches the server | what the page gets |
| --- | --- | --- |
| the reader moved past the fill: `askFor` sends a frame "still owed by the fill: to the wire" | on its way | the fill's stream, ranked as the ask's; the session's waiter for it takes that stream's frame (`deliver` settles a waiter before the fill) |
| the same, the copy delivered between the ask's send and its serve | on its way at the ask's arrival, delivered since | the copy already delivered; the waiter was armed before the ask was sent, so it took it |
| a decode failed, a kept keyframe failed its check, or a decoder was lost (`again`, `toWire`) | delivered long before | written again |
| a late frame of an ended run was dropped (`landed`) and is wanted again | delivered | written again |
| a stream the page stopped (`reader.cancel` on a cut envelope) | stopped | written again |
| a new session (re-dial, a network change, `reaskOwed`) | another session's | written again: the fill streams are kept per session |
| an ask over the WebSocket | — | written again: no fill stream is kept |

**Derived, the one gap the server cannot see.** The server knows a copy delivered only from the page's acknowledgement.
A copy the page has read whole and then asks for again would go unanswered if the ask reached the server before the
acknowledgement of the copy's last packet. *Theory, not checked here against Chromium's source:* a QUIC sender bundles
its pending acknowledgements with the data it sends, so the ask's own packet would carry it; and in the page, a frame the fill delivers before a waiter is armed lands in hand and is promoted,
not asked (`askFor`). No path above asks for a frame it read within that round trip. The browser run below would show
such a case as a frame the page never receives: `whole` false or a hold that runs out.

## Protocol: its worth in the page (pre-registered 2026-12-28 by the worker of this row, before the first counted run)

**Decision.** Whether the fix goes into the release as its behaviour. **Outcomes.** (A) frames sent twice fall to 0 or 1 a
visit and the bytes the link carried fall, with no longer wait for the asked frame: the fix goes in. (B) Frames twice
fall but the asked frame waits longer: the fix goes in only after the wait is understood. (C) No fewer frames twice on
`base` than on `fix`, or `base` sends none: the browser does not reach the fault, and the fix rests on its tests alone.

* **Arms.** `base`: `series-server` at `8f4e57e668` (`claude/release-v0`); `fix`: this branch's tip. Both `--release
  --features telemetry`; the same page (this branch's `client/`, which the fix does not touch), the same static host.
* **Order.** 12 pairs; pair p's order from mulberry32(20261228 + p): `base` first when its first draw is under 0.5.
  Each visit a fresh server on the same port and certificate, a fresh link, a fresh browser context.
* **The link (emulated).** `lab/scripts/link_impair.py`: 20 000 kbit/s each way, 46 ms one way, a 92 ms drop-tail queue,
  no loss, `--self-timing` (a visit whose p99 lateness is VOID is reported and not counted).
* **The page.** The product's viewer (`client/viewer/index.html`, client `ts`), in Playwright's headless Chromium
  (SwiftShader), a 412 × 915 viewport, its own WebTransport.
* **The gesture.** 500 ms after the status reads "first picture": 16 `ArrowRight` 40 ms apart (frames 1 to 16, during the
  fill), held on frame 16 until it is shown (60 s cap); 12 `ArrowLeft` to frame 4, held likewise; then until the status
  reads "received 48" (240 s cap). `lab/ask-during-fill-page/run.mjs`.
* **Series.** 48 synthetic 1024 × 1024 16-bit HTJ2K frames (`lab/scripts/gen_htj2k_fixtures.sh g1024`, `FRAMES=48`, OpenJPH
  0.31.0's encoder), 1.64 MB each, 78 726 646 B of codestreams, with xxh3 digests so every frame is checked exact.
* **Counted per visit.** Frames the server wrote more than once (its telemetry's `server_frames`); the bytes the link
  passed to the page over 78 726 646 (the link's `flow client` bytes, QUIC's headers and retransmits included); the
  server's own `sent_bytes` over the same; the wait from the 16th key to frame 16 shown (the asked frame's wait); the
  server's `ask ranked up` and `ask answered` lines; `whole`.
* **Verdict.** Per pair, `fix` minus `base` for each count; the median of the 12 differences with a 95 % bootstrap
  interval (10 000 resamples, seed 20261228). A gain is an interval wholly below 0.
* **Predictions (*theory*).** `base`: 3 to 10 frames twice a visit (the fill writes 4 to 6 frames of 1.64 MB ahead of
  the wire into quinn's send window, and the reader passes them), the link's bytes 1.05× to 1.2×; `fix`: 0 frames twice,
  1.0× to 1.05×; the wait for frame 16 no longer on `fix`, likely shorter by the twice-sent frames' time on the link.
  **Refuted** if `base`'s median of frames twice is 0, if `fix` sends any frame twice in more than one visit, if the
  bytes' interval holds 0, or if the wait's interval lies wholly above 0.
* **Fixtures and limits.** One cloud container (its cores named in the result), loopback behind a user-space link, one
  emulated mobile cell, no phone, no real radio, no other engine, a synthetic series; a time here is this container's
  between arms interleaved on it, never a phone's. Where the container saturates is read from the link's self-timing
  and the visit's status.
* **Pilot, not counted.** One pair (900) run before this page was pushed, to check the harness: `base` 6 frames twice,
  `fix` 0 with 6 ranked up; rows in `fill-frame-asked-in-the-page/pilot.jsonl`.

## Results (*measured* 2026-12-28, protocol at `8e601caec6`, run at that commit; rows [`fill-frame-asked-in-the-page/rows.jsonl`](fill-frame-asked-in-the-page/rows.jsonl), [`summary.txt`](fill-frame-asked-in-the-page/summary.txt) by [`../../../lab/ask-during-fill-page/summary.py`](../../../lab/ask-during-fill-page/summary.py))

Fixtures: one cloud container (4 vCPU, Xeon 2.1 GHz, no GPU), headless Chromium 159.0.8154.112 of Playwright 1.63.0
(SwiftShader), the link and series above; `base` at `8f4e57e668`, `fix` at `b25e36b93e` (the server's code at the run's
commit). 12 pairs, 24 visits, none void: every visit reached "received 48, exact 48", the link's p99 lateness 0.32 to
0.49 ms. The seeded order put `fix` first in 9 of the 12 pairs; the three `base`-first pairs' wait differences (−2.19,
−3.19, −1.89 s) lie inside the others' (−1.12 to −3.21 s).

| per visit | `base` median [range] | `fix` median [range] | `fix` − `base`, median of 12 pairs [95 % bootstrap] |
| --- | ---: | ---: | ---: |
| frames the server wrote twice | 6 [6..6] | **0** [0..0] | −6 [−6, −6] |
| bytes the link passed to the page, for each byte needed | 1.150 [1.144..1.151] | **1.023** [1.021..1.023] | −0.127 [−0.128, −0.127] |
| the server's `sent_bytes`, for each byte needed | 2.87 [2.48..3.28] | 2.53 [2.21..3.23] | −0.28 [−0.50, +0.05] |
| frame 16's wait, key to shown | 5.44 s [4.69..6.19] | **3.05 s** [2.63..3.64] | **−2.39 s** [−2.82, −2.04] |
| asks the fill's stream answered (`ranked up`) | 0 | 6 [6..6] | +6 |
| asks answered after delivery | 0 | 0 | 0 |

* **The fault is the page's on every visit.** Passing frames 1 to 16 during the fill, the page asked six frames the
  fill had written and the page had not yet whole; `base` wrote each again (54 frames written, 46 asks), `fix` ranked
  those six streams up and wrote nothing more (48 and 40). The six saved frames are 9.8 MB of 78.7 MB (*derived*).
* **The bytes.** On the link, 1.150 bytes for each byte needed against 1.023: the 0.127 saved is the six frames. The
  server's own `sent_bytes` is 2.2× to 3.3× on both arms and its difference holds 0: quinn's `bbr` overflowing the 92 ms
  tail-drop queue (the link's `overflowed` counts exceed what it passed), the open question of
  [`../design.md`](../design.md) §Open, *quinn's `bbr` sends about twice*, not this fix's.
* **The asked frame's wait** falls by 2.4 s: frame 16 waits behind the six twice-sent frames' 9.8 MB, 3.9 s at
  20 Mbit/s (*derived*), less what of them had already crossed.
* **What the gap would show.** No visit lost a frame or ran out a hold: no ask went unanswered (the §Every case gap).

**Verdict: (A), the prediction held** for this cell: no frame twice on `fix`, 0.127 fewer bytes for each byte needed
on the link, the asked frame 2.4 s sooner. Scope: one emulated 20 Mbit/s 92 ms cell, one engine, one gesture, a
synthetic series of 1.64 MB frames, a cloud container; a phone, Safari, Firefox and a lossy link are not covered, and
the 2.4 s is this container's between interleaved arms, not a phone's.

**In plain words, for the owner.** When a reader scrolls while the series is still loading, the page asks for frames the
server has already started sending. The release's server sent those frames a second time. With the fix it notices the
first copy is still on its way, moves it to the front instead, and sends nothing extra. In the browser test, that was six
frames (about 10 MB of 79 MB) not sent twice on every visit, and the frame the reader stopped on appeared about 2.4 s
sooner. A frame the page has already received, lost or stopped is still sent again when asked.
