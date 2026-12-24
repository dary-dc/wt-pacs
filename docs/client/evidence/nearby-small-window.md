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

## Results (2026-12-24, 40 runs, protocol at `7539788a2`)

*Measured*, every arm twice, in the seeded order, on the fixture and hosts above; rows:
[`lab/viewer/small-window/rows/2026-12-24.jsonl`](../../../lab/viewer/small-window/rows/2026-12-24.jsonl), table by
`summary.py`. "Link frames a run" counts the optimal-quality (or exact-only) session's frames after the opening's fill;
the exact frames of *lossless* come over the exact series' own session and are not in it.

| arm | client | window | runs | held = decoded part | coming | failed | link frames a run | from cache a run | lossless kept | loop skipped | steps > 50 ms | slowest step ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exact-only | ts | 4 | 2 | 18 of 18 | 0 | 0 | [60, 60] | [142, 144] | 0 of 0 | 0 | 4 of 210 | 170 |
| exact-only | ts | 8 | 2 | 18 of 18 | 0 | 0 | [56, 56] | [148, 148] | 0 of 0 | 0 | 3 of 217 | 65 |
| exact-only | ts | 16 | 2 | 18 of 18 | 0 | 0 | [48, 48] | [173, 173] | 0 of 0 | 0 | 8 of 232 | 74 |
| exact-only | ts | 32 | 2 | 18 of 18 | 0 | 0 | [32, 32] | [196, 196] | 0 of 0 | 0 | 11 of 248 | 76 |
| exact-only | ws | 4 | 2 | 18 of 18 | 0 | 0 | [60, 60] | [143, 144] | 0 of 0 | 0 | 3 of 210 | 176 |
| exact-only | ws | 8 | 2 | 18 of 18 | 0 | 0 | [56, 56] | [149, 151] | 0 of 0 | 0 | 5 of 215 | 71 |
| exact-only | ws | 16 | 2 | 18 of 18 | 0 | 0 | [48, 48] | [173, 173] | 0 of 0 | 0 | 10 of 232 | 102 |
| exact-only | ws | 32 | 2 | 18 of 18 | 0 | 0 | [32, 32] | [196, 196] | 0 of 0 | 0 | 6 of 248 | 74 |
| pair | ts | 4 | 2 | 24 of 24 | 0 | 0 | [48, 48] | [232, 232] | 4 of 4 | 0 | 5 of 234 | 72 |
| pair | ts | 8 | 2 | 24 of 24 | 0 | 0 | [48, 48] | [232, 232] | 4 of 4 | 0 | 5 of 234 | 71 |
| pair | ts | 16 | 2 | 24 of 24 | 0 | 0 | [48, 48] | [232, 232] | 4 of 4 | 0 | 8 of 234 | 72 |
| pair | ts | 32 | 2 | 24 of 24 | 0 | 0 | [32, 32] | [256, 256] | 4 of 4 | 0 | 9 of 248 | 99 |
| pair | ws | 4 | 2 | 24 of 24 | 0 | 0 | [48, 48] | [232, 232] | 4 of 4 | 0 | 5 of 234 | 72 |
| pair | ws | 8 | 2 | 24 of 24 | 0 | 0 | [48, 48] | [232, 232] | 4 of 4 | 0 | 3 of 234 | 54 |
| pair | ws | 16 | 2 | 24 of 24 | 0 | 0 | [48, 48] | [232, 232] | 4 of 4 | 0 | 4 of 234 | 75 |
| pair | ws | 32 | 2 | 24 of 24 | 0 | 0 | [32, 32] | [256, 256] | 4 of 4 | 0 | 15 of 248 | 91 |
| pair-slow-link | ts | 4 | 2 | 24 of 24 | 0 | 0 | [48, 48] | [232, 232] | 4 of 4 | 0 | 5 of 234 | 80 |
| pair-slow-link | ts | 8 | 2 | 24 of 24 | 0 | 0 | [48, 48] | [232, 232] | 4 of 4 | 0 | 6 of 234 | 69 |
| pair-slow-link | ts | 16 | 2 | 24 of 24 | 0 | 0 | [48, 48] | [232, 232] | 4 of 4 | 0 | 9 of 234 | 77 |
| pair-slow-link | ts | 32 | 2 | 24 of 24 | 0 | 0 | [32, 32] | [256, 256] | 4 of 4 | 0 | 20 of 248 | 68 |

