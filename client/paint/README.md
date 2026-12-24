# paint

The product's paint sink: a decoded frame drawn into a canvas from a worker, through the DICOM
grayscale pipeline, with fit, zoom, pan, quarter turns and flips. One module, two halves:

| file | runs in | does |
| --- | --- | --- |
| `painter.js` | the paint check's page (`check.html`); the product's page paints through the view worker | places nothing itself: transfers the canvas (`transferControlToOffscreen`) to the worker and answers each `paint()` with one promise |
| `paint-worker.js` | the view worker as a module (`start`, `paint`), or the check's paint worker | WebGL2: uploads the frame, windows it, places it |
| `voi.js` | both | the window table, from PS3.3 |
| `reference.js` | the check, and a view's `valueAt` (`toSource`) | the same contract a second time on the CPU |
| `cells.mjs` | the check | the frames and cells, shared with the native painter's check (`native.mjs`) |

```js
import { Painter } from "./client/paint/painter.js";
const painter = new Painter(canvas, { onLost: (why) => status(why) });
await painter.renderer;                                  // rejects when nothing can be painted
await painter.paint(
  { pixels, width, height, bits, components, signed },  // pixels: the consumer's SharedArrayBuffer
  { photometric: "MONOCHROME2", rescale: { slope, intercept },
    voi: { center, width, function: "LINEAR" }, invert: false,
    view: { fit: true, zoom: 1, panX: 0, panY: 0, rotate: 0, flipH: false, flipV: false } });
```

## The contract

