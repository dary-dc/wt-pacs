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
  sent before it; a burst of steps so called re-asked a group from its keyframe (frames 32–38 twice). The harness's
  messages are now tasks, as between workers. **Corrected 2026-12-24** (the fix review): this page said the burst test
  *fails on the old harness*; the review measured it passing there, 5 of 5, and under every faster burst it tried, and
  its one mutant is killed by an older test. The test is removed; the re-ask it meant is the next item's.
* *A want held by a dial* (found by the review, reproduced by the fix). The downloader set a `want` only after `await
  live()`, while an `ack` is handled at once. Whenever `live()` waits (a session resuming after a silence, a network
  change, a re-dial), acks sent after a want are applied before it, and the want then asks again the frames they let
  go. *Measured, Node harness:* steps while the re-dial is held, decodes at 20 ms: frame 16 on the wire twice at W = 16
  on `2ef69c294`; with the dial not held it passes, so the dial is the cause. **Fixed** (`client/transport/downloader.js`,
  `command`): the want is set at once, in its place among the acks, and only its serving waits on the session.
  Tests: *a want held by a re-dial asks no acknowledged frame again* (fails on `2ef69c294`) and *a want held by a
  re-dial is served once the session is back* (kills the mutant that sets the want but serves it only at the next want).
  A browser's order is the harness's (each message a task); no browser run holds a dial, so the fault is not shown
  there, nor whether the owner's report is this.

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

**Verdict, with its scope.** Under windows of 4 to 32 frames *nearby* holds the order's frames, leaves nothing on its
way, sends nothing twice and keeps *lossless* through being let go. One 64-frame 512 × 512 cine, its AV1 view at G 8 and
its exact series at G 1, loopback and one 4 Mbit/s link (the exact series over it in §Rerun), headless Chromium on one
container; no phone, no tomosynthesis volume, no level series. **Corrected 2026-12-24:** this said "no fault"; one fault
was found by the review and fixed, *a want held by a dial*, shown in the Node harness only (no run here holds a dial).

**For the owner, in plain words.** We made the window small on purpose (a lab address option, `?held=8` and the like)
and drove the real viewer through every movement the row listed, now also with full-quality pictures over a slow link.
In every case it kept exactly the pictures its rule says, fetched each picture from the server only once, and re-read
anything it had let go from the device, not the network. One real fault was found by reading the code: if the
connection was being re-opened (after a silence or a network change) while you moved, pictures that had already
arrived could be fetched a second time. That is fixed and tested. Two things can look like faults and are not: with
pictures coded in groups of 8 it always keeps at least two whole groups (so a "small" window can hold more than asked),
and right after entering a new group nothing behind you is kept, so the first step back waits a moment. Whether the
fault you saw was the re-opened connection we cannot tell: the series, the device and the movement would let a run aim
at it.

## Rerun: the exact series over the slow link (pre-registered 2026-12-24, by the fix's session, before its first run)

**Decides.** Whether *nearby* still fetches each frame once and holds the decoded part when frames land slower than the
steps, which the first runs did not reach (their slow arm's frames crossed in about 15 ms). A frame twice, a held set not
the decoded part, or a frame left coming is a fault: a failing test and its fix, or its own row. None: the verdict's scope
gains a link slower than the steps, for this series.

**Fixture and hosts.** As §Protocol, the exact series `usb_cine` (HTJ2K, G 1, 4 995 047 bytes) alone, now also through
`serve.sh`'s link (8768: 4 Mbit/s, 20 ms each way, WebTransport). Built on this branch at the fix (`client/transport/downloader.js`
as *A want held by a dial* says). One cloud container, headless Chromium; behaviour and order only.

**Arms.** Windows 4 and 16, `?client=ts`, each twice, in `order.py exact-slow-link`'s order (seed 20261224); each run is
§Protocol's, by the same `run.mjs`, into `rows/2026-12-24-exact-slow-link.jsonl`.

**Predictions (*derived*).** A frame is 78 kB (4 995 047 / 64), about 156 ms on the link: slower than the slow scroll's
150 ms a step and far slower than the fast keys, so the link falls behind. P1 to P4 hold as in §Protocol: held = decoded
part after every gesture, nothing coming, each frame once a run (64 less the opening's window), no failure. P6, many
steps over 50 ms (a reader waits on the link), none quoted as a reader's time. **Refuted by** any row breaking P1 to P4.

### Results (2026-12-24, 4 runs, protocol at `7305958d1`)

*Measured*, in the seeded order, rows [`lab/viewer/small-window/rows/2026-12-24-exact-slow-link.jsonl`](../../../lab/viewer/small-window/rows/2026-12-24-exact-slow-link.jsonl),
table by `summary.py`; the branch at `7305958d1` (the fix in), the series built here by `scripts/demo-series.sh` (sizes as §Protocol).

| arm | client | window | runs | held = decoded part | coming | failed | link frames a run | from cache a run | loop skipped | steps > 50 ms | slowest step ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exact-only-slow-link | ts | 4 | 2 | 18 of 18 | 0 | 0 | [60, 60] | [143, 146] | 0 | 19 of 198 | 172 |
| exact-only-slow-link | ts | 16 | 2 | 18 of 18 | 0 | 0 | [48, 48] | [173, 173] | 0 | 11 of 232 | 82 |

P1 to P4 held: each frame crossed the link once a run (64 less the window, the loopback arms' counts), nothing coming, no
failure, no run missed. P6 is **refuted as derived**: 156 ms a frame against 150 ms a step is 6 ms behind a step, which a
window's lead absorbs. Only the first slow pass crosses the link (everything after it is read from the cache), and there
the link shows at a window of 4: 17 of 113 painted steps over 50 ms, slowest 168 ms, and 13 of 126 steps never painted
(the reader moved on first), against 0 of 126 over 50 ms on loopback; at 16 frames the lead hides it (slowest 37 ms
against 18). Times are one container's, not a reader's wait. **Scope:** the link is slower than the steps by 4 % only and
on one pass; a link several times slower than the steps, and a re-dial during the runs, are not reached here.
