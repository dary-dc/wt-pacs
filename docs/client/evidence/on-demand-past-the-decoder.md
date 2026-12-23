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

## 3. Results (2026-12-23, *measured*)

Protocol pushed at `0e3e8c958`, before the first counted run. Raw rows:
[`lab/on-demand-scroll/rows/`](../../../lab/on-demand-scroll/rows/) (`g1024.jsonl`, `ct512.jsonl`, the series'
metadata beside them); every cell `node lab/on-demand-scroll/summary.mjs <rows>`. No run failed, none had a frame
short of kept, no page error. ct512's round 2 was cut twice by the session's limits (24 and 2 rows): both partial
rounds discarded and the round run again whole.

**g1024, rest 0**, medians of 5 rounds (`downShown` / `downWait` ms / `downPaints` / `backShown` / `settleMs` / `held` /
`decodedPerStep`):

| steps/s | today | aa (A/A) | (a) nearer | (b) let go | (c) from kept |
| --- | --- | --- | --- | --- | --- |
| 10 | 1.00 / 28 / 1.00 / 1.00 / 2 / 64 / 0.50 | 1.00 / 24 / 1.00 / 1.00 / 2 / 64 / 0.50 | 1.00 / 27 / 1.00 / 1.00 / 2 / 64 / 0.50 | 1.00 / 24 / 1.00 / 1.00 / 21 / 1 / 1.00 | 1.00 / **2** / 1.00 / 1.00 / 2 / 64 / 0.44 |
| 20 | 0.94 / 29 / 0.94 / 1.00 / 2 / 64 / 0.50 | 0.87 / 37 / 0.90 / 1.00 / 2 / 64 / 0.50 | 0.94 / 34 / 1.00 / 1.00 / 1 / 64 / 0.50 | 0.90 / 38 / 0.95 / 0.87 / 31 / 1 / 1.00 | **1.00** / **2** / 1.00 / 1.00 / 2 / 64 / 0.44 |
| 30 | 0.52 / 27 / 0.67 / 1.00 / 1 / 64 / 0.50 | 0.51 / 28 / 0.52 / 1.00 / 1 / 64 / 0.50 | 0.22 / 32 / 0.97 / 1.00 / 2 / 64 / 0.50 | 0.49 / 26 / 0.56 / 0.52 / 33 / 1 / 0.98 | **0.95** / **2** / 1.00 / 1.00 / 2 / 64 / 0.44 |
| 40 (past saturation) | 0.19 / 24 / 0.30 / 0.75 / 26 / 62 / 0.48 | 0.24 / 23 / 0.43 / 0.79 / 18 / 63 / 0.49 | 0.00 / 24 / 0.86 / 0.86 / 19 / 62 / 0.48 | 0.30 / 22 / 0.41 / 0.22 / 30 / 1 / 0.90 | 0.52 / 16 / 1.00 / 0.83 / 6 / 64 / 0.44 |

`downShown` per round at rest 0 (rounds 0–4): 20/s today 0.86 0.84 0.94 1.00 1.00, aa 0.87 0.81 0.86 1.00 1.00, (c)
1.00 in all five; 30/s today 0.49 0.46 0.52 0.75 0.71, aa 0.49 0.48 0.51 0.86 0.65, (c) 0.95 0.95 0.92 0.98 1.00. Rounds
3 and 4 ran faster in every arm (a drift of the host, which the interleaving shares out). The A/A spread of
`downShown`: 0.00 at 10/s, 0.07 at 20/s, 0.01 at 30/s. With a 1 s rest, (c) shows 1.00 down at 10–30/s and decodes
nothing during the scroll (`decodedPerStep` 0.00: the whole series was decoded in the rest); today is as at rest 0.
*Corrected 2026-12-23:* that cell is a fully decoded *nearby*: its decodes finish before the counted window, the CPU
read and the `progress` events counted open (`run.mjs`, `scroll()`), so it shows no cost of (c) at all.
Mean decode on this host 15–18 ms a frame in today's arm, 21–24 ms in (c)'s (three decoders at work at once);
`cpuBusy` at most 0.45 of the 4 cores (*corrected 2026-12-23*: 0.44 before; the rows' peak is 0.45), so the bound at 40/s is the step-to-paint path, not the cores.

**ct512** (512², 12-bit, decode about 6 ms): see §3.1.

### 3.1 ct512: the decoder keeps up (*measured*, 3 rounds, reported, not gated)

Every arm showed every step's own frame, down and back, at every speed 10–40/s (`downShown` and `backShown` 1.00 in
all 28 cells). Each step's wait: today 6 ms (8 at 40/s), (a) as today, (b) as today down and 6–10 ms back (it decodes
again), (c) 1 ms at every speed. `held` 64 in every arm but (b)'s 1. So 40/s is not past this host's paint path on a
512² frame: g1024's bound there is its frame's size (a 1024² upload in software GL), and on a frame the decoder keeps
up with, the options differ only in wait (c: 5 ms less a step) and memory (b).

