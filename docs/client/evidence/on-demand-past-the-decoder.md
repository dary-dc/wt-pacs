# On demand past the decoder's rate: which option makes a fast scroll show its path

**Question** ([`../design.md`](../design.md) §Open, *On demand past the decoder's rate*; §Known limits, *On demand's fast
scroll*). Under *on demand*, with every frame of the series already kept coded on the device, a scroll faster than the
decoder shows little of its path: each step wants its own frame alone, a frame decoded after the reader passed it is
never painted, and those late frames stay held. Which of three options makes such a scroll show its path, and is any
worth its code?

* **(a) Nearer.** A late frame is painted when it is nearer the reader's position than the frame on the canvas.
* **(b) Let go.** On demand holds the reader's frame alone; a frame passed is let go as the next lands.
* **(c) From kept** (the owner's idea, the first candidate). On demand decodes the frames around the reader from the
  device's kept copies, as *nearby* decodes, and asks the link for no frame but the reader's own.

Written 2026-12-23 by a worker session. Designs §1, protocol §2, both pushed before the first counted run (§3 cites the
commit). Nothing adopted: each option is a patch of the release's client on the measuring branch alone.

## 1. A design per option, on the release's code

The release's controller (`client/view/controller.js` at `2e57ee97a`) under *on demand*: `decode: 1`, so `#parts()`
sends `[current]` as the want; `FrameStore`'s budget is the memory window (256 MiB of decoded frames) in every preset;
`#arrived` repaints only when the frame that landed is `current`. The downloader (`client/transport/downloader.js`,
`serveKept`) reads a want's frames the cache holds as the decoders free, up to `decoders × perDecoder` (3 × 2), and
drops from its queue a frame read for an earlier want that no decoder has begun; a frame a decoder has begun finishes
and reaches the controller: the late frame.

| | (a) nearer | (b) let go | (c) from kept |
| --- | --- | --- | --- |
| patch | [`a-nearer.patch`](../../../lab/on-demand-scroll/a-nearer.patch) | [`b-let-go.patch`](../../../lab/on-demand-scroll/b-let-go.patch) | [`c-from-kept.patch`](../../../lab/on-demand-scroll/c-from-kept.patch) |
| lines (+/−) | 14 / 2, `controller.js` | 3 / 1, `controller.js` | 10 / 2, `controller.js` and `view-worker.js` |
| what changes | `#toPaint()`: the current frame, or on demand while it is not here, the held frame nearest it when nearer than `#onScreen`; `#arrived`, `show` and the paint loop paint that | the store's budget is 1 frame under `decode: 1` (2 g in groups, as today) | `#parts()`: under `decode: 1` with frames kept, the one order (`wantOrder`) filtered to the reader's frame and the kept ones, cut by `decodedCount` at the memory window; the view worker sends the want again once the client is linked, so the kept frames are known |
| memory held | as today: late frames held up to the window | one frame | up to the memory window, around the reader (today's worst case, filled on purpose) |
| decoder work | as today | as today | the window's frames decoded from the cache whether or not the reader visits them: on the 64-frame fixture, all 64 at the open |
| link use | as today | as today: a step back decodes again, from the cache | none for a kept frame; the reader's own frame from the link when not kept, as today |
| what the reader sees | while waiting, a frame nearer than the one shown; the slice number reads the reader's frame with `· …`, as it does today while a frame is awaited (`numberOf`, `client/viewer/screen.js`) | as today going forward; a step back waits on a decode | the frames around the reader ready, as under *nearby* |
| what *nearby* already does that (c) reuses | — | — | the whole asking path: `wantOrder`'s order (three groups ahead for one behind once a direction is set), `decodedCount`, the store's farthest-first eviction, the downloader's `serveKept` reading the cache in the want's order and dropping what is no longer near. On a series kept whole, (c) asks exactly what *nearby* asks |

**Left to a build, not in the patches.** (c) in groups (an AV1 series, `g > 1`): the downloader widens a want to whole
groups (`wholeGroups`), so a group kept in part would ask the link for its other frames; a build filters by whole groups
kept. (c)'s re-want once linked would be on demand's alone (the patch sends it in every preset; only on demand is run).
(a) under a level series paints the level picture or the whole, whichever `#shownFrame` holds, as today.

## 2. Protocol (pre-registered)

**The decision.** The option to build, or none. *Outcomes:* one option clears the bar → it is the one proposed for a
build (a product change, reviewed and timed against its parent as the standing rules ask); several clear it → the
largest gain at 30 steps/s, and within 0.05 of it the fewer lines; none clears it → nothing built, the known limit
stays as written.

**The product's viewer, the real thing.** `client/viewer/` served by `server/dev-server.py`, the series by the
release's `series-server` over WebTransport on loopback, the `ts` client, headless Chromium 159.0.8154.112
(Playwright 1.63.0) in a persistent profile, so the downloader's cache is in OPFS on disk. Each arm is a copy of the
page's files with its patch applied, on a static host of its own: an origin, so a cache, of its own. Before the first
run each origin keeps the whole series (a *whole-series* visit until every frame is held). Every run opens a fresh tab
under `?preset=on-demand`: nothing decoded, every frame kept, so each frame the scroll wants is a miss of the decoded
store and a hit of the kept one; no page-cache lever is used (the OS may hold the OPFS files in its page cache in every
arm alike). `?scroll=1` (`lab/viewer/hooks.js`) records the view worker's `shown`, `waiting`, `withheld` and `progress`
events and steps the page on a timer, as the lab's trace does. Harness: [`lab/on-demand-scroll/run.mjs`](../../../lab/on-demand-scroll/run.mjs);
measures: [`summary.mjs`](../../../lab/on-demand-scroll/summary.mjs).

**The scroll.** Frame 0 shown, then a rest, then one step every 1000/s ms, down the series (1 … 63) and back
(62 … 0), 126 steps; the run ends when the last step's frame is painted or 5 s after it.

**Arms and cells.** `today` (the release), `aa` (the release again, the A/A arm), `a`, `b`, `c`; speeds 10, 20, 30 and
40 steps/s; rest 0 in every arm, and rest 1000 ms in `today` and `c` (c decodes during a rest; the others do not).
28 cells a round, in an order shuffled per round by mulberry32 from seed 20261223 + round. **g1024**: 5 rounds;
**ct512**: 3 rounds, run after g1024.

**Measures, per run** (`summary.mjs`; medians over rounds):

* `downShown`, **primary**: of the 63 steps down the series (frames never decoded in this tab), the share whose own
  frame was painted before the next step.
* `downWait`, `downP90`: ms from a step to its own frame painted, over those steps.
* `downPaints`: paints of a new frame during the sweep down, per step (the frames painted against the steps).
* `backShown`, `backWait`, `backPaints`: the same over the 63 steps back.
* `settleMs`: the last step to its frame painted. `held`: decoded frames held at the end. `decodedPerStep`: frames
  decoded during the scroll, per step. `cpuBusy`: the machine's busy share over the scroll (`/proc/stat`).

**The bar.** On g1024, rest 0, at **both 20 and 30 steps/s** (past today's rate, before the machine's, see below): the
option's `downShown` exceeds today's by at least 0.10 **and** by more than twice the A/A spread (|today − aa|) at that
cell; and its `backShown` and `settleMs` are not worse than today's by more than twice the A/A spread (or 0.05, 10 ms,
whichever is larger). `held` and `decodedPerStep` are costs, reported, not gated. ct512 is the case where the decoder
keeps up: reported, not gated.

**Where the machine saturates (from the pilot, §2.1).** At 40 steps/s, (c) with every frame decoded before the first
step still painted only about half the steps' frames before the next step: the step-to-paint path (page → view worker
→ software GL in SwiftShader), not the decoder, is the bound. Nothing is claimed at 40 steps/s; it is run and
reported as past saturation.