**Input.** The frame as the consumer receives it. The samples upload to an integer texture straight from
shared memory: `R8UI` or `R8I` for ≤ 8-bit grey, `R16UI` or `R16I` for 9–16 bits, `RGB8UI` for RGB. Nothing is copied
on either thread. Painting the same frame object again skips the upload. RGB over 8 bits and any other
photometric interpretation are declined by name. *Corrected 2026-11-10:* signed ≤ 8-bit grey was declined too, so a
signed series whose values fit Int8 (`av1-frame.js`'s rule) decoded and checked but never painted; the native
painter (`client/native/src/paint.rs`) still declines it, so `native.mjs` leaves that frame out.

**The pipeline** (DICOM PS3.3 2026d), evaluated in float64 on the CPU into a table indexed by stored code
(`voi.js`). The table has 256 entries up to 8 bits and 65 536 above; a signed code s sits at s + 128 or s + 32 768.

* **Modality LUT as rescale** (C.11.1): x = stored × slope + intercept. A missing, zero or non-finite slope
  is 1; a non-finite intercept is 0.
* **VOI LUT function** (C.11.2.1.2), centre c and width w in modality units, output 0–255:
  * **LINEAR** (C.11.2.1.2.1), w ≥ 1: 0 if x ≤ c − 0.5 − (w − 1)/2; 255 if x > c − 0.5 + (w − 1)/2;
    otherwise ((x − (c − 0.5)) / (w − 1) + 0.5) × 255.
  * **LINEAR_EXACT** (C.11.2.1.3.2), w > 0: 0 if x ≤ c − w/2; 255 if x > c + w/2; otherwise
    ((x − c) / w + 0.5) × 255.
  * **SIGMOID** (C.11.2.1.3.1), w > 0: 255 / (1 + exp(−4(x − c)/w)).
  * A width the function does not allow is refused by name.
* **The code**: a real output y becomes ⌊y + 0.5⌋ clamped to 0–255 (half up), in both implementations.
* **MONOCHROME1** is shown inverted (C.7.6.3.1.2); `invert` flips it again. RGB takes no VOI and is shown as
  stored; it may be inverted.

**Placement**, in device pixels: the canvas's backing store is its CSS size × `devicePixelRatio`. The
display is the image turned clockwise by `rotate` (a multiple of 90), then flipped. Its scale s is
`zoom`, times the fit scale (the largest that shows the whole turned image) when `fit` is on. It is
centred, then rounded down to a whole device pixel, then moved by the pan (CSS px × DPR). Outside the
image the canvas is opaque black.

**How it paints.** Pass 1 windows the frame through the table into an RGBA8 texture at source size
(`texelFetch`, one table lookup per sample). Pass 2 draws one quad that samples that texture `LINEAR`,
`CLAMP_TO_EDGE`. WebGL2 cannot filter integer textures, so bilinear filtering needs the 8-bit picture. A
window change repeats pass 1 without an upload; a view change repeats only pass 2. The textures are kept while the
frame's size and format hold, a new frame uploading into them; the table is built and uploaded again only when its key
changes: the window, the photometric, the rescale, and the frame's bits, sign, components and depth cut, never its samples.
Pass 2 draws into the page's transferred canvas, except in WebKit (Safari, every iOS browser), whose read of a
transferred WebGL canvas holds the worker about 15 s: there it draws into a WebGL2 canvas of the worker's own, and each
paint, a null frame's and a refusal's included, ends by handing the drawing buffer to the transferred canvas as an
`ImageBitmap` (its `bitmaprenderer` context). Elsewhere that hand-off costs Chrome about 2–3 ms a paint, so it is
WebKit's alone ([`bitmap-hand-off.md`](../../docs/client/evidence/bitmap-hand-off.md)). A readback reads the buffer
before any hand-off. The cells and the limit, table and restore probes run on both paths.

**A frame larger than the GPU paints.** Pass 1 uploads the frame and windows it whole, so neither side may exceed
`MAX_TEXTURE_SIZE` nor `MAX_VIEWPORT_DIMS` (WebGL2 promises a texture of 2048, and "If width, height, or depth exceed the
corresponding maximum size, an INVALID_VALUE error is generated": [`non-cine-series.md`](../../docs/client/evidence/non-cine-series.md) §4.3).
Such a frame is refused by name ("a 8193 × 1 frame is over this GPU's largest texture, 8192 pixels a side"): the
paint rejects, the canvas is cleared to black so the frame before does not stand in for it, and the viewer's status
line shows the reason. Before 2026-12-01 the upload failed silently and the canvas showed nothing, unexplained.

**No WebGL2, or a lost context.** The painter reports `lost` with the reason (`onLost`, a rejected
`renderer`) and draws nothing. There is no fallback renderer.

## What is proved, on which renderer

```bash
NODE_PATH=$(npm root -g) node client/paint/voi.test.mjs                 # the formula, by hand
NODE_PATH=$(npm root -g) node client/paint/check.mjs                    # every cell, SwiftShader
NODE_PATH=$(npm root -g) node client/paint/check.mjs --zoom1            # the 1:1 cells only (the gate's)
NODE_PATH=$(npm root -g) node client/paint/check.mjs mutants
NODE_PATH=$(npm root -g) node client/paint/check.mjs bench --rounds 10
NODE_PATH=$(npm root -g) node client/paint/check.mjs --renderer gl      # on a GPU: see below
```

**The formula** (`voi.test.mjs`, 12 tests) is checked against values worked by hand from the
standard's equations. The tests cover each function's edges, the smallest width each allows, a
negative intercept, a signed 16-bit input, MONOCHROME1 with and without invert, and RGB.

**The painter against `reference.js`** (`check.mjs`). The reference computes the same contract
separately: its own placement, mapping each device pixel back to the source, its own float64
bilinear, and its own call for the table. Each cell is painted on both paths and read from what the canvas shows
(`createImageBitmap` of it), a canvas at another size than the paint's failing the cell (since 2026-12-24; before, on
the transferred canvas alone, read from the drawing buffer).

* **Frames.** From `lab/scripts/gen_frame_pnm.py`, checked against its `.sha256`: 8-bit grey 64², 8-bit
  RGB 61×40 (odd width), 16-bit 80×48 (not square), signed 12-bit CT 64², and signed 8-bit 64² (since 2026-11-10; not
  in the counts below).
* **Exact cells.** Each window (identity, tight, a LINEAR_EXACT window of width 510 whose outputs land
  on .5, LINEAR_EXACT, SIGMOID, MONOCHROME1, invert, rescaled), each quarter turn, each flip, a turn
  with a flip, and a whole-pixel pan. All at 1:1, at DPR 1 and 2.
* **Fractional cells.** A fractional pan, fit, and zooms 2, 0.5 and 1.37.
* **The limit.** After the cells, one frame a pixel over the renderer's limit each way is refused by name and the
  canvas cleared; the same frame sent again as the same object is refused again; a frame at the limit paints. On
  SwiftShader the limit is 8192 (measured: `MAX_TEXTURE_SIZE` and `MAX_VIEWPORT_DIMS` alike).

On **SwiftShader** (Chromium 141's ANGLE over Vulkan; the cloud has no GPU), 2026-10-08:

* **Every exact cell equals the reference to the code**: 54 cells × 2 DPRs, edges included. *Was* "50": the
  suite has 15 on each grey frame and 9 on RGB.
* **The fractional cells differ, as measured, not claimed**: at most 1 code on fit and zooms 2 and 0.5,
  1–2 on zoom 1.37 (0.45–4.0 % of samples), and 1–5 on the fractional pan (0.6–4.0 %). Filtering
  weights in fixed point would explain this; not checked.

**Mutants**, each seen where it fails:

| mutant | caught by |
| --- | --- |
| the signed offset dropped | 15 exact cells (every signed one) |
| the rounding turned the other way; LINEAR and LINEAR_EXACT swapped; the −0.5 of LINEAR dropped; MONOCHROME1 not inverted | `voi.test.mjs`. The table is shared by both renderers, so the cells cannot see it |
| `NEAREST` in place of `LINEAR` | no exact cell (1:1 samples texel centres); 20 fractional cells move, the fractional pan's \|Δ\| 1 → 26 |
| the window after the filter | no exact cell; 10 fractional cells move, \|Δ\| 1 → 8 |
| the quad moved by 1/512 px | nothing on SwiftShader: it needs a fractional cell judged against a GPU's reference |
| no size limit; the height unbounded; a frame at the limit refused; the canvas not cleared, or not handed off, on a refusal | the limit probe (`limits()` in `check.html`, run by `check.mjs` after the cells) |
| the hand-off for every engine; Chromium taken for WebKit | the engine probe (`engines()` in `check.html`, seven browsers' user agents) |
| the viewport's bound dropped | nothing on SwiftShader, whose `MAX_VIEWPORT_DIMS` equals its `MAX_TEXTURE_SIZE` (8192) |
| the transferred canvas not resized | every exact cell on the hand-off path ("shown at 300 × 150, painted at 100 × 72"); on the transferred canvas the two are one |
| the table's key without bits; without sign; the kept frame texture not bound before its upload; the paint not handed off | the table probe (`tables()` in `check.html`, five 4 × 4 frames of other bits, sign or samples in a row, each against its own table's entry, read from the shown canvas) |

**The GPU proof is a later local step.** On a machine with a GPU, `check.mjs --renderer gl` prints the
renderer string first (headless defaults to software). Every exact cell must still equal the
reference to the code. The fractional cells must stay within the same bounds as above, or the
difference must be explained. **Until that run, the fractional zooms are unproved.**

The native painter (`client/native`, wgpu) runs the same cells against the same reference with
`node client/paint/native.mjs [--zoom1 | mutants]`, which needs lavapipe or a GPU. Its result is
[`docs/native/README.md`](../../docs/native/README.md) §6 M1.

## What it costs

`check.mjs bench`: a 512² signed 12-bit frame on a 512² canvas, and a 4096×3072 16-bit frame fit into
768×576, each on a new frame (upload, window, place) and on a window change (window, place). The four
variants run interleaved (`lab/order.mjs`) over 10 rounds, on SwiftShader on this container's 4 cores. Every
number is the software renderer's.

ms a paint, median [min–max]. *Worker* runs from the message to the draw having executed (the bench settles by the
read, §When a paint has executed). *Page* is the
synchronous cost of `paint()` on the main thread.

| | worker | page | round trip |
| --- | --- | --- | --- |
| 512², new frame | 8.47 [6.39–10.92] | 0.10 [0.05–1.52] | 8.83 [6.98–11.33] |
| 512², window change | 8.77 [4.37–12.77] | 0.08 [0.06–0.87] | 9.14 [4.87–13.08] |
| 4096×3072, new frame | 210.9 [194.8–223.6] | 0.11 [0.09–0.24] | 212.2 [195.3–224.1] |
| 4096×3072, window change | 97.1 [5.1–120.3] | 0.07 [0.05–0.09] | 97.8 [5.9–120.8] |

* **The page thread pays about 0.1 ms whatever the frame**: the canvas is the worker's, and the samples
  are shared, not sent.
* **On a software renderer the worker is the clock.** A 512² paint is half a 60 Hz frame. A 12.6 Mpx frame
  is 13 frames new and 6 on a window change, because pass 1 rewindows every sample. With a GPU the
  same shape measured 0.34 ms for a 512² paint (lab/paint-floor, [`ARCHITECTURE.md`](../../docs/ARCHITECTURE.md)
  §Paint). These milliseconds are not a phone's.
* **The check in `scripts/gate.sh`** (`--zoom1`, every 1:1 cell at DPR 1 and 2) takes 2.4 s here, browser
  start included. It runs when Python has numpy, and prints SKIPPED otherwise.

## When a paint has executed

`paint()` returns once its commands are issued. The product stops there: nothing it does waits for the draw, so its
`drawn` stamp (the controller's `painted`, `firstShownMs` and `shown`) is when the draw was **issued**, before it
executed and before it is presented. A lab that times a paint names a **settle**, a module in
[`lab/paint-settle/`](../../lab/paint-settle) whose `settle(gl)` the paint awaits (`lab.settle` of the `Painter` and of
the view worker's start, the rig's `?settle=`; none is loaded in the product since 2026-12-22), and the paint returns,
and stamps `drawn`, only once the draw has executed:

* `fence` (`fence.js`), the lab's default: `fenceSync`, `flush`, then `clientWaitSync(sync, 0, 0)` polled on a 1 ms
  timer until signalled. A sync's status changes only between tasks, so the stamp is a poll late; the paint's thread
  is free while it waits. A poll every task (a `MessageChannel` turn) spun the thread and slowed SwiftShader's draw
  by a third; on the timer the fence returns 10 ms after the read on an 85 ms draw and 36 ms after it on a 620 ms one
  (SwiftShader, median of 5), 11 ms after it on a 144 ms draw on llvmpipe.
* `read` (`read.js`): a one-pixel `readPixels`, which blocks the paint's thread until the draw has executed. **In Firefox ≥ 145 it
  also waits for the page's main thread** (each read asks the page for permission to extract the canvas), so on a busy
  page it waits out the page's long task: [`../../docs/client/evidence/pixel-read-under-busy-page.md`](../../docs/client/evidence/pixel-read-under-busy-page.md). Kept to reproduce §7's run and `check.mjs bench`'s figures.

`gl.finish()` is not a settle: it returns early on SwiftShader (0.1 ms, the draw then left to the next read), though
it waits on Firefox's llvmpipe. `lab/paint-settle/check.mjs` proves the fence waits on both: a draw heavy enough to take 145–250
ms, the draw alone returning in 0.1 ms with the whole draw left to a read after it, and the fence returning at ≥ 0.8 ×
the read's time with a read after it under 0.2 × (2 ms). Its mutants no wait and `gl.finish()` in place of the fence
are caught on SwiftShader; on llvmpipe the `finish` mutant survives, as it should, since `finish` waits there.
*Corrected 2026-12-22:* the mutant one poll and no loop **survives most runs** on SwiftShader, so the check cannot be relied
on to catch it (*measured*, Chromium's SwiftShader in a 4-core container: survived one run each at `822bfd511` and after the
move; at `b1c7a996f` survived 2 runs of 3, caught once): one 1 ms turn usually outlasts a draw SwiftShader defers to the next
sync, so the check rarely tells a fence polled once from one polled until signalled.
It also counts the paint module's own calls (`count-worker.js`): unsettled, no `readPixels` and no `fenceSync`; one
fence under `fence`, one read under `read`. Its two mutants (a read when no settle is named, the settle not called)
are caught:

```bash
NODE_PATH=$(npm root -g) node lab/paint-settle/check.mjs [mutants]
FIREFOX_PATH=… xvfb-run -a node lab/paint-settle/check.mjs --browser firefox [mutants]
```

## What reaches the screen

After the painter: 8 bits a sample after the window, an sRGB-tagged buffer, no presentation LUT, no ICC handling,
and what a browser, the OS and the panel do next — [`docs/display.md`](../../docs/display.md) (theory, queue row 169).
