# Three ways to show the worker's picture, in the product's viewer

*2026-12-27, pre-registered before any run by the session that runs it, which wrote neither
[`bitmap-hand-off.md`](bitmap-hand-off.md) nor `safari-paint-documented-ways.md` (at `dbb733b03`, on
`claude/safari-paint-documented-ways`). Labels: **quoted** (opened and copied verbatim), **theory** (read in source, not run),
**measured** (a row of a run, cited), **derived** (worked from measured rows).*

*Decides:* which way, if any, the viewer paints with in Safari for macOS. *Outcomes* and what each leads to are in §4.

## 1. The three ways, as built

`client/paint/paint-worker.js` `start(target, onLost, onRestored, way)`; `WAYS` names them; `wayFor(userAgent)` picks the
default: `worker-bitmap` in WebKit's engine, `transferred` elsewhere (this branch keeps PR 796's default). The lab chooses with
`?paint=` (`lab/viewer/levers.js`). All three paint the same WebGL2 drawing buffer in the view worker.

| way | the page | the view worker, each paint |
|---|---|---|
| `transferred`, today's | `transferControlToOffscreen()`, the canvas posted | draws on the transferred canvas; WebKit commits it to the placeholder |
| `worker-bitmap`, PR 796 | as `transferred` | draws on a canvas of its own; `transferFromImageBitmap(transferToImageBitmap())` on a `bitmaprenderer` of the transferred one |
| `page-bitmap`, MDN's "synchronous display" | keeps its canvas, takes its `bitmaprenderer` | draws on a canvas of its own; posts `transferToImageBitmap()` to the page, which sizes its canvas to the bitmap and puts it there (`put`) |

The third way's page half is `put` in `paint-worker.js`, called by `client/view/view.js`. *Checked* (Chromium, SwiftShader, this
container): `client/paint/check.mjs` paints every 1:1 cell on each way and reads it from what the canvas shows, equal to the CPU
reference on all three at DPR 1 and 2; the mutant that leaves the page's canvas unsized is caught on `page-bitmap` alone ("shown
at 300 × 150, painted at 100 × 72"). `client/viewer/check.mjs --paint page-bitmap` adds the viewer's own check: the page's
canvas, read by `createImageBitmap`, must hash as the last paint the worker read back.

## 2. Reading: every path from a worker's canvas to a placeholder (WebKit `d953bbedb`)

**Answer** (*theory*): **no form of PR 796 commits to the placeholder without a call that waits on the GPU process.** Every
path from any context on a worker's canvas reaches one sink, `OffscreenCanvas::commitToPlaceholderCanvas`, whose tail clones the
frame and flushes the clone synchronously (`FlushContextSync`), for every buffer that lives in the GPU process; a WebGL2 frame
always does. So (3) is not "796 without the call" in full: it drops the placeholder's clone and its flushes, but its worker still
waits twice a frame (`PrepareForDisplay` in `transferToImageBitmap`, and `FlushContextSync` when `postMessage` detaches the bitmap);
its page's thread, in the lines read, waits nowhere. Read by a helper of this session from `raw.githubusercontent.com`; this session
reopened `ImageBitmap.cpp:185–196`, `RemoteImageBufferProxy.cpp:430–440, 495–500` and `OffscreenCanvas.cpp:398–410` and found them as
quoted. Not searched: the whole tree (its listing was refused), so "every path" is every path in the ~30 files opened.

Read from raw.githubusercontent.com at WebKit `d953bbedb`, 2026-12-27. **quoted** means the file was opened and the
line copied verbatim. **theory** means a conclusion drawn from reading the source; nothing here was run. Paths are
relative to the WebKit root. A "wait" is a `sendSync`, a `waitForAndDispatchImmediately`, or a semaphore or fence
`waitFor` that blocks the calling thread until the GPU process answers. The scope is Cocoa with GPU-process canvas
rendering on: `WebProcess.cpp:2593-2594` `case RenderingPurpose::Canvas: return m_useGPUProcessForCanvasRendering;`
(quoted). The default value of that flag was not read.

### Q1. Every way a worker's frame reaches a placeholder

**One sink.** In the fetched files, the only caller of `PlaceholderRenderingContextSource::setPlaceholderBuffer` is
`OffscreenCanvas::commitToPlaceholderCanvas` (`html/OffscreenCanvas.cpp:398-410`, quoted):
`if (m_context->compositingResultsNeedUpdating()) m_context->prepareForDisplay();` (404-405),
`RefPtr imageBuffer = m_context->surfaceBufferToImageBuffer(CanvasRenderingContext::SurfaceBuffer::DisplayBuffer);` (406),
`protect(m_placeholderSource)->setPlaceholderBuffer(*imageBuffer, ...)` (409).

That function's only caller is the task posted by `scheduleCommitToPlaceholderCanvas` (412-421). That in turn is
called from two places: `OffscreenCanvas::didDraw` (345-350) and `didUpdateSizeProperties` (172-178, a resize).
Each context type reaches `didDraw` its own way:
- WebGL: `markContextChangedAndNotifyCanvasObserver` → `markCanvasChanged()` (`WebGLRenderingContextBase.cpp:681-696`).
- WebGPU: `GPUCanvasContextCocoa.mm:635-642`.
- Both of those go through `GPUBasedCanvasRenderingContext.cpp:47-50`,
  `canvas->didDraw(FloatRect { { }, canvas->size() }, ...)`.
- 2D: `CanvasRenderingContext2DBase.cpp:2425` `protect(canvasBase())->didDraw(...)`.
- bitmaprenderer: `ImageBitmapRenderingContext.cpp:93` and `:106` `canvasBase->didDraw(...)`.

All quoted. (theory) I could not search the whole tree, because the tree API was unreachable from here. Within the
files listed at the end, no other caller exists.

**The shared tail.** Every path ends in the same tail, `PlaceholderRenderingContext.cpp:52-91`, quoted. On the worker:
- `m_delegate->tryCopyToLayer(imageBuffer, opaque)` (58).
- `RefPtr clone = imageBuffer.clone();` (63).
- `ImageBuffer::sinkIntoSerializedImageBuffer(WTF::move(clone))` (66).

