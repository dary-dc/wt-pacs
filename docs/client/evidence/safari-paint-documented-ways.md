# What Apple, WebKit and the standards document about showing a worker's WebGL picture

*2026-12-26, a reading: nothing run. By the session that runs it, which wrote none of
[`where-safari-holds-the-asks.md`](where-safari-holds-the-asks.md) or [`bitmap-hand-off.md`](bitmap-hand-off.md).
Labels: **quoted** (opened and copied verbatim), **theory** (read in source, not run), **measured** (a row of another page,
cited). The searches' raw rows are on `claude/work-ledger` at `a4ebf83b9`.*

*Decides:* the way the viewer paints in WebKit. *Outcomes:* a documented way that WebKit's source does not refute is
taken; where the bitmap hand-off on the transferred canvas (PR 796) is not that way, this page says so.

## 1. The record

### 1.1 WebKit's bug tracker

**How searched** (2026-12-26, `bugs.webkit.org/rest/bug`, product WebKit, created since 2022-01-01, components Canvas,
WebGL, WebGPU, Compositing and — the GPU process has no component of its own — WebKit2, WebKit Process Model, ANGLE,
New Bugs; open and closed; each term as a substring of the title, then of any comment; script `bz-search.py`):

| term | title hits | comment hits |
|---|---|---|
| OffscreenCanvas | 64 | 95 |
| offscreen canvas | 18 | 30 |
| transferControlToOffscreen | 0 | 9 |
| placeholder | 37 | 66 |
| flushDrawingContext | 0 | 7 |
| FlushContextSync | 0 | 0 |
| StreamConnection | 11 | 41 |
| stream connection | 5 | 14 |
| timeout | 451 | 813 |
| GPU process unresponsive | 0 | 1 |
| became unresponsive | 0 | 4 |
| context lost / contextlost / lost context | 16 / 4 / 1 | 25 / 11 / 3 |
| transferToImageBitmap | 5 | 11 |
| bitmaprenderer | 3 | 11 |

1170 distinct bugs. Dropped unread: "timeout"-only hits whose title names none of GPU, stream, canvas, WebGL, offscreen or
worker (714), and test-gardening titles (flaky, constant failure, rebaseline, a platform tag in brackets: 150, listed in
`webkit-bugs-dropped-test-gardening.txt`). Kept 306 (`webkit-bugs-kept.txt`), every title read; 39 opened, comments
read whole. Not searchable: security bugs and Apple's internal radars, which the tracker does not show.

*Corrected 2026-12-27:* these components leave out *Layout and Rendering*, where WebKit files OffscreenCanvas work (244877, 247103,
248419, 250479, 251341) and the stream fix of §1.2 (328269), and *Media*. A later search over every component, with 24
other terms (raw rows on `claude/work-ledger` at `464847134`: 3891 bugs, the tracker's 1000-row cap hit
on the titles "worker" and "hang"; 581 new topical titles read, 25 opened), found the fix in §1.2 and the records added
below.

**What is found** (quoted from the opened bugs):

* **270955**, "Canvas rendering issue in Safari causing delayed rendering compared to Chrome" (NEW, WebGL, Safari 17,
  2024-03-14): "when clicking a button to draw a triangle on the canvas, it often requires multiple clicks (sometimes
  3-4) to render the triangle as expected." … "Adding glFinish() after glDrawArrays resolves the issue, while glFlush()
  does not." A WebGL reviewer: "The problem in Safari - assuming Chrome's behavior is correct - is probably related to
  reliable presentation of an OffscreenCanvas rendered on a background thread." WebKit's engineer: "Note, this is a
  known issue and being addressed in the linked bugs." The linked bugs are 272320 and 272322 (fixed 2024-04, nested
  workers and a tab switch) and 272327, "OffscreenCanvas shows a frame and then loses it with nested workers" (NEW).
  **The nearest record: a worker's WebGL drawn on demand, not shown, open since 2024.** It reports no hold and no lost
  context.
* **303827**, "Webkit: Context lost error on iOS 26.1 Safari" (NEW, WebGL, 2025-12-09): "Trying to access the `webgl`
  context of a canvas will hang the browser for 15 seconds, after which a `Context lost` error occurs and from then on
  said webgl context is unusable." On the page's thread, at `getContext`; WebKit could not reproduce it on "an OS build
  that's close to iOS 26.2". The same 15 s and the same loss on a real iPhone, by another call: the GPU process's channel
  timeout of `where-safari-holds-the-asks.md` §14 (1) (*theory*: the report names no call).
