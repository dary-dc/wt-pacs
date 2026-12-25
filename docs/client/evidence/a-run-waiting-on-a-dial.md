# Is a run that waits on a dial issued once?

Pre-registered 2026-12-24 by the session that wrote the fix, before the first counted try. The fix is
`client/transport/downloader.js` `connect` at `25b868ea5` on `claude/redial-fill-once`; the release is `claude/release-v0` at
`c5089e005`.

## The defect (shown by a test, not measured)

`connect` lets every command that arrives during a dial wait on that one dial. When the dial carried no run, each waiter,
on its way out, called `issueFill`, so a run wanted during the dial went to the server once per waiter. The test
`aRunWaitingOnADialIsIssuedOnce` (`client/transport/downloader.test.mjs`, `7c14a4e83`) steps the reader twelve times
(`wantOrder` from frame 40, the view's own order) while a dial is held:

| dial held | groups of 8 | frames alone |
|---|---|---|
| the first dial | run 48–63 issued 13 times | no run; each frame asked once |
| a re-dial an ask started | run 48–63 issued 13 times | no run; each frame asked once |

The fix issues the fill inside the dial, once, after the session is adopted; the waiters only wait. On it the test passes;
with the release's `connect` it fails as above, and with no fill issued after the dial (mutant) the run is never issued.

**Scope.** The test drives the downloader's commands, not the viewer. On `claude/release-v0` the viewer sends its view
downloader wants only, and a step's want after an idle closure rides the re-dial as its run (the same harness: the
re-dial opens with 40–55 and nothing is issued twice). The path needs a dial that starts before the run is wanted, as an
ask's does. PR 799 changes `wholeGroups` so a want can name part of a group (read, not run here).

## The decision

| Outcome | Leads to |
|---|---|
| FIX reads each needed byte once (median ≤ 1.02×) and REL more (median ≥ FIX + 0.05) | the fix is proposed into `claude/release-v0` with this number |
| FIX ≤ 1.02× and REL within 0.05 of it | the server ends each repeated fill before writing much: the fix is proposed for the messages it removes, with no bytes claim |
| FIX > 1.02× | something else repeats bytes on this path: the fix is held and the rows read for it |

## Theory (not measured)

* The server ends a fill when any message is in hand between frames (`docs/WIRE.md` §An ask during a fill) and finishes
  every stream it began, so a repeated `stream_frames 48..63` costs at least the frame it was writing: frame 48 again, once
  per extra waiter. The client reads every copy, so bytes read are bytes sent.
* Waiters: the ask's re-dial plus the steps that land during it. A dial through the relay takes about two round trips (QUIC,
  then the session's CONNECT), 120 ms at 60 ms; a step every 16 ms lands about 7 steps in it. Needed: frame 1, the asks of
  40–47 and the run 48–63, 25 frames. REL: about (25 + 7) / 25 ≈ 1.3×, more if the server writes past one frame before it
  sees the next message. FIX: 1.00×.
* Refuted if FIX's median is above 1.02×, or REL's is below 1.05×.

## Protocol

`lab/redial-fill-once/cells.sh rows.jsonl 10 SEED`: the product's server (`--max-idle-timeout-ms 1500`, so an idle
session ends), the static host, Chromium headless, one fresh context and one `link_impair.py` relay a try. The page
(`lab/redial-fill-once/page.js`) runs the downloader in its worker behind `lab/fill-cut/count.js`, which counts every
byte read from a media stream, by dial. A try: frame 0 on the first session; the session left idle past its timeout; then
an ask of frame 1, which re-dials, and twelve steps from frame 40 one every 16 ms, each the view's `wantOrder` (groups of
8, `decodedCount` 16), posted as the view's store posts them. Counted from the ask: bytes read on every dial, against
(frames posted to the page, each once) × (100 000 + 8) B.

* **Arms.** REL: `claude/release-v0`'s downloader (`c5089e005`), copied beside the branch's; FIX: the branch's. Interleaved,
  each round's order from the seed.
* **Fixtures.** 96 frames of 100 000 random bytes (the server sends a frame as stored); groups of 8 in the client's config
  only. Link: 20 Mbit/s, 60 ms round trip, a 60 ms queue. Ten rounds.
* **Kept.** A try whose frames 1 and 48–63 were posted, whose relay was not VOID, and that dialled once after the ask; the
  rest are reported, not counted.
* **Limits.** One cell, one frame size, one step rate: the multiplier scales with the steps a dial holds, so it is this
  cell's, not the reader's. A cloud container's times are not quoted; only bytes.

## Results (measured 2026-12-24, this container)

Counted run: seed 1224, ten rounds, at the protocol's commit `462e0f0d6` (`dfabd2a27` adds a failure reason to the rows,
nothing else). All 20 tries kept: frames 1 and 48–63 posted, no VOID relay, one dial after the ask; 24 frames posted in
each (0–7, the ask's group, and 48–63). Rows: [`lab/redial-fill-once/rows/rows-1224.jsonl`](../../../lab/redial-fill-once/rows/rows-1224.jsonl).

| arm | bytes read for each byte needed: median [min, max] | frames' worth read past the 24 needed: median [min, max] |
|---|---|---|
| REL | **1.29×** [1.13, 1.75] | 7 [3, 18] |
| FIX | **1.06×** [1.00, 1.29] | 1.5 [0, 7]; 0 in 5 of 10 |

**Verdict by the protocol: the third outcome.** FIX's median is above 1.02×, so the fix is not proposed on the first
outcome's number, and the rows were read for the cause.

**What the rows show (a diagnostic run, not counted).** The counted rows count bytes, not frames, so
`lab/redial-fill-once/count.js` was added to read each envelope's index off the media streams, and four more rounds ran
(seed 99, [`rows/diagnostic-99.jsonl`](../../../lab/redial-fill-once/rows/diagnostic-99.jsonl)):

| arm | tries with a frame read twice | frames read twice | frames read and never posted |
|---|---|---|---|
| REL | 4 of 4 | 40–42; 40, 41; 40, 48–51; 40, 48–54 | 40–43; 40–46; 40–47; 40–47 |
| FIX | 0 of 4 | none | 40; none; none; none |

FIX repeats no frame. Its bytes past 1.00× are frames of group 40 that crossed once and were never posted: the run the
reader asked while at group 40, ended by the step into group 48 while its frames were in flight. That is the cost of
leaving a run before it lands (`docs/WIRE.md` §An ask during a fill, its Candidate 1), the same on both arms; REL pays it
and, on top, sends the run's first frames again for each command that waited on the dial.

**Scope.** One cell (20 Mbit/s, 60 ms), one frame size (100 000 B), twelve steps 16 ms apart, the downloader driven by the
page as the view's store drives it, after an ask; on `claude/release-v0` the viewer itself does not start a dial with an ask
(§The defect, Scope). Bytes only; no time is quoted from this container.