Every prediction held; no run missed, no page error. Each frame crossed the link once a run (64 less the opening's
window: 1.00× the frames needed, so 1.00× their bytes, *derived*); every frame let go and wanted again was read from the
downloader's cache. The slowest steps (168–176 ms) are the exact-only series' rock at a window of 4: one step outside the
window, waiting on a cache read and a software HTJ2K decode. Times are one container's (the Node tests ran beside runs 9 to 12), not a reader's wait.

**Where the host limits it.** 4 Mbit/s carries the 468 kB series in about a second, so the slow link never fell behind a
150 ms scroll: a link slower than the decode is not reached. The WebSocket is not run over the emulated link (the relay
carries UDP). The frozen tab is Chromium's lifecycle freeze, not a hide by the window manager. "None let go is painted as
another" is read, not measured: the store and the paint key every frame by its index (`client/view/store.js`,
`#shownFrame` in `controller.js`).

**Read in the code, beyond the runs** (*theory*):

* *The store's trim against decodes in hand.* A frame landing after the want moved on is held, then the frame the want
  ranks last goes: one outside the want first. A wanted frame can be let go only when the want's decoded part is larger
  than the budget, which only a level series makes (its level pictures and its wholes both wanted); no fixture here has one.
* *Exact frames in the same budget.* An exact frame takes a view frame's place; let go, its slice is never asked as a
  view frame again, and its exact frame is asked again once the slice is near: the label read *lossless* in 48 of 48 (pressed, and come back to).
* *A window under two groups* holds two (16 frames at G 8): at `?held=4` the tab holds four times the frames asked. As
  designed: one group alone would let the reader's own group go at every boundary. At the default window this is at most
  one frame over the 256 MiB (`dbts_b1`: 15 frames fit, 16 held, 17 MB a frame, *derived*).
* *The test harness.* `client/view/window.test.mjs` called the downloader in place, so an ack could overtake the want
  sent before it, which between workers it cannot (`consumer.js` posts both on one port). So called, a burst of steps
  re-asked a group from its keyframe (frames 32–38 twice); with each message its own task it does not, in the harness
  and in all 40 runs. Fixed on this branch: the harness's messages are tasks, and *a burst of steps faster than the
  frames land fetches no frame twice* fails on the old harness and on a downloader that ends its run at every want.

**As designed, and may look wrong to a reader.** At G 8 the window is whole groups, so how much is ready behind depends on
the place in the group (reading forward, *derived* from `wantOrder` and `decodedCount`):

| window | at a group's first frame | at its fourth | at its last |
| --- | --- | --- | --- |
| 4, 8 or 16 frames (two groups held) | 15 ahead, 0 behind | 12 ahead, 3 behind | 8 ahead, 7 behind |
| 32 frames (four groups) | 23 ahead, 8 behind | 20 ahead, 11 behind | 16 ahead, 15 behind |

So at a group's first frame a step back waits on the group behind, read again and decoded. At G 1 the window runs three
ahead for each one behind (4: 2 and 1; 8: 5 and 2; 16: 11 and 4; 32: 23 and 8). A cine's loop wraps out of the order:
at frame 63 frame 0 is not wanted, so its group is read at the wrap (ask-model.md §12.7, *not designed*); the cache hid
it in every run, no frame skipped.

**Verdict, with its scope.** No fault of *nearby* under windows of 4 to 32 frames: the frames held are the order's,
nothing stays on its way, nothing is sent twice, *lossless* survives being let go. One 64-frame 512 × 512 cine, its AV1
view at G 8 and its exact series at G 1, loopback and one 4 Mbit/s link, headless Chromium on one container; no phone,
no tomosynthesis volume, no level series, no link slower than the decode.

**For the owner, in plain words.** We made the window small on purpose (a lab address option, `?held=8` and the like)
and drove the real viewer through every movement the row listed. In every case it kept exactly the pictures its rule
says, fetched each picture from the server only once, and re-read anything it had let go from the device, not the
network. Two things can look like faults and are not: with pictures coded in groups of 8, it always keeps at least two
whole groups (so a "small" window can hold more than asked), and right after entering a new group nothing behind you is
kept, so the first step back waits a moment. We could not reproduce "not working correctly": the series, the device
and the movement where you saw it would let the next run aim at it.
