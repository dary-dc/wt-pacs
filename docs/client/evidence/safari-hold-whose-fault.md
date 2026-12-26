# Does Safari hold a worker's WebGL canvas with none of our code in the page?

Pre-registered 2026-12-26 by the session that runs it; §1–§3 are pushed before the first counted run, and the run cites
their commit.

## 1. The decision

[`where-safari-holds-the-asks.md`](where-safari-holds-the-asks.md) §14 (4) found no fault of ours in WebKit's source
or the stacks, but every arm that held there (§8, §10, §13, §15, §17) painted with `client/paint/paint-worker.js`, most
with `beat.js` beside it. No page without our code was run.

* **It holds** without our code: the fault is WebKit's; §6 drafts a report (not filed: the owner's), and the way round it
  is chosen among the documented ones (the documented ways are another question's page).
* **It does not hold**: something of ours starts it; it is found by adding our pieces to the smallest page one at a
  time and taking each away from the control (the brief's list, §5 if needed), and corrected; PR 796's hand-off is then
  not needed.

## 2. The pages

Each without a line of ours, served by Python's own `http.server` (no header of ours: no cross-origin isolation, no
policy); the headers each page was served with are kept in the rows (`headers.txt`).

* **(a) the smallest page**: [`lab/safari-hold-whose-fault/smallest.html`](../../../lab/safari-hold-whose-fault/smallest.html)
  and its worker. The page transfers a 512 × 512 canvas to a classic worker; the worker takes a WebGL2 context with the
  default attributes and, on each step, clears it in a new colour and answers. Painting outside an animation frame, as
  ours does, the frame committed at the task's end. The page's own timer drives it: a first clear, then seven 500 ms
  apart, the same schedule as §15's driver. Its only instrument is the reply times, printed on the page.
* **(b) three.js's own example**, unmodified: `examples/webgl_worker_offscreencanvas.html` at tag `r188`
  (`ef8cc6431ec0caea30aa9326dcf5d55d83f77391`, version 0.188.0), cloned on the runner with only its files (the
  page, `build/`, `examples/jsm/offscreen/`, `main.css`, the one texture it loads). Its worker renders 100 spheres with
  `WebGLRenderer` in the worker's `requestAnimationFrame`, on a transferred canvas, beside a WebGL canvas on the page's
  thread.
* **(c) a WebKit layout test of a worker's WebGL**: **none found, not run.** Searched 2026-12-26 at WebKit `main`
  `f86dfb23a30327aadf8a757f3dcbfe9e4dfe4ce5` (cloned without blobs): of 328,007 paths under `LayoutTests`, the 325
  whose path names `offscreen` (not counting `-expected` files and the 2D drawing folders of the imported WPT canvas
  tests) were read for `transferControlToOffscreen`, `Worker(` and `webgl`. The worker tests that show a transferred
  canvas (`fast/canvas/offscreen-worker-*`, through `resources/offscreen-worker-frames.js`) take a 2D context; those
  that show WebGL on a transferred canvas (`fast/canvas/offscreen-webgl-*`, through
  `resources/offscreen-webgl-frames.js`) draw on the page's thread; the WebGL conformance tests' `offscreencanvas`
  workers make an `OffscreenCanvas` and show none. A test outside paths naming `offscreen` is not excluded.

**The positive control**: §15's `transferred` arm (the stand-in, the product's painter of then), from the tree at
`54f0ec0934d07485491a3f2b6c0b860569c86563`, served by that tree's own `server/dev-server.py` as in §15. Not this branch's
painter, which carries PR 796's hand-off.

## 3. The run

`lab/safari-hold-whose-fault/run.sh --rounds 3 --seed 1226`, workflow `safari-hold-whose-fault.yml`, on GitHub's
`macos-26` and `macos-15` images (§15's), each image its own run. Arms `transferred`, `smallest`, `three` in Safari,
`smallest` and `three` in Chrome, 3 rounds each, in one order shuffled with the seed. Each round a new WebDriver session:

* `transferred` and `smallest`: the first step, 1 s, seven steps 500 ms apart, then 30 s watched; then the page's events
  and one element screenshot of the canvas.
* `three`: loaded, 3 s, two screenshots of the worker's canvas; 30 s watched; two more.
* In every Safari round, during the watch, `held_stacks.sh` samples Safari's GPU and web content processes for 4 s
  (§15's), and after the round the WebKit log's lines since the round began are kept (`log show --start`, so no round
  holds another's lines, §15's caveat).

**The reading** (`summary.py`, *pre-registered*): a round is **held** when its WebKit log names a failed
`FlushContextSync` or a GPU process that "became unresponsive", or a step is answered more than 5 s after it was sent
(or never). For `smallest` it is **shown** when the end screenshot's middle is within 48 levels per channel of step 7's
colour (128, 0, 255). For `three`, **moving** when more than 1% of sampled pixels differ by over 16 levels between
each pair of screenshots a second apart. A page's verdict on an image: **holds** if held in 2 or more of its 3 rounds;
**does not hold** if held in none, every step answered within 2 s (`three`: moving at both pairs) and, for `smallest`,
shown; else **unclear**. **Void** if the control held in fewer than 2 of its rounds on that image. The reader's test:
`summary_test.py`, 9 claims; 7 mutants of the reader (each threshold, the void rule, the log's two names, a missing
reply) each fail it.

*Predictions* (theory, from §14–§15: the hold is WebKit's read of a WebGL canvas for its placeholder commit, a
synchronous request the GPU process leaves unanswered):

* The control holds as in §15 (8 of 8 rounds there).
* **(a) holds**, as the control: its commit takes the same path (`scheduleCommitToPlaceholderCanvas` →
  `surfaceBufferToImageBuffer` → `flushDrawingContext`), with no piece of ours in it. **Refuted** (the fault is then
  likely ours) if it does not hold in any round while the control holds.
* **(b)** not predicted by the source: it commits from the worker's animation frame, which may take another path or
  another timing. Reported as found; a hold there would widen the verdict past our pattern of painting.
* Chrome: no hold in any arm.

**If (a) or (b) does not hold**, §5 adds ours to (a) one piece at a time and takes each from the control alone, the
brief's list, pre-registered before that run. **If they hold**, §5 runs the same pages on every Safari the runners
offer (each macOS image, Safari Technology Preview, the iOS simulators), to say since which version.

*Fixtures and limits*: GitHub's macOS virtual machines and their virtual GPU; no real Apple device; Safari driven by
`safaridriver`; a screenshot read by WebDriver, which earlier rows found shows a worker's WebGL canvas
(`lab/safari-draws/probe.html`).