For a buffer that lives in the GPU process (a `RemoteImageBufferProxy`), the tail waits up to three times:
- **W1.** `RemoteImageBufferProxy::sinkIntoSerializedImageBuffer` calls `flushDrawingContext();` (499). That runs
  `sendSync(Messages::RemoteImageBuffer::FlushContextSync());` (438), guarded by `if (m_context.consumeHasDrawn())`
  (435). The guard is always true for a clone: the clone was drawn into at `ImageBuffer.cpp:263` (`drawImageBuffer`),
  and `m_hasDrawn { true }` is the starting value (`RemoteGraphicsContextProxy.h:222`). All quoted.
- **W2.** `ensureBackend()` (508) runs `connection->waitForAndDispatchImmediately<Messages::RemoteImageBufferProxy::DidCreateBackend>`
  (258). This happens whenever the fresh clone's `DidCreateBackend` has not arrived yet (quoted; theory that it
  usually has not).
- **W3.** Under UI-side compositing, `m_delegate` is `GraphicsLayerCARemoteAsyncContentsDisplayDelegate`. Its
  `tryCopyToLayer` runs `auto clone = buffer.clone();` and then `clone->flushDrawingContext();`
  (`WebProcess/WebPage/RemoteLayerTree/GraphicsLayerCARemote.mm:150-154`, quoted). That is a second
  `FlushContextSync` on the worker, and only once the canvas has a layer. The in-process delegate
  (`GraphicsLayerAsyncContentsDisplayDelegateCocoa.mm:49`) runs `sinkIntoNativeImage(image.clone())`, which goes to
  `RemoteImageBufferProxy::sinkIntoNativeImage` → `copyNativeImage` (308-310 → 275-281). That path calls
  `flushDrawingContext()` when the backing store can be mapped (quoted).

On the page's main thread, the tail makes no wait of its own:
- `sinkIntoImageBuffer` (74) → `moveToImageBuffer`, which is a plain `send(...MoveToImageBuffer...)`
  (`RemoteRenderingBackendProxy.cpp:332-339`).
- The main thread repeats `tryCopyToLayer` (84) only when `m_delegateBufferVersion < bufferVersion`.

| path | chain (all quoted) | waits on the GPU process? |
|---|---|---|
| (1) WebGL/WebGL2 on the transferred canvas | draw → `markCanvasChanged` → `didDraw` → commit task → `prepareForDisplay()` (OffscreenCanvas.cpp:405) → `RemoteGraphicsContextGLProxyCocoa::prepareForDisplay` → `surfaceBufferToImageBuffer` (WebGLRenderingContextBase.cpp:779-815) → tail | **Yes, on the worker, up to 4 waits each frame.** (a) `sendSync(Messages::RemoteGraphicsContextGL::PrepareForDisplay(finishedSignaller))` (`WebProcess/GPU/graphics/cocoa/RemoteGraphicsContextGLProxyCocoa.mm:163`). (b) `m_readDisplayBuffer` is set back to null (5691) and created again, and `buffer->flushDrawingContext();` (810) runs on that fresh buffer, so a `FlushContextSync` (`m_hasDrawn` starts `true`). (c) the tail's W1, W2 and W3. |
| (2) bitmaprenderer on the transferred canvas, the WebGL image drawn on a second `OffscreenCanvas` | `glCanvas.transferToImageBitmap()` → `WebGLRenderingContextBase::transferToImageBuffer` (868-891) → `transferFromImageBitmap` (ImageBitmapRenderingContext.cpp:67-94) → `didDraw` (93) → commit task → `surfaceBufferToImageBuffer` returns `m_buffer` (110-119) → tail | **Yes, on the worker.** `transferToImageBuffer` makes the PrepareForDisplay `sendSync` (881-882). `m_buffer` is the remote buffer from `createImageBufferForWebGLContextReads` (`ImageBuffer::create(size, RenderingMode::Accelerated, RenderingPurpose::Canvas, ..., scriptExecutionContext.graphicsClient())`, 776). The context still holds it, so `clone()` copies it (ImageBuffer.cpp:248-263), and the tail's W1, W2 and W3 follow. |
| 2D (`OffscreenCanvasRenderingContext2D`) on the transferred canvas | draw → `CanvasRenderingContext2DBase::didDraw` (2425) → commit → tail | **Yes.** The buffer is `ImageBuffer::create(..., RenderingPurpose::Canvas, ..., scriptExecutionContext->graphicsClient())` (CanvasRenderingContext2DBase.cpp:3482). That goes to `GPUProcessWebWorkerClient::createImageBuffer` → `ensureRenderingBackend()->createImageBuffer(...)` (`WebWorkerClient.cpp:106-107`), which is remote even with `willReadFrequently` (3479 changes only the rendering mode). Then the tail's W1, W2 and W3. |
| WebGPU on the transferred canvas | `markContextChangedAndNotifyCanvasObservers` (GPUCanvasContextCocoa.mm:635-642) → commit → `surfaceBufferToImageBuffer` (353-391) → tail | **Yes.** The buffer is `ImageBuffer::create(size, RenderingMode::Accelerated, RenderingPurpose::Canvas, ..., graphicsClient())` (362), which is remote. It is painted from the compositor callback (385-386). Then the tail's W1, W2 and W3. |
| A resize of the transferred canvas, any context type | `setSizeForControllingContext` / `didUpdateSizeProperties` (OffscreenCanvas.cpp:163-178) → the same commit | Same as that context's row. |
| The placeholder attached to its layer (page main thread) | `RenderLayerBacking.cpp:1354` `context->setContentsToLayer(*m_graphicsLayer)` → `PlaceholderRenderingContextSource::setContentsToLayer` (94-103) → `tryCopyToLayer(*buffer, ...)` (100) | This is not a commit; it replays the last frame. Under UI-side compositing it goes through `GraphicsLayerCARemote.mm:154`, so `FlushContextSync` **on the main thread** (theory: only when the layer is (re)attached). |

### Q2. Is there a form of (2) that does not wait?