### Verdict, by the bar as pre-registered: none clears it

The bar asked a gain of 0.10 at **both** 20 and 30/s. At 20/s today already shows 0.94 of the steps down, so no option
could gain 0.10 there: (c) shows 1.00 (+0.06), (a) 0.94, (b) 0.90. The bar was set before the counted runs and is
kept as set; its error (a cell with less headroom than the gain it asked) is the protocol's, named here, not mended
after the fact.

**Outside the bar** (*measured*, not what the protocol gated on). *Corrected 2026-12-23* (the review's
B1, m1, m2): this paragraph read "only (c) improves the fast scroll", which these rows
cannot say. The memory window on g1024 is 128 frames (256 MiB ÷ 2 MiB a frame) and the series 64, so the submitted (c)
cuts its want at 128 and decodes the whole series at the open: **on this fixture (c) as submitted is the existing
*nearby* preset**, and no *nearby* arm was run to tell them apart. What the rows show is that the frames around the
reader, decoded from the kept copies, make the fast scroll show its path: at 30/s 0.95 of the steps' own frames down
the series against today's 0.52 (A/A 0.01), every frame of the path painted (`downPaints` 1.00 against 0.67), and each
step's wait for its own frame cut from 24–29 ms to 2 ms at every speed from 10/s, at the cost of the whole series
decoded and held (128 MiB; today ends holding as many, scattered) and about 1.4 s of decoder time at the open (64 ×
about 22 ms, over three decoders) whether or not the reader scrolls. What (c) costs on a series longer than the window
(the window held and about 128 decodes at every open, *theory*), and whether a bounded form keeps the gain, are §4's.
(a) paints more frames of the path past 20/s (0.97 a step at 30/s) but fewer of the reader's own (0.22 against 0.52):
a late paint takes the slot the reader's frame lands in. That loss is scoped to this host's paint, a 1024² upload in
software GL (the same path that bounds 40/s); on a GPU a paint is cheaper and the loss smaller (*theory*, not
measured); and (a) cannot clear a `downShown` bar by construction, since it changes only which held frame is painted,
not what is decoded: its gain is `downPaints` alone. Its advocate found no better form. (b) is not a fix for the fast
scroll, by design: going down it runs today's path, and coming back it halves the path shown (0.52 against 1.00 at
30/s), holding one frame (two, counting the one on screen). It is a memory option, for on demand's own promise of only
the frame you look at, which a 64-frame series inside the window cannot show: the memory case is open. A build of (b)
rewrites three of `client/view/controller.test.mjs`'s 79 tests, which assert today's keep-everything (a held frame
painted with no downloader message, a replaced want's frame kept, a scroll through a group after a jump), and under the
patch that file stops at the first, which never settles. Every prediction of §2 held, but today's at 20/s (0.94, not
falling).

**Scope.** One host (4 cores, no GPU, software GL), headless Chromium 159, two synthetic HTJ2K series of 64 frames
that fit the memory window, unchecked frames, loopback; speeds up to 30/s, 40/s past the host's paint path. Not run: a
series longer than the window, a series kept in part, AV1 groups, a phone. The designs were written and fixed by the
session that ran them; no advocate per option fixed them before the run (`CLAUDE.md` §Measurement). The review's
advocates, one per option, each blind to the rows, re-checked them after: (a) and (b) are at their best form for this
scroll; (c)'s best form is bounded (§4).

**For the owner, in plain words.** *Corrected 2026-12-23*: this paragraph said only (c), your idea, helps; on
this series that cannot be told from choosing *nearby*. On demand decodes only the frame you are on. When you scroll
faster than the decoder, each frame comes back a little after you have left it, and today the viewer throws that
work away: on our test series at 30 slices a second only about half the slices you pass are ever drawn. Decoding the
slices around you from the copies already on the device fixes that: 95 % of the slices drawn, each in about 2 ms
instead of about 28 ms. But our series has 64 slices and the memory allows 128, so (c) as written decoded the whole
series at the open, which is exactly what the *nearby* preset (the default) already does; the test did not run
*nearby* beside it, and did not run a series too long to fit. §4 runs both, and a smaller (c) that decodes only 8
slices around you. Painting late frames (a) draws more of the path but fewer of the slices you are actually on, on
this machine's slow software painter; letting frames go (b) is about memory, not speed. By the test I wrote before
running, nothing passed, because at 20 slices a second today was already nearly perfect and the test asked for a
10-point gain there too; that was my test's mistake, not a result against (c). Whether (c) is worth code beside
*nearby* waits on §4.

