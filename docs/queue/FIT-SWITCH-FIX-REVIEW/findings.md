# FIT-SWITCH-FIX-REVIEW: PR 474 at claude/fit-switch 18b9189f2

Blind review (this session wrote neither FIT-SWITCH nor its fix), against FIT-SWITCH's brief and Amendment 3.

## Blocker

**B1. Under `?delivery=level`, a level picture that lands after its whole, into a full store, evicts another frame's
whole; and the first whole past a full store evicts a level picture it does not replace.** *Measured* (`race.test.mjs`
here, three cases, all fail on 18b9189f2).

Mechanism (read from the code): `FrameStore.put` sets the entry, then trims to the budget (`#farthest`), and only then
calls the controller's `#arrived`, which lets the level picture go (`store.drop`). So the trim runs one entry too full:

* A late level picture (the race of parallel decoders FIT-SWITCH-FIX saw and fixed by dropping it in `#arrived`) put
  into a store at its budget evicts the farthest held entry, which may be a whole frame of the window, and is then
  dropped itself. Case: 10 frames, budget 2, wholes of frames 0 and 1 held, frame 0's level picture late: the store
  keeps only frame 0's whole.
* The fill does not ask the lost whole again: the want goes to the store only on a step (`show`) or an ask again
  (`#askAgain`), so the window holds one frame fewer until the reader moves, and if that frame is the reader's, nothing
  is painted there until a step. `fillMs` may already be set, so the panel's fill reads complete.
* Reachable on the PR's own target: `dbts_b1` on a phone has a memory window of 15 frames of 50 (README §Deliveries,
  *Deliveries, timed*), so the store sits at its budget at the end of every level fill.
* The second case costs a decode, not a frame: with levels 0 and 1 held at budget 2, frame 0's whole evicts level 1 (the
  farthest) before level 0 is dropped.

Fix (the simplest shape found, *not built here*): decide in `Controller.take`, before `store.put`: a level picture whose
whole is held is acked and not put; a whole drops its level picture first. `#arrived`'s two `drop` lines then go. The
three cases in `race.test.mjs` as tests, mutated.

## Minor

* **m1.** Amendment 3 asks for "the smallest level still at least the screen's size"; the series carries one level
  (L = 1), so a canvas that would take level 2 is shown level 1, scaled down. Said in README §Deliveries *Limits*;
  never stretched, so Amendment 3's hard rule holds. Later, not in this release.
* **m2.** `levelOn` is decided once at boot from the canvas size; a phone turned to landscape keeps the boot's choice
  (theory, not run). Worth one line in *Limits*.
* **m3.** The level-against-view fill ratios compare different windows: 16 view frames against 15 exact wholes on
  `dbts_b1` (`level-rows.jsonl`, `received`), because the memory window is sized from each series' own metadata. The
  ratio is per fill, not per frame; worth saying beside the table.

## Held as the brief asks

* Never stretched: `levelOn` uses the level only where the frame shrinks by 2^L or more (`2 ** level <= shrink`), so the
  level picture's larger side is at least the canvas's; read and tested in `pair.test.mjs`.
* The fallback said on screen: the status line `delivery exact (resolution preview not used: ...)`.
* The final frame checked by its digest: digests are `[n nulls, ...frames]`, entry F + i carrying frame i's; the
  downloader joins the prefix and rest before the decode and the check.
* The default path unchanged: `decodeFrame` with no `levels` decodes at level 0 (`decodeLevel(0)` restricts to
  0, i.e. full resolution); FIX's interleaved A/A/B rows on the default delivery read again: B/A x0.931 [0.851-1.018]
  against A2/A x0.961 [0.904-1.073] on fill, a tie (`FIT-SWITCH-FIX/summary.txt`, reproduced from `ab-rows.jsonl`).
* The rows read again: `level-rows.jsonl` gives the summary's medians (CLEAN level fill 3131-3164 ms, six rounds).
* The changed files' unit tests pass on 18b9189f2 (node 22).

## Gate

The full gate on 18b9189f2 (the merged tree: `claude/eval-release` 8233112a7 is its parent, unmoved), *measured*:
green, EXIT 0, the decoders' rebuild from their pins included (docker); skipped by name: the native painter and
window (no lavapipe, Xvfb), the stacks end to end (fixtures not fetched), the cross-codec arm and Firefox, the web
host's check (no nginx). Log: `gate.log` here.

## Fixtures and limits

`dbts_b1` only for the level rows (2560 x 3328, 50 frames, 107 MB exact, the largest fixture); one 4-core container,
SwiftShader, headless Chromium, Python relay; no phone, no real link, no Firefox. B1 is shown in unit tests, not yet
caught in a browser run.