The commit itself waits in only one case: the buffer that `surfaceBufferToImageBuffer` returns lives in the web
content process. Then:
- `clone()` uses the base `GraphicsContext::createImageBuffer`, which is local (`GraphicsContext.cpp:263-265`).
- `sinkIntoSerializedImageBuffer` is the base version (`ImageBuffer.cpp:191-198`, `DefaultSerializedImageBuffer`),
  which makes no IPC.
- `flushDrawingContext` is the local `backend->flushContext()` (301-302).

In the code read (theory), that happens only in these cases:
- **(i)** A bitmaprenderer that holds no bitmap: never transferred, or `transferFromImageBitmap(null)`, or just after
  `transferToImageBitmap`. Then `surfaceBufferToImageBuffer` creates
  `ImageBuffer::create(canvasBase().size(), RenderingMode::Unaccelerated, RenderingPurpose::Unspecified, ...)` with
  no graphics client (`ImageBitmapRenderingContext.cpp:113`, quoted). It shows transparent black.
- **(ii)** GPU-process canvas rendering is turned off (`WebProcess.cpp:2594`; `WebWorkerClient.cpp:110` then creates
  `RenderingMode::Unaccelerated` buffers). This is a process-wide setting, not something the page chooses.

No context type, context attribute or way of committing that the page controls makes a WebGL2 picture reach the
placeholder without a wait:
- A WebGL `ImageBitmap` is always remote (`WebGLRenderingContextBase.cpp:776`).
- A worker's `createImageBitmap` uses `scriptExecutionContext.graphicsClient()` with `RenderingPurpose::Canvas`
  (`ImageBitmap.cpp:151`), so it is remote too.
- The 2D and WebGPU buffers are remote (see the table).
- Each of these reaches `RemoteImageBufferProxy.cpp:499` → `438`.
- `preserveDrawingBuffer` only changes which buffers are marked dirty (5688), not the buffer's location.
- An `OffscreenCanvas` that is never resized still commits on every `didDraw` (345-350).
- A canvas with no layer skips only W3.

Even before the commit, path (2) waits once per frame in `glCanvas.transferToImageBitmap()`, on PrepareForDisplay
(`WebGLRenderingContextBase.cpp:881-882` → `RemoteGraphicsContextGLProxyCocoa.mm:163`).

### Q3. Path (3): ImageBitmap posted to a page bitmaprenderer

**No placeholder: confirmed.** The page `<canvas>` is a bitmaprenderer that was never transferred, so it has no
`PlaceholderRenderingContextSource`, and `delegatesDisplay()` is `isPlaceholder() || isGPUBased()`
(`CanvasRenderingContext.cpp:105`), which is false here. `canvasCompositingStrategy` therefore does not return
`CanvasAsLayerContents` (`RenderLayerBacking.cpp:153-154`), and the canvas is painted (all quoted).

**No GPU wait: refuted for the worker.** The worker waits twice each frame:
- **Wait 1, in `transferToImageBitmap`.** `OffscreenCanvas.cpp:291` → `WebGLRenderingContextBase.cpp:881-882`
  `prepareForDisplay()` → `sendSync(...PrepareForDisplay...)` (`RemoteGraphicsContextGLProxyCocoa.mm:163`).
- **Wait 2, in `postMessage` with the bitmap transferred.**
  - `imageBitmap->detach()` (`bindings/js/SerializedScriptValue.cpp:5365-5366`) calls
    `ImageBuffer::sinkIntoSerializedImageBuffer` (`ImageBitmap.cpp:192`).
  - The buffer has a single reference, so it is not cloned (190-191).
  - The call goes to `RemoteImageBufferProxy::sinkIntoSerializedImageBuffer` → `flushDrawingContext()` (499). That
    sends `FlushContextSync` (438), because `paintToCanvas` drew into the buffer (885).
  - It may also wait on `DidCreateBackend` (258).

Path (3) saves the placeholder tail's clone, its W1 and its W3. It does not remove every wait.

**The page's main thread makes no wait (theory, quoted lines).**
- **Receiving the bitmap.** `ImageBitmap::create(..., DetachedImageBitmap)` (`ImageBitmap.cpp:130`) →
  `WebChromeClient::sinkIntoImageBuffer` (`WebChromeClient.cpp:1172-1182`) → `moveToImageBuffer`. That is a
  `send(Messages::RemoteRenderingBackend::MoveToImageBuffer(...))` (`RemoteRenderingBackendProxy.cpp:338`), which is
  asynchronous.
- **The put.** `transferFromImageBitmap` (`ImageBitmapRenderingContext.cpp:67-94`) runs
  `newBuffer = imageBitmap->takeImageBuffer();` (75), `m_buffer = newBuffer.releaseNonNull();` (87),
  `setSizeForControllingContext` (88) and `canvasBase->didDraw(...)` (93). That last call goes to
  `HTMLCanvasElement::didDraw` → `renderer->repaintRectangle(...)` (`HTMLCanvasElement.cpp:583-584`). None of this
  is IPC.
- **The paint into the layer.** `HTMLCanvasElement::paint` (625-649) runs
  `RefPtr buffer = m_context->surfaceBufferToImageBuffer(...DisplayBuffer);` and
  `context.drawImageBuffer(*buffer, snappedIntRect(r), ...)` (640-642). The layer's context is remote, so this becomes
  `send(Messages::RemoteGraphicsContext::DrawImageBuffer(...))` (`RemoteGraphicsContextProxy.cpp:334-344`), which is
  asynchronous.
- **Not followed:** how the layer's backing store is flushed and the layer-tree commit. A wait there would belong to
  every painted layer, not to this path.

### Files opened (all at `d953bbedb`)

- WebCore `html/`: `html/canvas/PlaceholderRenderingContext.{cpp,h}`, `html/OffscreenCanvas.cpp`,
  `html/canvas/ImageBitmapRenderingContext.cpp`, `html/canvas/WebGLRenderingContextBase.cpp`,
  `html/canvas/CanvasRenderingContext.cpp`, `html/canvas/CanvasRenderingContext2DBase.cpp`,
  `html/canvas/OffscreenCanvasRenderingContext2D.cpp`, `html/canvas/GPUCanvasContextCocoa.mm`,
  `html/canvas/GPUCanvasContext.cpp`, `html/canvas/GPUBasedCanvasRenderingContext.cpp`, `html/HTMLCanvasElement.cpp`,
  `html/ImageBitmap.cpp`, `html/CanvasBase.cpp`. All under `Source/WebCore/`.