* **331017**, "GPU process is terminated as unresponsive while it is still starting up" (FIXED 2026-11-25,
  327769@main): "When a newly launched GPU process needs more than three seconds before it answers the first connection
  request … the UI process logs GPUProcessProxy::didBecomeUnresponsive … and terminates it. The process is not hung, it
  is only slow to start". A start-up wait, not a draw's read: not this hold.
* **324936**, "WKWebView WebContent becomes permanently unresponsive after RemoteImageBuffer_GetShareableBitmap
  timeouts during a canvas.toBlob() workload" (NEW, 2026-09-23): "The first stable system signal is a 15-second
  synchronous IPC timeout waiting for RemoteImageBuffer_GetShareableBitmap." Another synchronous read of an image buffer
  that the GPU process does not answer for 15 s, on 2D canvases in an app's web view.
* **286707**, "OffscreenCanvas with WebGL goes blank" (NEW, macOS 15, Safari 18): "the offscreen canvas may go blank,
  especially when switching to other windows" … "It seems that one workaround it to use the bitmaprenderer context in an
  on screen canvas to retain the image. However, this is less desirable as it may introduce additional latency or jank".
  **The one place on WebKit's tracker that names a `bitmaprenderer` as a way round a transferred WebGL canvas** — a
  reporter's, not WebKit's.
* **336700**, "The layer tree mirror misses frames an OffscreenCanvas in a worker commits while the main thread is
  busy" (FIXED 2026-12-18): "RemoteLayerTreeDrawingAreaProxy::asyncSetLayerContents(), which is how an OffscreenCanvas
  in a worker displays its frames, doesn't update the RemoteLayerTreeMirror". After the read, on the UI side: not the
  held call.
* **237893**, "Add WebGL testing hooks to make it possible to test GraphicsContextGL calls that time out during WebGL
  operation" (NEW, 2022): "We'd like to test what happens when timeout happens in prepareForDisplay". **262548**,
  "Stream IPC connection should have a default timeout" (NEW). **277853**, "Stream IPC should have per-connection timeout
  and not per operation timeout" (FIXED 2024): "If the receiver hangs so that send times out, it does not matter which
  message it is". WebKit treats a timed-out GPU call as a hung GPU process by design.
* **332916** (NEW, Media, 2026-11-24): "In a macOS 27.2.1 (26B131) guest VM on Apple silicon … a guest driver fault makes
  IOServiceOpen on the paravirtual video decoder (AppleVideoToolboxParavirtualizationDriver) block for 15 s" … "the GPU
  process is killed as unresponsive before it replies". A 15 s block in the GPU process found only in a virtual machine
  of the runners' kind; not §15's signature there (the GPU queues idle in their wait for work, not in a driver).
* Near records: **332832** (NEW, WebKit2, 2026-11-23): a worker reaches the GPU process connection by a main-thread hop
  that "deadlocks when the main thread is waiting on the calling thread"; **332839** (NEW, WebKit2, 2026-11-23), "Send GPU
  process releases and unresponsive reports from the calling thread" (*corrected 2026-12-27:* the quote is 332832's alone); **334338** (FIXED, WebGL,
  2026-12-04): "for alpha: false, the initialization of the alpha of a buffer that nothing wrote" came after the
  displayed frame's fence (ours is `alpha: false`); **330307** (Safari 27.2, WebGL2 frames from `requestAnimationFrame`
  not presented, closed as a duplicate).

No bug reports a worker's WebGL canvas whose second display read waits 15 s and loses its context; none names
`FlushContextSync`. *Corrected 2026-12-27:* **no report of this hold** in what the tracker shows, but a record of a fix whose
signature fits it: 328269 (*Layout and Rendering*, FIXED), §1.2.

### 1.2 WebKit's commits after Safari 27.2's branch

The runners' Safari 27.2 is `safari-7625.2.8.18-branch` at `d953bbedb`, which left `main` at `9d2cc8c98`
(2026-07-06). Read: every commit on `main` from there to `f86dfb23a` (2026-12-26) touching the seven files of
`where-safari-holds-the-asks.md` §14 (200 commits, titles in `webkit-commits-main-after-branch.txt`), and the 8 on the
branch itself; 14 opened. ~~No fix of the held read is found.~~ *Corrected 2026-12-27:* a fix outside the seven files was missed:

* **`3c5ef8070`, 324364@main** (2026-10-21, bug 328269), quoted: "StreamClientConnection::send can hang when 0 to 15
  bytes remain in the stream buffer" … "StreamClientConnection::send (and related methods) can block until the timeout
  expires if fewer than 16 bytes remain in the stream buffer and the server is asleep" … "Nothing signals the server
  while the send waits, so the wait lasts until the default timeout and the send fails. This hangs WebContent's main
  thread and eventually kills the GPUProcess via RemoteGraphicsContextProxy::didBecomeUnresponsive()." … "Fix this by
  making all send methods use StreamClientConnection::tryAcquire(), which flushes a pending batch before it waits for
  space". `sendSync` is among them. **Read in `StreamClientConnection.h`** (*theory*): absent from the runners' Safari
  27.2 (`d953bbedb`: `sendSync` calls `m_buffer.tryAcquire(timeout)`, no `StreamClientConnection::tryAcquire` member) and
  from `safari-7626.1.17-branch` (`2c302603f`) and `safari-7626.1.17.18-branch` (`617681eab`); present at `f86dfb23a`.
  **Its fit** (*theory*): `where-safari-holds-the-asks.md` §15 measured the GPU process's work queues idle in their wait
  for work (a server asleep), the worker on a semaphore in `flushDrawingContext` (the header's send is inlined there),
  `FlushContextSync` failing at the 15 s timeout and the GPU process terminated as unresponsive: the commit's account,
  call for call. **Not shown**: that our stream has under 16 bytes free at the held read. **Safari Technology Preview
  27.0** (21627.1.9.19.2), not held in any arm (`safari-hold-whose-fault.md` on `claude/safari-hold-whose-fault`): whether
  it contains this commit is not shown — no branch of its build is published (the newest is `safari-7626.1.17.18-branch`).
* `985e93c78` (2026-12-11, bug 335370), near: "Stream sends wait for buffer space of a closed connection" … "it lasts
  until the timeout when the connection is invalidated locally or the server is alive".

At `f86dfb23a` (*theory*, read):

* `OffscreenCanvas::commitToPlaceholderCanvas` still posts a task, then calls `surfaceBufferToImageBuffer(...
  DisplayBuffer)`, unless `context->commitToPlaceholder(...)` takes the frame — a zero-copy path added by 8ab172a5c,
  "[GTK][WPE] Implement zero-copy path for WebGL frames of transferred canvases", compiled only under
  `USE(COORDINATED_GRAPHICS) && !USE(TEXTURE_MAPPER)`: not on Apple's platforms.
* `WebGLRenderingContextBase::surfaceBufferToImageBuffer` still makes its buffer and calls
  `buffer->flushDrawingContext();` under the same "FIXME: Remote ImageBuffers do not flush the buffers that are drawn to
  a buffer." Since de2a96075 ("Use copyNativeImage in 2D context drawImage", 2026-08-31, not in 27.2) it first takes the
  picture as a native image the GPU process made, and keeps the buffer until the next frame; a 2D `drawImage` of a WebGL
  canvas now reads that native image. WebKit's own record of this flush: 316650, "WebGL: Obtaining ImageBuffer flushes
  redundantly" (RESOLVED CONFIGURATION CHANGED, 2026-09-11: "Not a problem anymore, WebGL uses NativeImages"); the flush
  is still there.
* `RemoteImageBufferProxy` still sends `FlushContextSync`; the channel's timeout is still `defaultTimeoutDuration =
  15_s`.

Whether these changes spare the second read is not shown by the source; a Safari Technology Preview run would.
*Corrected 2026-12-27:* 324364@main is the one change read that the source ties to the hold's signature (*theory*, above).

### 1.3 Safari's release notes, Apple's documentation and forums, MDN

**How searched** (2026-12-26; the log and every quote in `apple-webkit-mdn.md` beside the raw rows):

* **Release notes**: every version in Apple's index from 16.4 to its newest, "Safari 27.4 Beta Release Notes", 30 pages,
  each fetched from `developer.apple.com/tutorials/data/documentation/safari-release-notes/safari-<v>-release-notes.json`
  (all 200; 26.7, 27.5 and 28 answer 404), grepped for offscreen, `transferControlToOffscreen`, `transferToImageBitmap`,
  `ImageBitmap`, `bitmaprenderer`, `requestAnimationFrame`, context lost, GPU process, composit, WebGPU, worker, WebGL,
  canvas; every match read.
* **WebKit's blog**: 30 posts found by its search for OffscreenCanvas, `transferControlToOffscreen`, bitmaprenderer,
  "WebKit features" and "News from WWDC", each fetched and grepped.
* **Apple's developer documentation**: no page on the subject found. **Developer Forums**: search and thread pages answer
  curl with a bot check; 2 002 thread titles read from the webkit, safari-and-web and safari tags (safari to page 40),
  four threads opened (704724, 737042, 855632, 861045), two not opened (429). None is this hold.
* **MDN**: browser-compat-data's `OffscreenCanvas`, `HTMLCanvasElement`, `ImageBitmapRenderingContext`,
  `DedicatedWorkerGlobalScope`, `WebGLRenderingContext` entries; the pages of `OffscreenCanvas`,
  `transferToImageBitmap`, `transferControlToOffscreen`, `transferFromImageBitmap`, the worker's `requestAnimationFrame`.

**What is found** (quoted):

* Safari 17.0: "Added support for 3D OffscreenCanvas WebGL support. (39882956)"; "Fixed firing the context lost event
  for OffscreenCanvas. (104198422)". WebKit's blog for 16.4: "Rendering can now also be transferred to a worker
  context", the only word found from WebKit on how a worker's canvas is shown.
* Safari Technology Preview 185: "Expanded OffscreenCanvas support for bitmaprenderer, webgl, and webgl2. (271300@main)".
* Safari 27.3 (released): "Fixed an issue where a placeholder `<canvas>` element with no pushed `OffscreenCanvas` frame
  would fail instead of returning a transparent black image. (186229685)". The nearest note to the placeholder's read;
  not this hold.
* **Safari 27.2's notes have no Canvas, WebGL, OffscreenCanvas or worker entry.** No note in any version names
  `transferToImageBitmap`, `bitmaprenderer`, a worker's `requestAnimationFrame`, or a hold.
* MDN's compatibility data, Safari and Safari on iOS alike: `OffscreenCanvas`, `transferControlToOffscreen`,
  `transferToImageBitmap`, the `bitmaprenderer` context of an `OffscreenCanvas` and a worker's `requestAnimationFrame`
  since "16.4"; the `webgl` and `webgl2` contexts since "17"; `webgpu` since "26"; `ImageBitmapRenderingContext` since
  "11.1". No Safari note on any of them.
* **MDN's `OffscreenCanvas` page gives two ways to show the picture**, by name. "Synchronous display of frames produced
  by an `OffscreenCanvas`": "Once a new frame has finished rendering in this context, the transferToImageBitmap() method
  can be called to save the most recent rendered image. … To display the `ImageBitmap`, you can use an
  ImageBitmapRenderingContext context, which can be created by calling `canvas.getContext("bitmaprenderer")` on a
  (visible) canvas element. … A single `OffscreenCanvas` may transfer frames into an arbitrary number of other
  `ImageBitmapRenderingContext` objects." "Asynchronous display of frames produced by an `OffscreenCanvas`": "call
  transferControlToOffscreen() on a <canvas> element, either on a worker or the main thread" … "It's also possible to
  use requestAnimationFrame() in workers".
* MDN, the worker's `requestAnimationFrame`: "calls are paused in most browsers when running in background tabs or
  hidden <iframe>s".

**No record of this hold** in Apple's notes, documentation or forums, WebKit's blog or MDN, by the searches above.

### 1.4 Libraries

**How searched** (2026-12-26; the log, the quotes and each repository's commit in `libraries.md` beside the raw rows):
three.js, Babylon.js and its documentation, PixiJS, deck.gl and luma.gl, MapLibre GL JS, Cesium, Cornerstone3D and
Flutter's web engine. Their trackers through GitHub's search, issues and pull requests apart, with "OffscreenCanvas
Safari", "transferControlToOffscreen", "offscreen worker Safari" and "context lost Safari worker", and a few more per
repository: 99 searches, each logged with its count, what was opened and why the rest was dropped. `flutter/engine`, the
archived engine, answers "cannot be searched". Their sources read on the default branch at the commit named.

**No tracker reports a hold of a worker's WebGL canvas in Safari**, nor a 15 s wait on its display. What each does
there:

* **Flutter's Skwasm renderer** (`flutter/flutter` at `df2f99c3`), the only one of the eight that paints WebGL in a
  worker by itself, and *Corrected 2026-12-27:* only on a cross-origin isolated page (`flutter_js/src/skwasm_loader.js:20–40`:
  `skwasmSingleThreaded: !browserEnvironment.crossOriginIsolated || …`, and the warning "Skwasm will run in
  single-threaded mode"): a constructed `OffscreenCanvas` posted to the worker (`skwasmMessage: 'transferCanvas'`), each
  frame `imageBitmaps.push(canvas.transferToImageBitmap());`, posted back and put on a `bitmaprenderer` canvas by
  `renderContext.transferFromImageBitmap(bitmap);` — **way D, shipped, with no Safari check**
  (`skwasm/library_skwasm_support.js:216–222, :293`; `compositing/render_canvas.dart:107`). Its CanvasKit renderer sends
  Safari elsewhere: `if (configuration.canvasKitForceMultiSurfaceRasterizer || isSafari || isFirefox) { return
  MultiSurfaceRasterizer(` (`canvaskit/renderer.dart:42–50`), on-screen canvases on the page's thread.
* Flutter's tracker on Safari: #145420 (open, 2024): "on Firefox and Safari, calling `transferToImageBitmap` is
  significantly slower, because `transferToImageBitmap` incurs a very expensive call to read all of the pixels in the
  canvas" (no Safari version); #198011 (merged 2026-12-10, Safari 27.2): WebKit's cap is "16 on the main thread, 4 in a
  worker" and "WebKit recycles the least recently drawn context first"; #195105 (open, Safari 27.2): an opt-in mode to
  "draw stable single-canvas scenes directly to a transferred canvas", benchmarked on animations, not on demand;
  #187660 (closed 2026-07-01) calls Skwasm's presentation "impractical on Safari and Firefox because final frame
  presentation depends on `OffscreenCanvas.transferToImageBitmap` / `ImageBitmapRenderingContext.transferFromImageBitmap`".
* **three.js**: a worker only in its example, `transferControlToOffscreen`, drawn every animation frame, Safari let in
  from 17 by its user agent (way B). **Babylon.js, PixiJS**: accept a transferred canvas in a worker, wired by the user,
  no Safari path (way A). **deck.gl and luma.gl, MapLibre, Cesium, Cornerstone3D**: WebGL on the page's thread (way E);
  luma.gl and Cornerstone3D copy each frame to visible canvases by 2D `drawImage`. None uses `bitmaprenderer` but
  Flutter.

## 2. What the standard asks of a worker, beside what ours does

**Quoted**, the HTML standard (`html.spec.whatwg.org`, fetched 2026-12-26):

* "The bitmap of the OffscreenCanvas object is pushed to the placeholder canvas element as part of the OffscreenCanvas's
  relevant agent's event loop's update the rendering steps." (§4.12.5.3)
* A worker's event loop: "If this event loop's agent's single realm's global object is a supported
  DedicatedWorkerGlobalScope and the user agent believes that it would benefit from having its rendering updated at this
  time: … Run the animation frame callbacks for that DedicatedWorkerGlobalScope, passing in now as the timestamp. Update
  the rendering of that dedicated worker to reflect the current state." (§8.1.7.3)
* "Inside workers, requestAnimationFrame() can be used together with an OffscreenCanvas transferred from a canvas
  element." — its example draws in `requestAnimationFrame(draw)`. (§8.10)
* `transferToImageBitmap()`: "Let image be a newly created ImageBitmap object that references the same underlying
  bitmap data as this OffscreenCanvas object's bitmap. Set this OffscreenCanvas object's bitmap to reference a newly
  created bitmap of the same dimensions … This means that if the rendering context of this OffscreenCanvas is a
  WebGLRenderingContext, the value of preserveDrawingBuffer will have no effect."
* `ImageBitmapRenderingContext` "is a performance-oriented interface that provides a low overhead method for displaying
  the contents of ImageBitmap objects. It uses transfer semantics to reduce overall memory consumption."
* WebGL 1.0 (KhronosGroup/WebGL `specs/latest/1.0/index.html` at `2b9666b8a`): "WebGL presents its drawing buffer to
  the HTML page compositor immediately before a compositing operation, but only if at least one of the following have
  been called since the previous compositing operation: Context creation, Canvas resize, Any of the [Draw Operations],
  called while the drawing buffer is the currently bound (draw) framebuffer." … "Before the drawing buffer is presented
  for compositing the implementation shall ensure that all rendering operations have been flushed to the drawing
  buffer."

**Ours, call by call** (`client/paint/paint-worker.js` and `client/view/view-worker.js` at `claude/release-v0`
`2c2fc1849`):

| step | ours | the standard |
|---|---|---|
| 1 | the page transfers its canvas; the view worker gets it in `start` | as the standard's example |
| 2 | `getContext("webgl2", { alpha: false, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: false })` | any attributes allowed |
| 3 | a paint runs when a `show` message or a decoded frame asks, **in a message task, never in `requestAnimationFrame`** | the example draws in the worker's animation frame; nothing requires it ("can be used") |
| 4 | the canvas's `width`/`height` set in the worker only when they change | allowed; the placeholder's size follows "only … during the … update the rendering steps" |
| 5 | pass 1 into a framebuffer (`R16UI`/`R16I` source, an `RGBA8` target), pass 2 a quad to the default framebuffer | a draw on the drawing buffer marks it for presentation |
| 6 | no `gl.flush()`, `gl.finish()` or fence in the product; a lab's `settle` adds a fence wait | "the implementation shall ensure that all rendering operations have been flushed" |
| 7 | the task returns; WebKit's posted commit reads the canvas | the push happens in "update the rendering" |

**Departures.** One: we paint outside a worker's animation frame (step 3). The standard permits it: "the user agent
believes that it would benefit" leaves the rendering's moment to the engine, and nothing in it ties a draw to a frame
callback. In WebKit it changes nothing on the held path (*theory*): the commit is posted by every draw through
`scheduleCommitToPlaceholderCanvas` (`OffscreenCanvas.cpp:412–421` at `d953bbedb`), and the worker's animation controller
(`WorkerAnimationController.cpp`) runs callbacks and commits nothing. Step 6 is the engine's duty, not the page's.
No other departure is found.

## 3. The ways

| way | given as a way to show a worker's picture by | since Safari | exact 16-bit samples | cost by its mechanism (*theory*) | takes the held read in WebKit's source (*theory* at `d953bbedb`) | who ships it |
|---|---|---|---|---|---|---|
| A. transferred canvas, as today | the standard ("pushed to the placeholder canvas element"); MDN's "asynchronous display"; WebKit's blog | 17 | yes (`R16UI` texture) | no copy by us; WebKit copies the drawing buffer into a new image buffer per frame; *corrected 2026-12-27:* the commit to the placeholder then clones that buffer, a second full-frame copy, and flushes the clone synchronously on the worker (`PlaceholderRenderingContext.cpp:63–66`, `ImageBuffer.cpp:245–265, 283–286`); *corrected again 2026-12-27:* before that clone, the commit copies the buffer to the placeholder's layer, as C's cell lists (`PlaceholderRenderingContext.cpp:53–59`, `ca/cocoa/GraphicsLayerAsyncContentsDisplayDelegateCocoa.mm:47–49`, `RemoteImageBufferProxy.cpp:275–292, 308–311`) | **yes**: `commitToPlaceholderCanvas` → `surfaceBufferToImageBuffer` → `flushDrawingContext` → `FlushContextSync`; held, measured (§8–§15 there) | three.js and Babylon.js (wired by the user), PixiJS |
| B. A inside the worker's `requestAnimationFrame` | the standard's own example; MDN | 17 (a worker's frames 16.4) | yes | as A, plus a frame's wait before a paint | **yes**, the same commit (§2 above) | three.js's example |
| C. bitmap on the transferred canvas, in the worker (PR 796) | its parts only: MDN's data (`bitmaprenderer` on an `OffscreenCanvas`), Technology Preview 185; not given as a way by anyone | 17 | yes | ~~one transfer, no copy (the bitmap takes the drawing buffer)~~ ~~two copies and a synchronous flush per frame~~ *corrected 2026-12-27, three times:* each frame, (1)–(3) on the worker: (1) `transferToImageBuffer` makes a new buffer and paints the drawing buffer into it (`WebGLRenderingContextBase.cpp:868–891`); (2) the commit to the placeholder copies it to the placeholder's layer, whose delegate Cocoa always makes once the placeholder is composited (`GraphicsLayerCA.cpp:5357–5364`, set by `PlaceholderRenderingContext.cpp:94–103`): a clone, then either a flush that waits and a mapped copy or a copy message to the GPU process, by `canMapBackingStore()`, not determined here (`PlaceholderRenderingContext.cpp:53–59`, `ca/cocoa/GraphicsLayerAsyncContentsDisplayDelegateCocoa.mm:47–49`, `RemoteImageBufferProxy.cpp:275–292, 308–311`); (3) it clones the buffer again for the page (`ImageBuffer.cpp:245–265, 283–286`) and flushes that clone, a call that waits (`RemoteImageBufferProxy.cpp:431–438, 495–499`); ~~the page's thread does nothing~~ *corrected 2026-12-27:* then (4) it posts the clone to the page's thread, which sinks it into an image buffer (a move, no pixel copy read there), copies it to the layer again only if the worker's copy is older, and sets it on the placeholder, with no paint: the placeholder delegates display (`PlaceholderRenderingContext.cpp:69, 74, 80–87, 89, 134–147`, `RemoteImageBufferProxy.cpp:527–532`, `CanvasRenderingContext.cpp:104`) | ~~no~~ **yes in kind** (corrected 2026-12-27): `transferToImageBuffer` makes, prepares and paints with no flush, but every commit to a placeholder ends in `setPlaceholderBuffer`, which clones the frame and sinks the clone, `sinkIntoSerializedImageBuffer` → `flushDrawingContext` → `FlushContextSync` on the worker each frame, as in A, B and G (`PlaceholderRenderingContext.cpp:63–66`, `RemoteImageBufferProxy.cpp:431–438, 495–499`); not held, measured (§17 there; `bitmap-hand-off.md` §8) | none found |
| D. bitmap posted to the page, put on a canvas there | MDN's "synchronous display", by name; the standard's `ImageBitmapRenderingContext`; bug 286707's reporter | 17 | yes | ~~*corrected 2026-12-27:* one copy (`transferToImageBuffer`, as C), a post, and a put on the page's thread; no clone, no flush~~ *corrected again 2026-12-27:* each frame: on the worker, `transferToImageBuffer`'s copy (C's (1)); a post; on the page's thread, a put (no copy: `ImageBitmapRenderingContext.cpp:67–94`) and, at the repaint after it, a paint of the buffer into the page's layer, a full-frame copy recorded there: a `bitmaprenderer` context does not delegate display (`CanvasRenderingContext.cpp:99–105`, `CanvasRenderingContext.h:75–77`), so `HTMLCanvasElement::paint` draws it (`HTMLCanvasElement.cpp:615–649`, `drawImageBuffer` at `:640–642`); no clone and no flush that waits on this path (the page's canvas has no placeholder) | **no** in the worker (the same `transferToImageBitmap`) nor on the page (a `bitmaprenderer` of its own, no placeholder); measured not held (§10, §15 there) | Flutter (Skwasm, on a cross-origin isolated page) |
| E. WebGL on the page's thread, no transfer | a way to paint, not to show a worker's picture | WebGL2 15 | yes | the page's thread uploads and draws: busy while it does | **no** when composited: the canvas's layer takes the display buffer (`HTMLCanvasElement::paint` reads only when not `usesContentsAsLayerContents()`, printing or snapshotting) | deck.gl, MapLibre, Cesium, Cornerstone3D; Flutter's CanvasKit on Safari |
| F. window computed on the processor, a 2D canvas | a way to paint, not to show a worker's picture | 16.4 in a worker | yes (the window reads the samples) | one pass over every pixel on a processor; a 2D canvas upload | not WebGL; a 2D canvas's read in a worker is another remote image buffer read (*theory*: bug 324936 is its 15 s on 2D) | none of the eight |
| G. WebGPU in a worker | WebGPU and the standard (transferred canvas) | 26 | yes (`r16uint`) | as A | **yes in kind**: `GPUCanvasContextCocoa::surfaceBufferToImageBuffer` calls `buffer->flushDrawingContext()` in its prepare callback (`GPUCanvasContextCocoa.mm:385`) | none of the eight found |

A to D need WebGL in a worker, a Safari setting ("Allow WebGL in Web Workers", `AllowWebGLInWorkers`, stable, on with
`ENABLE(WEBGL_IN_WORKERS)` in `UnifiedWebPreferences.yaml` at `d953bbedb`) that a reader can turn off (bug 318845).

## 4. Recommendation

**Ranked by what documents each as a way to show a worker's picture**: A and B (the standard, its example, MDN's
"asynchronous display", WebKit's blog) above D (MDN's "synchronous display", by name, and the standard's
`ImageBitmapRenderingContext`) above C (its parts documented — the `bitmaprenderer` context of an `OffscreenCanvas` since
Safari 16.4 in MDN's data, "Expanded OffscreenCanvas support for bitmaprenderer" in Technology Preview 185 — but given
nowhere as a way to show a frame) above G. E and F are documented ways to paint, not to show a worker's picture: they
move the paint off the worker.

**What the source refutes** (*theory*, `d953bbedb`; measured where cited): A (held, measured), B (the same commit; not
measured — the run of `safari-hold-whose-fault.md` is the test) and G (the same flush in kind; not measured). ~~It refutes
neither C nor D.~~ *Corrected 2026-12-27:* C keeps a synchronous flush on the worker each frame (§3), so the source does not spare
it, though it was measured not held; with 324364@main that flush is a send on the same stream (*theory*). D alone has no
synchronous flush on the worker.

**The most documented way the source does not refute is D, MDN's synchronous display**: `transferToImageBitmap()` in the
worker, the bitmap posted to the page, `transferFromImageBitmap()` on a visible canvas element's `bitmaprenderer`. Not
held on the runners (`where-safari-holds-the-asks.md` §10, §15, a stand-in). Shipped on Safari by Flutter's Skwasm. Its cost, by
mechanism: one post a frame and one transfer on the page's thread (*corrected 2026-12-27:* and one paint of the frame into the page's layer there, §3); WebKit's `transferToImageBuffer` copies the drawing
buffer into a new image buffer in the GPU process (*theory*), and Flutter reports the call slow on Safari (#145420, no
version), and #187660 calls this presentation "impractical on Safari". It holds one of WebKit's four worker WebGL
contexts (#198011), as every worker way does.

**PR 796's way is C, not D.** It makes the same two calls but puts the `bitmaprenderer` on the transferred canvas, in
the worker, so ~~the page's thread does nothing~~ (*corrected 2026-12-27:* WebKit still posts each frame to the page's thread and sets it on the placeholder there, with no paint, §3); Flutter ships D on Safari, nobody found ships C; MDN's text names "a (visible) canvas element", and no Apple, WebKit or
MDN page gives C as a way to show a frame. ~~In WebKit's source C and D take the same path … so C is as safe from the
held read as D by the source~~ *Corrected 2026-12-27:* they share `transferToImageBuffer` with no flush, but C's commit to the
placeholder clones the frame and flushes the clone synchronously on the worker (§3), and D's page canvas has no
placeholder. *Corrected 2026-12-27:* so C's saving is not free. C spares the page's thread D's paint and the script's own message and put, not a post (*corrected 2026-12-27:* WebKit posts each frame to the page's thread, §3); it costs,
per frame, ~~a second GPU-side copy of the frame and a waiting round trip on the worker that D does not~~ *corrected again
2026-12-27:* more copies than D, all on the worker, and at least one call that waits on the GPU process, which D does not
make; D costs a post, a put and a paint on the page's thread, with no call that waits (§3, *theory*). What
either side costs in time is not measured. C is measured not held (§17 there, `bitmap-hand-off.md` §8), and the source does not say why; it is the less
documented of the two, and the less spared by the source.

**What would refute it.**

* `safari-hold-whose-fault.md` finding that the smallest page, or three.js's example, is **not** held on a transferred
  canvas: then the fault is ours, A — the most documented way — is corrected and kept, and neither C nor D is needed.
* A paint in its worker's animation frame (B) shown with no hold: then B, the standard's own example, wins over C and D.
* A Safari Technology Preview at or after `f86dfb23a` where A is not held: WebKit fixed it, and C or D is kept only for
  the Safari versions before it. Technology Preview 27.0 is not held (`safari-hold-whose-fault.md`); whether it holds
  324364@main is not shown (§1.2).
* A run of C or D on Safari where the page's frame number moves and the canvas does not (bug 272327's "shows a frame
  and then loses it"): then the hand-off is not shown either.

**Whose faults.** No departure of ours from the standard is found that WebKit's source makes matter (§2). The hold is in
WebKit's own read. ~~which no record names~~ *Corrected 2026-12-27:* no report names it, but 324364@main fixes a stream send held
to its timeout with the same signature (§1.2, *theory*; not shown for our stream).

## 5. For the owner

We searched everything public that we could reach: WebKit's bug tracker since 2022, WebKit's code changes since the
Safari our test machines run, every set of Safari release notes from 16.4 to the current beta, Apple's documentation
and forums, MDN, and the trackers and code of eight graphics libraries. Nobody has reported the exact hold we see. The
nearest report is an open 2024 bug where a worker's WebGL drawing, made on demand as ours is, sometimes does not appear
on screen.

*Corrected 2026-12-27:* we first wrote that WebKit had not fixed it. A review found a WebKit change from October that we
had missed. It fixes a case where the browser sends a message to its graphics process, finds the shared message space
nearly full while that process is asleep, and waits the full 15 seconds before giving up and killing the process. That
is exactly what we measured, step by step, though we have not shown that our page fills that space. The change is not
in the Safari our test machines run. Apple's preview build, which does not freeze, may or may not contain it: nothing
published says.

Compared with the standard, the only thing we do differently is paint when a frame arrives rather than in a worker's
animation frame. The standard allows that, and in WebKit's code it does not change the call that holds. The test run
in `safari-hold-whose-fault.md` is what settles it.

Among the documented ways to get a worker's picture on screen that WebKit's code does not rule out, the best documented
is MDN's "synchronous display". The worker turns each frame into a bitmap and sends it to the page, and the page puts it
on a canvas. Flutter ships this on Safari. PR 796 makes the same two calls but keeps the bitmap in the worker, on the
canvas the page handed over. That spares the page's thread the paint, but not a message: (corrected 2026-12-27, three times) WebKit's code
still sends each frame to the page's thread to set it there, and copies each frame more times than the documented way does. Nobody documents it as a way to show a frame and
nobody we found ships it. We first wrote it was just as safe by WebKit's code; corrected 2026-12-27, it is not: on that
canvas WebKit still makes at least one waiting call to its graphics process per frame, the kind of call that froze, and the
documented way makes none. It did not freeze on our test machines, and the code does not say why. Choosing between them is yours to make: the
documented way, at the cost of one message to the page and, on its thread, one put and one paint per frame, or PR 796's
undocumented but measured way, at the cost of more copies and a wait on the worker, and WebKit's own message to the page, per frame. Which costs more time is not measured. Neither is
needed if `safari-hold-whose-fault.md` finds the fault is ours.
