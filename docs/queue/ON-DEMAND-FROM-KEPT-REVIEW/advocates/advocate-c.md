# Advocate for (c) "from kept": blind review of `c-from-kept.patch`

Written 2026-12-23 by an advocate session. It saw no results. Paths are relative to the blind tree.

## 1. Does the patch implement §1?

Yes. It applies cleanly (`patch --dry-run -p1`: both files pass) and `node --check` passes.
* **How kept is learned.** `client.kept` (`client/transport/consumer.js:60`) is filled by the downloader's
  `{kind:"kept"}` (`downloader.js:809`, posted in `start()` after `openCache`) and by `cached`/`uncached`. The `started`
  message comes after `firstDial()` (`downloader.js:925-931`), and the port delivers messages in order, so `kept` is complete when
  `await connecting` returns (`view-worker.js:94`). The re-want there is therefore correct. It also means (c) starts
  decoding the kept frames only once the link is up: on an offline reopen, or a slow dial, it does nothing more than today.
* **Asks the link for nothing but the reader's frame.** `order = kept ? all.filter((i) => i === this.current || kept.has(i)) : all`.
  The downloader asks the wire only for `[...order].filter((i) => !cache?.has(i))` (`serveWant`), so only `current` can go to the link.
  There is one transient exception: the controller's `kept` lags the cache. A frame the cache dropped is still listed until
  its `uncached` arrives, and in that window it is asked of the wire. This is rare and harmless.
* **Leaks into other presets.** The patch adds `controller.show(controller.current)` in every preset. Outside on demand it is
  almost a no-op: the step is 0, so the direction is unchanged, and `store.want` dedups via `same(misses, #owed)` (`store.js:79`). Under
  *nearby* it still repaints frame 0 if frame 0 is held: one extra paint and one extra `shown` event. Under on demand in
  the `c` arm it emits a second `shown` for frame 0. That cannot touch the sweep measures, which only look at events after
  `from` (`run.mjs:133`). In groups (`g > 1`), `decodedCount` and `wholeGroups` widen the want to whole groups, as §1 already flags.
  `#askExactAhead` (`controller.js:403`) now searches a 64-frame decoded part, but only among slices the user already
  pressed: that is not a new kind of ask.
* No bug that changes the measured cells.

## 2. Is it the option's best form?

* **On this fixture the patch is *nearby*, not a new option.** `#window = budget`. That is `memoryWindow` (`controller.js:76`):
  256 MiB / (1024·1024·2) = 128 frames on g1024, more than n = 64, so `decodedCount(order, 128, 1)` decodes the whole series
  at the open. The doc says so itself: "On a series kept whole, (c) asks exactly what *nearby* asks". This is where (c)
  overstates itself as an *on demand* option. It breaks the preset's own promise (`presets.js:8`, "only the frame you look at"):
  it fills the memory window on purpose and decodes frames the reader never visits.
* **Frame 0 is not slowed.** Frame 0 rides the opening want alone (`openingWant`, `decode: 1`), and the re-want only comes
  after the dial. Frame 0 is also `order[0]`. What the open does compete with is the paint path: 3 decoders busy for about
  64/3 × 19 ms ≈ 0.4 s of front-loaded work, on 4 cores, beside SwiftShader. That is theory.
* **Its best honest form is a bounded lead: `adv/c-best.patch`, 13 changed lines (+11 / −2).**
  * `KEPT_NEAR = 8` frames, at most the window, decoded from the kept copies around the reader. With a direction set,
    `wantOrder`'s 3:1 split gives about 6 ahead and 2 behind; the 2 behind are already held.
  * The re-want becomes `store.want(controller.want(), controller.decodeFirst)` just before `store.link(...)`.
    `store.want` sends nothing while `downloader` is null, and `link` sends only if the result differs from `sent`.
  * So no repaint and no extra `shown`, and it is an exact no-op in every other preset.
  * Memory stays as today's: frames passed are held up to the window; nothing is filled on purpose.
  * Decoder work is roughly the frames visited plus 8.
  * With `KEPT_NEAR = Infinity` it is the submitted patch.
* **A series longer than the window** (for example 300 frames on g1024, window 128).
  * Submitted patch: 128 decoded at the open whatever the reader does, about 2.4 CPU-s, and 256 MiB held. In steady state it does
    one decode per step ahead and evicts farthest-first. After a mid-series turn about 32 frames behind are held, and the
    decoders refill the new direction nearest-first. That is nearby's behaviour.
  * Bounded form: a constant 8-frame lead, and held grows with the frames visited.

## 3. Is the protocol fair?

* **The 64-frame fixture flatters (c)'s cost, not its benefit.** Every frame is visited going down, so decoding the whole
  window wastes nothing here. `decodedPerStep` and `held` come out near today's: today also ends holding the late frames
  plus every frame it painted. On a real series those two are where (c) pays, and that case is not run.
* **Rest 1000 hides the cost completely.** The 64 decodes (about 0.4 s) finish during the rest, which is before `from`, before `before = cpu()` and
  before the `progress` events counted (`run.mjs:128-133`, `summary.mjs:31,36`). So `decodedPerStep` is ≈ 0 and `cpuBusy`
  excludes it. It is not gated, which is right, but it is a picture of fully decoded *nearby*, not of on demand.
* **No `nearby` arm.** The bar cannot tell (c) apart from "pick the nearby preset", which on a kept series also asks the link
  nothing. One `nearby` cell at rest 0 would show whether (c) adds anything beyond a preset that already exists.
* **What the bar does not see:**
  * a reader who opens and stops (the decodes are wasted);
  * a partly kept series;
  * series longer than the window;
  * groups (AV1);
  * a slow or failed dial, which delays (c)'s start;
  * time to first frame;
  * memory pressure and battery on a phone.
* **Fairness to (a) and (b).** They keep on demand's contract, and (c) is allowed to drop it. The gated measure, `downShown`,
  rewards exactly what (c) drops. The protocol should state that trade in its verdict.

## 4. Predictions (theory, written blind)

* **(c) as submitted, g1024, rest 0.**
  * `downShown` ≈ nearby's: near 1 at 20/s, high at 30/s (≥ 0.85), bounded by the paint path rather than the decoder. Clears the bar.
  * `backShown` ≈ 1; `held` 64; `decodedPerStep` ≈ 0.5, about today's.
  * `cpuBusy` is higher than today's in the first ~15 steps.
* **(c) at rest 1000.** About the pilot's "every frame decoded" case, with the paint path as the only bound.
* **`c-best` (lead 8).**
  * `downShown` within about 0.05 of the submitted patch at 20 and 30/s. It could be slightly better at the start (less front-loaded contention), or slightly worse if a stall longer than 6 steps (about 200 ms at 30/s) empties the lead.
  * At rest 1000 it is no better than at rest 0.
* **Series longer than the window.**
  * Submitted (c): `downShown` and `backShown` as on the 64-frame fixture, but a constant 256 MiB held and about 128 decodes paid at every open, so `decodedPerStep` falls well below 1 only if the reader visits most of the window.
  * `c-best`: the same `downShown`, held and decodes ≈ frames visited + 8.