- WebCore graphics, rendering and bindings: `platform/graphics/ImageBuffer.cpp`,
  `platform/graphics/GraphicsContext.cpp`, `platform/graphics/ca/GraphicsLayerCA.cpp`,
  `platform/graphics/ca/cocoa/GraphicsLayerAsyncContentsDisplayDelegateCocoa.mm`,
  `rendering/RenderLayerBacking.cpp`, `bindings/js/SerializedScriptValue.cpp`. All under `Source/WebCore/`.
- WebKit, under `Source/WebKit/WebProcess/`: `GPU/graphics/RemoteImageBufferProxy.cpp`,
  `GPU/graphics/RemoteRenderingBackendProxy.cpp`, `GPU/graphics/RemoteGraphicsContextProxy.{cpp,h}`,
  `GPU/graphics/RemoteDisplayListRecorderProxy.cpp`, `GPU/graphics/RemoteGraphicsContextGLProxy.cpp`,
  `GPU/graphics/cocoa/RemoteGraphicsContextGLProxyCocoa.mm`, `WebPage/RemoteLayerTree/GraphicsLayerCARemote.mm`,
  `WebCoreSupport/WebWorkerClient.cpp`, `WebCoreSupport/WebChromeClient.cpp`, `WebProcess.cpp`.
- Not reachable: the git-trees API, which was refused here, so no search covered the whole tree.

## 3. The run (pre-registered)

**Fixtures.** `lab/safari-draws/run.sh` with `DRIVER=ways.py` on this branch's own tree, built on each runner: the product's
server (`--no-default-features`, `--websocket`), its viewer from `server/dev-server.py`, 80 copies of the contract's 16-bit grey
frame over the runner's loopback (`10.77.0.1`), WebTransport. Safari and Chrome by their WebDriver, a fresh session a round.
Workflow `safari-paint-three-ways.yml`, a push to this branch only. Images: `macos-15` and `macos-26` (arm64 virtual machines;
Safari 27.2 and Chrome as installed, both read into `where.txt`). Controls: the simulator's Safari on iOS 26.5 (`macos-26`) and
27.2 (`xcode-27`), `lab/devices/features-probe/ios-paint-steps.sh` with `ROUTES=safari ARMS=500ms` and each way.
*Limits:* virtual GPUs ("Apple Paravirtual device"), no real Mac or iPhone; a runner's times compare arms on that runner only.

**Arms**, `ways.py`: browser (Safari, Chrome) × part × way, 24 arms, 3 rounds each, the 72 rounds in one order seeded 1227, per image.

| part | what it does | read |
|---|---|---|
| `check` | the viewer's own check, `?check=1&paint=<way>` | received and exact 80 of 80, 4 readbacks worst \|Δ\| 0; on `page-bitmap`, the page's canvas hashes as the last readback (`shownAsRead`) |
| `steps` | `where-safari-holds-the-asks.md` §3's `500ms`: on demand, frame 1 shown, 7 steps 500 ms apart, then 30 s watched | each step's wait until a frame at or past it shows; waits over 10 s; "context was lost" in the status |
| `cost` | `?preset=on-demand&after=20` (each step's decoded-to-painted, `screen`), then `?cine=5` with the page's thread watched by a chain of messages | ms a step, ms a cine paint, the page's thread's busy ms a second through the cine (gaps over 1 ms between the chain's messages) |
| `held` | on demand, frame 1 shown; the page's thread held 6 s by a loop, twice: with no change (`Shift`), then from just after an invert (`i`, a paint on demand as a step is: the series' frames are identical, so a step would not change the screen); the canvas's screen rectangle captured by `screencapture` before, 3 s in and 9 s after | mean \|Δ\| (levels) of each capture against its before; *shown under hold* when the 3 s capture differs by more than half the 9 s one; *not shown until the hold ends* under a tenth; *void* when the 9 s capture differs by no more than 4 × the still hold's |

A round's driver failure is a row. **Counted**: the first run in which every arm reads in every image (a row, not a driver
failure); runs before it are setup, reported, not counted. `held` rows void in every round are a result (the screen cannot be
read so), not a reason to run again. At most three runs.

## 4. Predictions (*theory*, before the run) and what each outcome leads to

* **P1** `transferred`, Safari: held as measured before (`bitmap-hand-off.md` §5): steps waiting over 10 s and contexts lost in most
  rounds; the check fails. Refuted by 0 of 6 rounds held on both images: then the hold is not reproduced and the run decides nothing
  between (2) and (3) on the hold.
* **P2** `worker-bitmap`, Safari: no wait over 10 s, no loss, the check exact, 6 of 6 per image (as `bitmap-hand-off.md` §5),
  though §2 finds its worker waiting on the GPU process each frame.
* **P3** `page-bitmap`, Safari: the same as P2, and the page's canvas hashes as the last readback. Its worker waits too (§2), so
  §2 gives no reason it should hold less than (2).