**Predictions** (*theory*, written after the one-round pilot of §2.1, so pilot-informed):

* today: `downShown` near 1 at 10/s, falling at 20/s and about half at 30/s on g1024 (decode ≈ 18–20 ms a frame, and a
  step's frame waits on its read, decode and paint); `backShown` near 1, since the frames passed going down are held.
* (a): `downPaints` above today's past 20/s, and `downShown` **below** today's (the paint loop spends itself on late
  frames); fails the bar. *Refuted if* its `downShown` clears the bar.
* (b): `downShown` as today; `backShown` falls to about `downShown` (every step back decodes again); `held` 1; fails
  the bar. *Refuted if* `backShown` stays within the A/A spread of today's.
* (c): `downShown` near 1 at 20 and 30/s even at rest 0 (the decoders work ahead in the scroll's direction); clears the
  bar. *Refuted if* its gain at 20 or 30/s is under 0.10 or within twice the A/A spread.

### 2.1 Pilot (2026-12-23, not counted)

One round of `today`, `a`, `b`, `c` on g1024 at 10–40/s, and one of the four at 25/s on ct512, to choose the fixture
and the speeds; its rows are not kept as results. What it chose: g1024, since ct512 decodes in about 6 ms and every arm
showed every step at 25/s; speeds 10–40, since 50/s was past the paint path's bound.

## Fixtures and limits

* **g1024**: 64 synthetic frames, 1024 × 1024, one 16-bit sample, `field` content (`docs/FIXTURES.md`; compresses
  about 1.25:1, so about 1.6 MB a coded frame), HTJ2K, made by `lab/scripts/gen_htj2k_fixtures.sh` (OpenJPH 0.31.0,
  `FRAMES=64`). **ct512**: 64 frames, 512 × 512, 12-bit signed, CT-like content, the same generator. Packed with
  `pack-series`, **without frame digests**: every frame unchecked (the check is a hash of the decoded samples,
  small beside a decode). Not committed (100 MB); remade by the generator.
* The host: one cloud container, 4 cores (Xeon 2.1 GHz), 15 GiB, no GPU, software GL. Times are quoted only between
  arms interleaved on it, never as a phone's: a phone's decoder and painter have other rates, so the speeds where each
  option matters move.
* One series length (64, every frame inside the memory window); a series longer than the window is not run.