## 4. Is (c) more than *nearby*, and in which form? (protocol, pre-registered 2026-12-23)

Written by the session that corrects §3 (the fix of the review's B1); it wrote none of the patches. Pushed before the
first counted run (the results cite the commit). Pilot-informed: one uncounted round at 20 and 30/s on the 192-frame
series (§4.1).

**The decision.** Whether (c) earns code beside the *nearby* preset, and in which form. Checked in this order,
simplest first:

1. **`c8` against `c`.** If `c8`'s `downShown` is within twice the A/A spread of `c`'s at the gated cell of both
   fixtures (below), the smaller form stands for (c) from here on; else `c` does.
2. **That form against *nearby*.** It *ties* *nearby* when its `downShown` is within max(2 × A/A spread, 0.05) of
   *nearby*'s at the gated cell of both fixtures. `c` tying *nearby* means (c) as submitted adds nothing *nearby* lacks
   but the preset's name.
3. **The bar against today**, below. *Outcomes:* `c8` stands and clears the bar → `c8` is proposed for a build, its
   case against *nearby* being what it costs at the open and in memory (`heldAtFirstStep`, `heldPeak`, `toFrame0Ms`),
   reported beside it; `c` stands, clears the bar and does not tie *nearby* → `c` is proposed; `c` stands and ties
   *nearby*, or nothing clears the bar → nothing built, and the answer for a reader who wants the fast scroll is the
   *nearby* preset (the release's default).

**Arms.** `today` (the release under `?preset=on-demand`), `aa` (the same again, the A/A arm), `nearby` (the release
under `?preset=nearby`), `c` ([`c-from-kept.patch`](../../../lab/on-demand-scroll/c-from-kept.patch), as submitted, under
on demand), `c8` ([`c8-kept-near.patch`](../../../lab/on-demand-scroll/c8-kept-near.patch), the review's advocate's
`c-best.patch` byte for byte, SHA-256 `c2b53c2e…`: 8 kept frames decoded around the reader, under on demand). (a) and
(b) are not run again: the review found each at its best form and neither changes what is decoded ahead.

**Fixtures.** g1024 at **64** frames (inside the memory window of 128) and at **192** (past it), both made now by
`lab/scripts/gen_htj2k_fixtures.sh g1024` with `FRAMES=64` and `FRAMES=192` and packed by `pack-series` without frame
digests, as §3's; `field` content depends on the frame's index over the count, so the 64 are not the 192's first 64.
Not committed (105 and 315 MB).

**Schedule.** Rest 0 in every arm; speeds 20, 30 and 40 steps/s, 40 past this host's paint path and reported only.
Rest 1000 ms in `today`, `nearby`, `c` and `c8`, for the open's cost alone: there `heldAtFirstStep` is what a reader
who opens the series and stops for a second has paid in decodes; its scroll measures are of a view decoded ahead
before the counted window opens (§3's correction) and are never gated. 27 cells a round in an order shuffled per round
by mulberry32 from seed 20261224 + round; 5 rounds on the 64-frame series, then 5 on the 192. The scroll is §2's: down the
series and back, 2(n − 1) steps.

**Measures**, per run, medians over rounds (`summary.mjs`): §2's, plus `toFrame0Ms` (navigation start to frame 0
painted, on the page's clock), `heldAtFirstStep` (decoded frames held when the first step is taken: the decodes paid
at the open) and `heldPeak` (the most decoded frames held, read off the view's strip every 250 ms from the dial to the
end, in every arm alike). The harness now confirms each origin keeps the whole series in a fresh tab before the first
run (the 192-frame series' cache writes outlast §2's 3 s: 20 s, up to three visits).

**The bar, with headroom.** On each fixture the gated cell is the speed at or under 30/s where today's median
`downShown` is lowest. An arm clears the bar when, at the gated cell of **both** fixtures, its `downShown` exceeds
today's by at least 0.10 and by more than twice the A/A spread (|today − aa|), and its `backShown` and `settleMs` are
not worse than today's by more than twice the spread (or 0.05, 10 ms, whichever is larger). A fixture whose gated cell
shows today above 0.90 has no headroom; the bar there is reported as not testable, not passed.

**Predictions** (*theory*, pilot-informed):

* `nearby` and `c`: the same `downShown` on both fixtures within the tie (on a kept series they ask the same order and
  decode the same count); `heldAtFirstStep` near the window's fill on both, `heldPeak` 64 and 128. *Refuted if* they
  differ by more than the tie.
* `c8`: within twice the A/A spread of `c` at 20 and 30/s (the advocate's blind prediction: within about 0.05);
  `heldAtFirstStep` at most 9, against `c`'s and *nearby*'s tens; `heldPeak` as today's, the frames passed. *Refuted
  if* it falls short of `c` by more than twice the spread.
* today: `downShown` about 0.5 at 30/s on the 64 and lower than 1 on the 192; `aa` within 0.07 of it.
* At rest 1000, `heldAtFirstStep`: today 1, `c8` at most 9, `c` and `nearby` the whole 64-frame series and on the
  192 tens of frames up to the window's 128.
* `toFrame0Ms`: no arm apart from today's by more than its A/A spread (frame 0 rides the opening want alone in every
  arm). *Refuted if* `c`, `nearby` or `c8` is later by more than twice the spread.

**Checked by** the review's recompute script, on the new rows: the schedule's order and the measures recomputed from
the raw events, not from `summary.mjs`.

### 4.1 Pilot (2026-12-23, not counted)

A first round of `today`, `nearby`, `c`, `c8` at 30/s on the 192-frame series found the keep short (frames 186–191
never written before the tab closed), which the 20 s quiet and the fresh-tab check mend. A second, of the five arms at
20 and 30/s, one run a cell: today 1.00 at 20/s and 0.72 at 30/s, `aa` 1.00 and 0.65; `nearby`, `c` and `c8` 0.94 to
1.00 at both; every arm `heldPeak` 128 and `heldAtFirstStep` 1 to 9 at rest 0, so the open's cost does not show at
rest 0 on a full sweep: the rest cells above were added for it. Its rows are not kept as results.

### 4.2 Results (2026-12-23, *measured*)

Protocol pushed at `ead779925` (06:46:33 UTC), before the first counted row (06:48:35). Raw rows:
[`rows/g1024x64.jsonl`](../../../lab/on-demand-scroll/rows/g1024x64.jsonl) and
[`rows/g1024x192.jsonl`](../../../lab/on-demand-scroll/rows/g1024x192.jsonl), the series' metadata beside them; 135 runs
each (5 rounds × 27 cells), every round's order the seed's, recomputed. No run failed, none had a frame short of kept,
no page error; `cpuBusy` at most 0.43 of the 4 cores.

Rest 0, medians of 5 rounds (`downShown` / `downWait` ms / `backShown` / `settleMs` / `toFrame0Ms`):

| series, steps/s | today | aa (A/A) | nearby | (c) as submitted | `c8` |
| --- | --- | --- | --- | --- | --- |
| 64, 20 | 1.00 / 22 / 1.00 / 2 / 212 | 1.00 / 21 / 1.00 / 1 / 212 | 1.00 / 2 / 1.00 / 1 / 246 | 1.00 / 2 / 1.00 / 1 / 260 | 1.00 / 1 / 1.00 / 1 / 250 |
| **64, 30** (gated) | 0.67 / 26 / 1.00 / 1 / 205 | 0.60 / 25 / 1.00 / 2 / 193 | 0.97 / 1 / 1.00 / 1 / 250 | 1.00 / 1 / 1.00 / 2 / 251 | **1.00** / 1 / 1.00 / 1 / 243 |
| 64, 40 (reported) | 0.40 / 20 / 0.97 / 7 / 200 | 0.46 / 22 / 0.90 / 4 / 201 | 0.89 / 4 / 1.00 / 5 / 242 | 0.89 / 5 / 1.00 / 1 / 241 | 1.00 / 4 / 1.00 / 2 / 263 |
| 192, 20 | 1.00 / 21 / 1.00 / 20 / 195 | 1.00 / 20 / 1.00 / 19 / 205 | 1.00 / 1 / 1.00 / 1 / 257 | 1.00 / 1 / 1.00 / 1 / 242 | 1.00 / 1 / 1.00 / 1 / 228 |
| **192, 30** (gated) | 0.70 / 27 / 0.92 / 29 / 200 | 0.72 / 27 / 0.93 / 35 / 216 | 0.95 / 1 / 1.00 / 1 / 254 | 0.98 / 1 / 1.00 / 1 / 234 | **1.00** / 1 / 1.00 / 1 / 225 |
| 192, 40 (reported) | 0.46 / 21 / 0.81 / 23 / 197 | 0.48 / 19 / 0.81 / 28 / 200 | 0.85 / 4 / 1.00 / 3 / 275 | 0.86 / 4 / 1.00 / 5 / 263 | 1.00 / 4 / 1.00 / 4 / 224 |

**The open's cost** (rest 1000, `heldAtFirstStep`, the decodes paid in the first second of a reader who stops): today 1;
`c8` 8 on both series; `nearby` and `c` 64 on the 64-frame series and 128 on the 192 (the window: 256 MiB). At rest 0
every arm holds 1 to 10 frames at the first step, and on a full sweep every arm's `heldPeak` is the series or the window
(64, 128), today's included: the frames passed stay held. `decodedPerStep` 0.44–0.50 on 64 and 0.65–0.67 on 192 in every
arm at rest 0.

**The gated cells** are 30/s on both series (today lowest there at or under 30/s). A/A spread of `downShown`: 0.06 on 64,
0.03 on 192.

1. `c8` against `c`: 1.00 against 1.00 on 64, 1.00 against 0.98 on 192, within twice the spread on both: **`c8` stands
   for (c)**.
2. Against *nearby*: `c8` 1.00 against 0.97 (tie within 0.13) and 1.00 against 0.95 (tie within 0.054, by 0.002); `c`
   ties *nearby* too. On the fast scroll neither form shows more than *nearby* does.
3. The bar: `c8` gains 0.33 on 64 and 0.30 on 192 over today, each above 0.10 and above twice the spread; `backShown`
   and `settleMs` as today's or better (1.00 against 0.92, 1 ms against 29 on 192). **`c8` clears the bar.**

Predictions: `nearby` and `c` tied, as predicted; `c8` within the spread of `c`, as predicted; the open's cost as
predicted. **Refuted:** `toFrame0Ms`. Every arm that decodes ahead paints frame 0 later than today: 25–54 ms on the
gated cells (`c8` 243 against 205 and 225 against 200; *nearby* 250 and 254), against an A/A spread of 12–16 ms.
*Theory*: frame 0 rides the opening want first but its decode shares the cores with the decodes ahead. Not past this
host's paint path at 40/s after all: `c8` shows 1.00 there on both series, `c` and *nearby* 0.85–0.89; §2.1's bound
was decoders competing with the paint, not the paint alone (*measured*, reported only, not gated).

### Verdict, by §4's rules: `c8` is proposed for a build

`c8`, on demand with the 8 frames around the reader decoded from the kept copies, clears the bar on both series, ties
(c) as submitted, and ties *nearby* on the fast scroll. What it has that *nearby* lacks is the open's cost: an open
that stops decodes 8 frames (16 MiB), not the window's 128 (256 MiB); its time to frame 0 is *nearby*'s within twice
the A/A spread. What it costs against today is 25–40 ms to frame 0 and 8
decodes at every open. (c) as submitted is *nearby* under another name and is not proposed.

**Scope.** One host (4 cores, no GPU, software GL), headless Chromium 159 (Playwright 1.63.0), two synthetic HTJ2K g1024
series (64 and 192 frames, `field` content, unchecked), kept whole, loopback, a full sweep down and back at 20–40
steps/s. This host ran faster than §3's (today 0.67 at 30/s on the 64 against 0.52 then): times are compared only
between arms of one run. Not run: a series kept in part, AV1 groups, a rocking or stopping scroll, a reader who jumps,
a phone. A build is a product change, timed against its parent as the standing rules ask, with its tests.

**For the owner, in plain words (§4).** The smaller version of your idea works: decoding just the 8 slices around you
from the copies already on the device shows every slice of a fast scroll (at 30 a second, all of them, against about
70 % today), on a short series and on one too long to fit in memory. It does as well on the scroll as the *nearby*
preset, which is the default and already decodes everything around you that fits. Where it differs is what an open
costs: if you open a series and do not scroll, *nearby* decodes 128 slices (256 MiB) and this decodes 8. The price
against today's on demand is a first picture about 30 ms later and 8 decodes at each open. So (c) is worth code only
as this small form, and only if on demand should stay a choice beside *nearby*: whether it should is yours.
