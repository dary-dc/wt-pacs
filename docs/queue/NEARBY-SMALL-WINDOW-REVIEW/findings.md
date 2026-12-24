# NEARBY-SMALL-WINDOW-REVIEW: findings

Blind review (§Reviews) of `claude/nearby-small-window` at `2ef69c294` (draft PR 802 into `claude/release-v0`), 2026-12-24, by
a session that wrote none of it. Node v22.24.0 in one cloud container; the Chromium runs were not repeated (no WASM build tools, no
series built here).

## Checked, held

* **Protocol before the first counted run.** `7539788a2` (02:31:57 UTC) holds the protocol, `run.mjs`, `expected.mjs`, `order.py`,
  `serve.sh`; the first row is stamped 02:32:29; none of the harness changed after it; the protocol section's text is unchanged
  but for its heading.
* **The rows are what the page says.** 472 rows, 40 runs (16 exact-only of 10 rows, 24 pair of 13), 20 arms twice, seed 20261224.
* **The table recomputed** by an independent script from the rows: held = decoded part, coming, failed, link frames and cache reads
  a run, lossless, loop skips and slowest step match every cell (the steps' denominator is `steps_painted`, as `summary.py` says).
* **`?held=N`.** The levers test passes; refusal of `0`, `-4`, `2.5`, `x` and an empty value by name. The product files touched
  (`view.js`, `view-worker.js`, `viewer.js`, `head.js`) only carry the lab field to the `Controller`'s existing `budget` and the
  opening want; inert without `lab/`. No simpler form found. Comment budget ok. `crafted.mjs` not rerun (needs a build).
* **Mutant: a downloader that ends its run at every want** (`serveWant`'s `head === Math.min(...wanted)` return removed): the new
  burst test fails (W = 16, frames 0–15 twice). Measured here.

## B1 (blocks): the harness fix's evidence is refuted, and its explanation is unsupported

The page (§Read in the code, *The test harness*) and the row's Result say the new test *a burst of steps faster than the frames
land fetches no frame twice* "fails on the old harness". **Measured here: it passes on the old harness**, 5 of 5 runs (the
downloader called in place, the line before `a8531222d`). It also passes on both harnesses with the steps synchronous, a task
apart, 5 ms apart with a 20 ms decode, 2 ms apart with a 40 ms decode, and with every fill frame 5 or 20 ms on the wire, at
W = 16 and 32 (probes not committed). In the test as written every step awaits a task while decodes are microtasks, so the
frames land between steps: the burst is not faster than the frames land. The mutant above is already killed by the release's own
test *a group in flight when the want moves is not asked again from its keyframe*, so the new test adds no kill shown.

The re-ask the row saw in its uncommitted harness (frames 32–38 twice) is dismissed as "which a browser cannot do". *Theory, the
code read:* `downloader.js`'s `command` handles a `want` after `await live()`, which awaits `resuming` and a re-dial, while an
`ack` is handled at once. So in a browser too an ack overtakes the want sent before it whenever `live()` is pending: a session
resuming after a silence, a network change, the first dial. That is a phone's case, and the owner's fault is unreproduced.

## M1: the slow link is below its best

At 4 Mbit/s the pair's 7.3 kB frames (467 870 B / 64, *derived*) cross in about 15 ms, so the slow arm repeats loopback (the page
says so: "a link slower than the decode is not reached"). The exact series (78 kB a frame, about 156 ms at 4 Mbit/s, *derived*),
the one fixture whose frames land slower than a 150 ms scroll, was run on loopback only.

## Minor

* m1. The play has no held check: "after every gesture" (432 of 432) is every gesture but the play.
* m2. *Lossless*'s exact frames are not counted on the link (the page says so); the verdict's "nothing is sent twice" is the view
  session's.
* m3. `expected.mjs` replays the same `Controller`, so the held check shows the build does what its rule says, not that the rule
  is right; the rule's 0-behind at a group's first frame is the likeliest thing a reader sees as wrong (the page names it).

Not ready to merge: B1 and M1 go to NEARBY-SMALL-WINDOW-FIX and its review.
