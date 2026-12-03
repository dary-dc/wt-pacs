# The window live: `?strip=1` (WINDOW-STRIP)

Into `claude/eval-release`, from `claude/window-strip` (branched at `c5b811b9b`). **Not to merge without the owner's word**
(queue 2026-11-30, WINDOW-STRIP-REVIEW: "not merged: the owner's word").

## What it is

The reader saw only "frame 12 of 50". With `?strip=1` (off by default) a strip along the picture's foot shows every frame
of the series as one cell, in one of four states, readiest first:

| state | colour, height | true when |
| --- | --- | --- |
| ready to show | green, full | the frame is decoded and held in the view's store: it paints without a decode |
| on this device | blue, 70 % | the downloader's cache keeps its coded bytes |
| on the way | amber, 45 % | it is in the store's last want and has not arrived |
| not asked for | grey, 20 % | none of the above |

A white mark is the reader's place. Below the strip, four counts, each frame counted once, "of N". Past two device pixels
a frame, frames are grouped evenly and a cell shows the state most of its frames are in (a tie, the less ready).

## How (no state invented)

* `controller.strip()` in the view worker reads the store (`keys()`), its owed misses (new getter `store.owed`) and the
  consumer's new `kept` set; the reply is a plain array (no buffer reaches the page, as the viewer check requires).
* The downloader now tells the consumer what its cache holds: `kept` (every index) at the open, so an earlier visit's
  frames show as kept; `cached` carries `kept: cache.has(index)`; `uncached` when a read is refused or a kept keyframe
  that failed its decode is dropped. `cache.kept()` lists the store.
* `client/viewer/strip.js`, imported only under `?strip=1`, asks once a displayed frame (`requestAnimationFrame`), the
  next ask after the last answer, and redraws only on a change.
* Works with `?window=v0` and every `?delivery=` (a level series' level picture and whole map to their frame).

## Checked

* Unit tests: controller, consumer, downloader, `client/viewer/strip.test.mjs`; 16 mutants, all killed.
* Viewer check `--strip` under a fill, `--window v0` and `--fill 0`; `--tabs` ends with an on-demand reopen whose strip
  reads "1 ready to show · 2 on this device · 0 on the way · 0 not asked for · of 3". Three browser mutants killed
  (strip hidden, nothing drawn, no `kept` at the open). `run_check.sh` runs them.
* Seen at a phone's width (Pixel 7 emulated) with 515 frames and as a JPEG at quality 20: legible.
* `scripts/gate.sh --quick` on `76ceba4f0`: `GATE OK in 605 s`, the browser steps run (the viewer check with the strip, across tabs); skipped by name: the ingest-built and numpy steps, the decoders' rebuild and the absence checks (`--quick`), Firefox and the cross-codec arm, nginx's web host check.

## Timed (measured)

`lab/window-strip/time.mjs`, 24 rounds, Williams order of A and A2 (the parent `c5b811b9b`), B (this branch, off), S (on);
a fresh profile each run; 200 copies of the contract's 16-bit grey codestream over loopback; headless Chromium on
SwiftShader, 4-core cloud host; the lab's 25 slices/s sawtooth from frame 0 on screen, under a fill and on demand. Median
of per-round differences, 95 % bootstrap interval:

| cell | S − A (on) | A2 − A (floor) |
| --- | --- | --- |
| fill: first picture | +0.1 ms [−14.4, +12.1] | +2.5 [−9.2, +20.0] |
| fill: fill | +0.1 ms [−19.2, +13.5] | −0.5 [−9.3, +16.8] |
| fill: step → first paint | +0.0 ms [−0.1, +0.1] | +0.0 [−0.1, +0.0] |
| on demand: first picture | −6.2 ms [−10.8, +11.8] | +2.2 [−2.3, +10.4] |
| on demand: step → first paint | +0.0 ms [−0.1, +0.1] | +0.0 [−0.1, +0.1] |

Every cell a tie. Rows: `lab/window-strip/rows/time-1203.tsv`, summary `time-1203.summary.txt`.

## Limits

The timing series fills in ~0.3 s, so a scroll during a long fill and `?window=v0`'s keep part are checked in the
browser, not timed; no real phone; a frame whose disk write fails once the memory store is also full leaves the cache
without the strip seeing it; the exact series of a pair is not shown.
