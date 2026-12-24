# Nearby under a memory window smaller than the series

**Question.** What of *nearby* is wrong when the memory window holds fewer frames than the series, and its fix. The
owner, 2026-12-24: "nearby is not working correctly", seen with the memory held small.

## Protocol (pre-registered 2026-12-24, by the row's session, before the first counted run)

**Decides.** Each fault found gets a failing test and the simplest fix by design on this branch, or its own row if large;
no fault found keeps *nearby* as built, and the page says what is as designed but may look wrong to a reader.

**The lever.** `?held=N`, a lab parameter (`lab/viewer/levers.js`, refused on a host that does not serve `lab/`), gives
the controller's existing `budget` N frames in place of the 256 MiB window; the page's opening want follows it.
Nothing in the product's image changes.

**Fixture.** `usb_cine` (public, [`../../FIXTURES.md`](../../FIXTURES.md)), 64 frames of 512 × 512, 8 bits, one channel, coded
by `scripts/demo-series.sh` into its optimal-quality series `usb_cine-q8-g8` (AV1, groups of 8, 467 870 bytes) and its exact
series `usb_cine` (HTJ2K, 4 995 047 bytes). The exact series alone stands for an exact-only series at G 1. `dbts_b1` was
named too; its 1.4 GB archive was cut short twice by this container's proxy, so no G 8 tomosynthesis series is run.

**Hosts.** `lab/viewer/small-window/serve.sh`: on one cloud container, loopback, the release's `series-server` with
`--websocket`; 8765 the pair, 8766 the exact series alone, 8767 the pair through `lab/scripts/link_impair.py` at
4 Mbit/s and 20 ms each way (WebTransport only: the relay carries UDP). Headless Chromium (Playwright's), software
WebGL, WebCodecs' AV1. No phone, no radio: behaviour and order are claimed, no time is a phone's.

**Arms.** The pair at G 8 and the exact series at G 1, each at windows of 4, 8, 16 and 32 frames, each over WebTransport
(`?client=ts`) and the WebSocket (`?client=ws`); and the pair at the four windows over the slow link. 20 arms, each run
twice, in an order shuffled with seed 20261224 (`lab/viewer/small-window/order.py`).

**Each run** (`lab/viewer/small-window/run.mjs`), from frame 0: a slow scroll to the end (150 ms a step); 20 steps back;
24 back as fast as keys go; a turn of 6; a slider jump to the far end and back; Home and 3 steps; a rock over the second
group's boundary; on the pair, *lossless* pressed on that group's last frame, the slice left beyond the window and come
back to; a frozen tab (Chromium's lifecycle state, 3 s); a play from n − 12 over the loop and 24 frames on. After each,
once nothing is on its way (at most 15 s), from the view worker's own strip and telemetry:

* the frames held against the want's decoded part, replayed in Node on the same controller over the same steps
  (`expected.mjs`);
* frames still *coming*; frames that crossed the link, and read from the downloader's cache;
* each step's time from its key to its frame's paint; *failed* and *waiting* events; the lossless label.

**Predictions (theory: the code read, and a Node harness over the real downloader).** P1, the frames held are the decoded
part, every gesture, every arm; at G 8 a window under two groups holds two (16 frames: `decodedCount`'s "at least two").
P2, nothing stays *coming*. P3, a frame crosses the link once a run: a frame let go is read again from the cache.
P4, no failure; the lossless label survives the slice leaving and coming back. P5, the play's loop: frame 0 is not in the
order at frame 63 (the order does not wrap, [`ask-model.md`](ask-model.md) §12.7, *not designed*), so its group is asked
at the wrap; on loopback the cache's read hides it (no frame skipped); over the slow link too, the cache holding every
frame after the first pass. **Refuted by** any row with the held frames not the decoded part, a frame still coming, a
frame across the link twice in a run, a failure, a lossless label lost, or a frame near the loop skipped.

## Results

Not yet run.