* **P4** held page: `page-bitmap` *not shown until the hold ends*, every browser (the page's thread puts each bitmap); `transferred`
  and `worker-bitmap` *shown under hold* in Chrome; in Safari *shown under hold* for `worker-bitmap` (the worker copies each frame to
  the placeholder's layer itself, `PlaceholderRenderingContext.cpp:58`, though WebKit also posts it to the page's thread to set).
  Refuted for Safari's (2) if it is *not shown*: then (2) pays the page's thread as (3) does.
* **P5** cost: `page-bitmap`'s page busier through a cine than (1)'s and (2)'s, by its put and paint; a step's and a cine paint's
  ms within each other's spread. No size predicted.
* **P6** controls: every way passes `500ms` on both simulators (IOS-27-PAINT-STEPS found no hold there).

**Outcomes.** (a) (2) and (3) both pass in Safari: the choice is the owner's, on §5's costs and the held page: (2), undocumented,
the page's thread spared if P4 holds; (3), documented, the page's thread paying each paint. (b) Only one passes: that one.
(c) Neither: no way the page can choose frees Safari on these runners. (d) P1 refuted: nothing decided on the hold.
Nothing is merged; the owner reads this first.

## 5. Results

**Setup run, not counted**: 52154057563 at `44cab4621`: every macOS job stopped building the server (the workflow called the
release's older macOS build script); fixed at `638f67e0f`, nothing else changed.

**Counted run 52155497485** at `638f67e0f` (the protocol at `78a4a7971`), 2026-12-27 18:56–19:28 UTC, 72 rounds an image, no driver
failure; *measured*, rows [`lab/safari-draws/rows/three-ways-52155497485/`](../../../lab/safari-draws/rows/three-ways-52155497485/),
each arm's line from `lab/safari-draws/ways_summary.py` (`summary.txt` per image). `macos-15` (15.8.3) and `macos-26` (26.7.3), Safari
27.2, Chrome 159.0.8154.59. **Misses:** on `macos-26` from 19:07:44 the server refused every new session, "the admission bound is
reached" (1121 times in `server.log`; 6 on `macos-15`): Safari's sessions outlive their rounds (`where-safari-holds-the-asks.md` §3),
so its rounds 41–71 read "the downloader failed to start" or "frame 1 not shown". Those rows are misses, not results (1–2 an arm); the table counts
the rest.

| Safari 27.2, rounds read | `transferred` | `worker-bitmap` (796) | `page-bitmap` (MDN's) |
|---|---|---|---|
| check: 80 of 80 exact, readbacks \|Δ\| 0 | 0 of 5: "the WebGL2 context was lost" | **4 of 4** | **0 of 5**: "null is not an object (evaluating 'bitmap.width')" in `put`, 4; the page's canvas unreadable ("invalid state"), 1 |
| steps: waits over 10 s, of 7 a round | 6 of 7 in each of 4 rounds; the longest 15.57 s; context lost 4 of 4 | **0** in 5 rounds; the longest 4.06 s, the seventh step of each `macos-15` round (below) | 0 in 5 rounds; the longest 4.08 s, the seventh step of each `macos-15` round — the *number*, not the picture (below) |
| cost: a step's paint, median | no result (held) | 4.61 ms (`macos-15`, n 60), 4.54 (`macos-26`, n 40) | 7.47 (n 60), 5.74 (n 20), the page's put failing |
| cost: a cine paint, median | — | 7.60 ms (n 150), 7.73 (n 100) | 8.59 (n 150), 7.87 (n 50) |
| cost: the page's thread busy through the cine, ms a second | — | 14.9, 15.4, 29.6; 12.8, 33.4 | 29.7, 30.1, 31.7; 9.3 |
| the canvas after the cine (its size) | 300 × 150 | 800 × 563, 800 × 535 | **300 × 150**: never sized by a put |
| held page, read off the screen | void 4 of 4 | void 5 of 5 | void 5 of 5 |

| Chrome 159, rounds read | `transferred` | `worker-bitmap` | `page-bitmap` |
|---|---|---|---|
| check exact | 4 of 4 | 5 of 5 | 5 of 5; the page's canvas hashes as the last readback in each |
| steps: waits over 10 s | 0; median 15 ms | 0; median 15 ms | 0; median 10–14 ms |
| a step's paint, median | 13.84, 13.94 ms | 14.34, 14.72 | 13.99, 12.88 |
| a cine paint, median | **18.18, 20.70 ms** | 31.78, 32.26 | 32.45, 28.27 |
| the page's thread busy, ms a second | 46–97 | 41–195 | 43–48 |
| held page: the invert on the screen 3 s into a 6 s hold | **shown under hold**, 4 of 4 | **shown under hold**, 4 of 4 | **not shown until the hold ends**, 5 of 5 |

* **P1 holds**: `transferred` is held in Safari as before, every round read.
* **P2 holds, with a wait it did not predict** (*corrected 2026-12-27*: this said only "passes the check and the steps", which hid
  it): PR 796's way passes the check, and no step waits over 10 s or loses its context. But on `macos-15` the **seventh step of every
  round waits 4.03–4.08 s**, on `worker-bitmap` and `page-bitmap` alike: 6 of 6 rounds in this run and 6 of 6 in the repeat
  52158863764 (`waitsMs` in each `ways.jsonl`; the other six steps 8–34 ms), and in both `[diagnose]` runs' `page-bitmap` steps (4.04,
  4.07, 4.09 s and once 3.07 s). On `macos-26` and in Chrome no step waits over 0.32 s. `bitmap-hand-off.md` §5's longest, 1.42 and
  1.53 s, timed its reader's points, not these seven steps. Its cause (§10, run 52172914196): the 8th frame, which macOS 15's
  Safari WebTransport never delivers (`docs/transport/design.md` T9); the viewer's 3 s stall guard ends the session and the frame comes
  over the WebSocket, not a paint way's.
* **P3 refuted, by a fault**: in Safari the third way never shows a picture. Each bitmap reaches the page's `put` as `null`
  (the check's uncaught error), so the page's canvas keeps its 300 × 150 default through a whole cine; its steps "pass" only because the
  frame number is set by the worker's `shown` event, not by the canvas (*derived*). In Chrome the same code is exact and shown. Why
  Safari delivers `null` is not known from this run: §6.
* **P4 holds in Chrome, void in Safari**: Chrome shows a paint made while the page's thread is held on the two ways that commit from the
  worker and not on `page-bitmap`, every round; Safari's canvas is black in every `screencapture`, as in its WebDriver screenshots
  (`bitmap-hand-off.md` §5), so the held page cannot be read in Safari on these runners.
* **P5**: Chrome's cine paint costs about 8–14 ms more on both bitmap ways than on the transferred canvas (*corrected 2026-12-27*:
  was 11–14; `macos-26`'s `page-bitmap` is 7.6 ms more, and its `transferred` median is from one round, n 36), each image. Safari's
  cost rows for the third way measure a way that shows nothing, so they do not compare.
* **P6 holds**: the simulators' Safari, iOS 26.5 (WebKit 8624.2.5.10.4) and 27.2 (8625.2.8.10.7), each way 7 of 7 steps painted, no loss,
  17 rows of 18 (27.2's first load stayed on Safari's start page, a miss); the longest view-worker silence 0.28 s (`steps.txt` per
  runtime). The rows do not show which way painted, only that `?paint=` was accepted (the page refuses an unknown way).

## 6. Why the third way shows nothing in Safari (pre-registered 2026-12-27, before its run)

*Decision:* whether the third way's fault is Safari's (no posted WebGL2 bitmap arrives) or the viewer's. *The run*: the same workflow on
a commit marked `[diagnose]`, macOS jobs only, the arms in `lab/safari-draws/diagnose-arms.txt`, two rounds, seed 1228:
`post` (Safari and Chrome: `post-probe.html`, a worker's 64 × 64 grey bitmap made six ways — WebGL2 and 2D, each by
`transferToImageBitmap` posted with a transfer and as a clone, and by `createImageBitmap` — and per case what arrives on the page,
its width, and the centre read back after a put on a page `bitmaprenderer`), and Safari's `page-bitmap` check, steps and
`worker-bitmap` check again. Checked first in Chromium here: every case arrives, centre `[128,128,128,255]`.

* **Safari's**: the WebGL2 cases arrive `null` (or unreadable) while 2D's arrive: the documented way cannot carry a WebGL2 picture to
  the page in Safari 27.2 on these runners, and §5's P3 stands refuted for Safari, not for the code.
* **The viewer's**: every case arrives in Safari: the fault is in the viewer's path (what differs: the paint's size, its readback, the
  fence), and a fix row follows.
* **Neither**: the probe's page gives no result; it decides nothing.

**Result, run 52160238975** at `04ff4036b` (2026-12-27 20:00–20:14 UTC, both images, 10 rounds each; *measured*, rows
[`lab/safari-draws/rows/diagnose-52160238975/`](../../../lab/safari-draws/rows/diagnose-52160238975/)):

* **Neither, so nothing decided.** Safari's `post` gave no result in 30 s, 4 of 4 rounds: the probe's worker stopped before its last
  message, and the probe records no case's error, so where is not known. Chrome's `post`: every case arrives, centre
  `[128, 128, 128, 255]`, 4 of 4.
* Safari's `page-bitmap` check failed again on `bitmap.width` of `null`, 4 of 4; its `worker-bitmap` check passed 4 of 4.
* **An unplanned repeat**, run 52158863764 at `693eb69f8` (a push of rows the workflow's paths took for a change; the protocol unchanged),
  reads as §5 on every Safari arm on both images (`transferred` held, 24 of 28 steps over 10 s; `worker-bitmap` 0; `page-bitmap`'s
  check `null` 5 of 5 read, its canvas 300 × 150 after a cine); not counted, rows at
  [`lab/safari-draws/rows/three-ways-52158863764/`](../../../lab/safari-draws/rows/three-ways-52158863764/).

## 7. Verdict, with its scope

On GitHub's `macos-15` and `macos-26` images (virtual GPUs), Safari 27.2, the product's viewer, 80 copies of one 16-bit frame on
loopback:

* **PR 796's way is the only one of the three that shows the viewer's paints in Safari without the hold** (check exact as read in the
  drawing buffer, no step over 10 s, no context lost; its screen unreadable there). *Corrected 2026-12-27:* not without a wait: on
  `macos-15` its seventh step waits about 4 s in every round, the third way's too: the 8th frame's, held by macOS 15's WebTransport stall (T9)
  until the viewer's 3 s guard moves to the WebSocket, so not the paint's (§5 P2, §10).
* **MDN's synchronous display shows nothing in Safari**: the view worker's posted bitmap arrives `null`, and so does every bitmap a
  worker posts there, 2D's included, with none of the viewer's code (§9, run 52166291258): Safari's, not the viewer's, so it is not a
  candidate in Safari on these runners. In Chrome it is exact and costs the page's thread what theory said: a paint made while that
  thread is held does not appear until it is free, where the two worker ways' does.
* **By WebKit's source no form of 796 commits without a call that waits on the GPU process, and the third way's worker waits too**
  (§2, *theory*): the hold is not explained by "a synchronous call" alone, since 796 makes one each frame and is not held.
* **On an iPhone**: the iOS 26.5 and 27.2 simulators' Safari passed the steps on all three ways, as IOS-27-PAINT-STEPS found for
  today's; what is left of the need there is a real iPhone's GPU, which no run here has.

Not measured: a real Mac or iPhone; the screen in Safari; the third way's cost in Safari (it showed nothing).

## 8. For the owner

We built the third way, MDN's "synchronous display", where the painting worker sends each finished picture to the page and the page
puts it on its canvas, and ran it beside today's way and PR 796's in the real viewer on two of GitHub's Mac machines and two iPhone
simulators. In Safari on the Macs, today's way still freezes for about 15 seconds after a step; PR 796's way did not freeze like that and every
picture checked exact, but on one of the two Macs the last of the seven steps waited about 4 seconds, every time (*corrected
2026-12-27*: this said "never froze"; §5). That wait is not the picture's: on that Mac's Safari our fast connection stops
delivering after the 7th picture of a session, a fault we already knew of, and the viewer waits 3 seconds before finishing over its
slower connection (§10); the fix for it is the choice already waiting for you on that fault, not this one. The third way did not work in Safari at all: the picture the worker sends arrives at the page empty, so
nothing is drawn. A probe with none of our code found why (§9): in Safari on these machines no picture a worker sends
ever arrives, so it is Safari's, not ours. In Chrome the third way works and is exact, and it shows the one cost we expected: if the page itself is busy, the new picture
waits until the page is free, which does not happen with the other two ways. Reading Safari's code, every way of showing a
worker's picture, PR 796's included, makes a call that waits for Safari's graphics process each frame, so that call alone does not
explain the freeze. On the iPhone simulators all three ways work, so nothing here says iPhones need any of this; only a real iPhone
could. **Yours to decide:** whether PR 796 goes ahead now, as the only way that works in Safari here, or waits for the third way's
fault to be found.

## 9. Whose is the `null`: Safari's or the viewer's (pre-registered 2026-12-27 20:50 UTC, before its run)

*Decision:* as §6, which decided nothing because its probe's worker stopped without a word. *What changed* (this commit):
`post-probe-worker.js` catches each case and posts it as it lands, an error included, and `post-probe.html` keeps each as it arrives,
so a worker that stops still leaves the cases before it; the cases add a WebGL2 bitmap at the viewer's 800 × 563 and **the viewer's
shape**: a WebGL2 canvas made 1 × 1, resized to 800 × 563, drawn by a program, then finished as `paint-worker.js` finishes a paint
(none, `readPixels`, or a fence polled to completion as `lab/paint-settle/fence.js` does), transferred, twice from the same canvas.
In the viewer, the view worker's bitmap message carries the bitmap's width read before the post, and the check's page records, for
the first four bitmaps, that width and what arrived (`result.page.bitmaps`). *The run:* §6's, unchanged: a commit marked
`[diagnose]`, macOS jobs only, `diagnose-arms.txt`, two rounds, seed 1228; at most two runs. Checked first in Chromium here
(SwiftShader): every case arrives, centre `[128, 128, 128, 255]`.

*Theory (WebKit at `d953bbedb`, quoted lines):* a transferred `ImageBitmap` reaches the page as `null` only when the sender's
`detach()` gives none — `if (!bitmap) return jsNull();` (`SerializedScriptValue.cpp:3482-3487`) after `m_detachedImageBitmaps.at(index)`
is empty — and `detach()` gives none when `!m_bitmap` or `sinkIntoSerializedImageBuffer` returns null (`ImageBitmap.cpp:185-195`),
which for a GPU-process buffer is `if (!renderingBackend) return nullptr;` or `if (!ensureBackend()) return nullptr;`
(`RemoteImageBufferProxy.cpp:502-509`). `transferToImageBitmap` itself gives `null` only for an empty canvas
(`OffscreenCanvas.cpp:287-288`), and a null in the viewer's transfer list would throw in the worker, not arrive.

*Outcomes and what each leads to:*

* **Safari's**: in Safari no WebGL2 case arrives as a bitmap (each `null`, or an error), 2D's do. The third way is not available in
  Safari 27.2 on these runners; it leaves the candidates, and PR 796's way is the one that works there.
* **The viewer's**: the 64 × 64 WebGL2 cases arrive and a viewer's-shape case does not: the first of resize, `readPixels`, fence or the
  second post that turns it `null` names what to change, and the fix is the simplest form that avoids it, checked by the viewer check's
  `--paint page-bitmap` and a mutant; then §3's Safari `page-bitmap` arms again.
* **Not decided**: every probe case arrives in Safari and the viewer's record shows a width sent and `null` arrived: what differs lies
  outside the shape copied (the viewer's textures and framebuffer); its next step is named, not guessed.
* **Neither**: the probe gives no case again.

*Refuted if* the viewer's record shows no width sent (the worker had no bitmap: then `transferToImageBitmap`, not the post, is at fault).

**Result, run 52166291258** at `73c3ec55b` (2026-12-27 20:26–20:28 UTC on each image, `macos-15` and `macos-26`, 10 rows each;
the first of the two runs allowed; *measured*, rows [`lab/safari-draws/rows/diagnose-52166291258/`](../../../lab/safari-draws/rows/diagnose-52166291258/)):

| case, made in the worker | Safari 27.2, 4 of 4 rounds | Chrome 159, 4 of 4 |
|---|---|---|
| WebGL2 64 × 64, `transferToImageBitmap`, transferred | 64 × 64 in the worker; **`null` on the page** | arrives, centre `[128, 128, 128, 255]` |
| 2D 64 × 64, `transferToImageBitmap`, transferred | 64 × 64 in the worker; **`null` on the page** | arrives, centre grey |
| WebGL2 or 2D, `transferToImageBitmap`, cloned | the post throws in the worker, `TypeError: Type error` | arrives, centre grey |
| WebGL2 or 2D, `createImageBitmap(canvas)` | rejects in the worker, `InvalidStateError: Cannot create ImageBitmap from canvas that can't be rendered` | arrives, centre grey |
| WebGL2 800 × 563, and the viewer's shape (drawn, read, fenced; first and second post) | `transferToImageBitmap` throws, `UnknownError` | arrives, centre grey |

In the viewer's check (`page-bitmap`, 4 of 4): `bitmaps: [{sent: 800, arrived: "null"}]`, the first bitmap and the check's stop. Safari's
`worker-bitmap` check passed 4 of 4, its `page-bitmap` steps 4 of 4 (they read the status line, not the picture), Chrome's `post` 4 of 4.

* **Safari's, and wider than §6 asked.** No bitmap a worker posts arrives on the page in Safari 27.2 on these runners: the WebGL2 and the
  2D 64 × 64 bitmaps, each present in the worker before the post, arrive `null`; the other two ways to send one fail in the worker. The
  probe holds none of the viewer's code, so the viewer's path is not the cause, and the viewer's own record (800 wide sent, `null`
  arrived) is the same loss. The refutation (no width sent) did not occur.
* **Not decided here:** why the 800 × 563 and the viewer's-shape cases throw `UnknownError` in the probe when the viewer's own
  `worker-bitmap` paint at 800 × 563 transfers without one: their size, or every case after the first six failing in that worker; the
  verdict does not rest on them. Which line of WebKit gives the `null` is *theory* (above), not shown.
* **Scope:** Safari 27.2 under `safaridriver` on GitHub's `macos-15` and `macos-26` images, virtual GPUs; behaviour only. A real Mac, an
  iPhone and the iOS simulators' Safari (where §5's `page-bitmap` passed) are not this run.

*For the owner:* we asked whether the empty picture in the third way was Safari's fault or ours. It is Safari's here: a tiny test page
with none of the viewer's code makes a picture in a worker, plain or WebGL, and sends it to the page; in Chrome every picture arrives,
in Safari on GitHub's Macs every one arrives empty, and the other two ways of sending one fail outright. The viewer shows the same:
the worker sends an 800-pixel-wide picture and the page gets nothing. So there is nothing in our code to fix, and the third way cannot
work in Safari on these machines; PR 796's way stays the only one that works there. Whether a real Mac does the same is not known.

## 10. The four seconds at the seventh step on `macos-15` (pre-registered 2026-12-27 21:17 UTC, before its run)

*Decision:* whether the wait §5 P2 found on PR 796's way is the viewer's (then a fix row and its review) or the harness's (then
what the 4 s is, and §8 says so). *What the rows say* (*measured*, the four runs above): the wait is at the seventh step only,
4.03–4.08 s (once 3.07 s), on both bitmap ways, every `macos-15` round, never on `macos-26` or in Chrome; every such round ends
"received 8, exact 8" with no frame asked again. *What they cannot say:* the seventh step is also the last step and the 8th frame
(index 7), so the rows cannot split "the last step" (what the driver does after it: a 500 ms sleep, then polls the page every 0.2 s)
from "the 8th frame"; and they hold no stamp between the key and the number, so not where the 4 s is spent. `server.log` logs no ask
at `info`; `page-safari.log` is the page server's one line; the `__ways` log was not kept. `transferred`'s hold is §5 P1's, not this.

*The run:* one commit marked `[diagnose]`, `macos-15` only (the workflow's matrix narrowed under that mark), Safari only, PR 796's
way, `diagnose-arms.txt`: `safari-wt-steps-worker-bitmap` (§3's seven steps) and `safari-wt-steps10-worker-bitmap` (the same, ten
steps), two rounds each, seed 1228; **at most one run**. Each round keeps, on the runner's one clock: the driver's time before and
after each key's call (`sent`, `back`), the page's whole `__ways` log (each number and status change, `Date.now()`), and the server's
`ask written` per frame (`RUST_LOG=series_server::transport::link=debug`, the line `where-safari-holds-the-asks.md` §3 used). A
step's stamps: sent → ask written (the server) → received (the status's `received` count reaching the step's frame: decoded and
checked, `exact`) → shown (the number). Checked first here in Chromium is not possible (no Safari); `ways.py` parses.

*Outcomes and what each leads to:*

* **The last step**: in `steps10` the long wait moves to the tenth step and the seventh is quick. The viewer shows a step's frame
  promptly but for the last one, so what differs is the driver's after-loop: the harness's. The stamps say which stage holds it.
* **The 8th frame**: in `steps10` the seventh step still waits and the tenth is quick. Something at frame index 7 in the viewer or the
  server: the stamps name the stage (ask not written, written but not received, received but not shown), and if it is the viewer's
  a fix row and its review are appended.
* **Neither**: no step waits over 1 s in either arm (the wait not reproduced), or both waits: said so, nothing decided.

*Refuted* for "the last step" if `steps`'s seventh step waits but its ask is written late (the server's stamp, not the driver's
polling, then holds the time).

**Result, run 52172914196** at `c9be1e156` (2026-12-27 21:20–21:22 UTC, `macos-15` 15.8.3, Safari 27.2, 4 rows, no miss; the one run
allowed; *measured*, rows [`lab/safari-draws/rows/diagnose-52172914196/`](../../../lab/safari-draws/rows/diagnose-52172914196/)):

| round | the seventh step's wait | its ask written (server) | the session's end (server) | the 8th frame received | steps 8–10 |
|---|---|---|---|---|---|
| `steps` 0 | 4.04 s | +6 ms | +3.01 s, "open uni: connection locally closed" | +4.04 s | — |
| `steps` 1 | 4.06 s | +13 ms | +3.02 s, the same | +4.06 s | — |
| `steps10` 0 | 3.07 s | +7 ms | +3.02 s, the same | +3.06 s | 2.51, 1.94, 1.36 s; never asked on the session; received with the 8th |
| `steps10` 1 | 4.07 s | +4 ms | +3.01 s, the same | +4.06 s | 3.51, 2.95, 2.41 s; the same |

Times from the seventh key's call, one clock. Every key's call returned in 3–53 ms; steps 1–6 each asked within 58 ms and received
within 140 ms (most within 25 and 40).

* **The 8th frame, not the last step.** In `steps10` the seventh step still waits and the steps after it wait only until the 8th
  frame arrives, all four frames received within 7 ms of each other; so not the driver's after-loop, not the harness.
* **Where: Safari's WebTransport, the stall `docs/transport/design.md` T9 already names.** The server begins the 8th frame's answer at
  the step (`ask written` is logged before `media.send`, `server/src/transport/link.rs:88-95`), and the session then ends 3.0 s later
  with the server still trying to open that frame's stream ("open uni"): T9's "on macOS 15 every session stops after 7 frames, the
  server waiting to open the 8th frame's stream" (`docs/transport/evidence/safari-session.md` P4), here on 1-frame-a-step asks. The 3 s
  is the viewer's own stall guard (`deadlines.stallMs: 3000`, `client/transport/downloader.js:31`), which ends the silent session and
  finishes on the WebSocket (`lost`, same file); the frames then arrive 0.04–1.05 s later over it (the server's WebSocket session
  serving the owed frames). So the wait is 3 s of the guard plus the WebSocket's start, once a session.
* **Not the paint, not PR 796's:** both bitmap ways wait alike because the transport is shared; `transferred` hits the same stall,
  hidden under its 15 s hold. On `macos-26`, where T9's count does not bound a session, no step waits.
* **Scope:** `macos-15` and Safari 27.2 under `safaridriver`, loopback, one run of four rows; behaviour, and a runner's times between
  the stages of one round only. A real Mac on macOS 15 is not this run; iOS is not (T9's iPhone cell is owed).

*Verdict:* the viewer's, only in that its guard is what the reader waits for; the defect is T9's, whose fix is already the owner's open
choice there (a recycle after fewer than 7 frames, or the WebSocket on macOS 15), so no fix row is appended here.
