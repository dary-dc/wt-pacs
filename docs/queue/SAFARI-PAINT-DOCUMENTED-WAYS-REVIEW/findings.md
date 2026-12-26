# SAFARI-PAINT-DOCUMENTED-WAYS-REVIEW: findings

Blind review of `docs/client/evidence/safari-paint-documented-ways.md`, `claude/safari-paint-documented-ways` at
`709ab7bff` (PR 1023, draft into `claude/safari-bitmap-handoff`), 2026-12-26. A reading: nothing run on a browser. The
reviewer wrote none of the work. Raw rows of the review's own search beside this file (`bz-own.py`, `bz-own.json`,
`bz-own-new.txt`).

## The review's own search (other words than the page's)

* **bugs.webkit.org REST**, product WebKit, created since 2022-01-01, **every component** (the page took eight), 24
  terms, title or comments: OffscreenCanvas, offscreen, worker, hang, freeze, frozen, stall, unresponsive, WebGL, not
  updating, blank (titles); transferFromImageBitmap, commitToPlaceholder, surfaceBufferToImageBuffer, prepareForDisplay,
  RemoteGraphicsContextGL, "15 seconds", "15s timeout", "IPC timeout", GetShareableBitmap, FlushContext,
  WorkerAnimationController, didBecomeUnresponsive (comments). Counts in `bz-own.py`'s output: 3891 distinct bugs;
  "worker" and "hang" titles hit the tracker's 1000 cap (a limit of this search). Removed: the page's 306 kept and 149
  gardening ids; kept those whose title names offscreen, WebGL, canvas, GPU process, bitmap, placeholder, context lost
  or WebGPU and is not test gardening: **581** (`bz-own-new.txt`), every title read; 25 opened, comments read.
* **WebKit's main**, a blobless clone since 2026-07-01 (tip `350398e7a`, 2026-12-26): commit messages from `9d2cc8c98`
  grepped for offscreen, placeholder, transferToImageBitmap, bitmaprenderer, unresponsive, FlushContext,
  GPUProcessConnection, stream connection, IPC timeout, timeout; and every commit touching
  `StreamClientConnection.h`, `PlaceholderRenderingContext.cpp` and `ImageBitmapRenderingContext.cpp` (not among the
  page's seven files), 40 read. The page's count re-derived: **200** commits on the seven files, `9d2cc8c98..f86dfb23a`.

## Blockers

**B1. A fix already made, missed: 324364@main.** `3c5ef8070` (2026-10-21, bug 328269, component *Layout and
Rendering*, FIXED), "StreamClientConnection::send can hang when 0 to 15 bytes remain in the stream buffer", quoted:
"StreamClientConnection::send (and related methods) can block until the timeout expires if fewer than 16 bytes remain
in the stream buffer and the server is asleep" … "Nothing signals the server while the send waits, so the wait lasts
until the default timeout and the send fails. This hangs WebContent's main thread and eventually kills the GPUProcess
via RemoteGraphicsContextProxy::didBecomeUnresponsive()." … "Fix this by making all send methods use
StreamClientConnection::tryAcquire(), which flushes a pending batch before it waits for space". Its fix is in `sendSync`
too. *Theory, read*: absent from the runners' Safari 27.2 (`d953bbedb`: `sendSync` still calls
`m_buffer.tryAcquire(timeout)`, no `StreamClientConnection::tryAcquire` member) and from `safari-7626.1.17-branch`
(`2c302603f`) and `safari-7626.1.17.18-branch` (`617681eab`); present at `f86dfb23a`. Its signature is the hold's as
measured in `where-safari-holds-the-asks.md` §15: the GPU process's work queues idle in their wait for work (a server
asleep), the worker on a semaphore in `flushDrawingContext` (`StreamClientConnection.h` is a header, inlined),
`FlushContextSync` failing at the 15 s timeout, the GPU process terminated as unresponsive. Not shown: that our stream
has under 16 bytes free at the second read. So §1.2's "No fix of the held read is found", §4's "WebKit's own read, which
no record names" and §5's "WebKit has not fixed it in the code it has published" are not true as written. Missed because
the bug's component is outside the eight searched and the file outside the seven read.

**B2. C is not "as safe as D by the source".** §3 row C, §4 ("C and D take the same path … so C is as safe from the
held read as D by the source") and §5 ("just as safe by WebKit's code"). *Theory, read at `d953bbedb`*: every commit to
a placeholder ends in `PlaceholderRenderingContextSource::setPlaceholderBuffer`, which does `imageBuffer.clone()` and
`ImageBuffer::sinkIntoSerializedImageBuffer(...)` (`PlaceholderRenderingContext.cpp:63–66`; the same at `f86dfb23a`
`:161–164`). The clone is a new buffer drawn from the source (`ImageBuffer.cpp:245–265`, the source not held once), and
`RemoteImageBufferProxy::sinkIntoSerializedImageBuffer` calls `flushDrawingContext()` (`RemoteImageBufferProxy.cpp:495–499`),
whose drawn buffer takes `sendSync(Messages::RemoteImageBuffer::FlushContextSync())` (`:431–438`). So A, B, C and G keep
a synchronous flush on the worker each frame; D, whose frame goes to the page's `bitmaprenderer` and through no
placeholder, has none. `where-safari-holds-the-asks.md` §17 already says "The source does not decide whether
`setPlaceholderBuffer` with a buffer that has draws pending waits elsewhere". C measured not held on the runners stands;
"as safe by the source" does not. With B1, that sync send is a send on the same stream (*theory*).

## Minors

* **m1. 332916** (NEW, Media, 2026-11-24), on a macOS 27.2.1 guest VM on Apple silicon: "a guest driver fault makes
  IOServiceOpen on the paravirtual video decoder … block for 15 s" … "the GPU process is killed as unresponsive before it
  replies". A record of a VM-only 15 s block in the GPU process on the runners' kind of machine; it differs from §15 (the
  GPU queues idle, not in a driver). Belongs in §1.1 with the fixture's limit.
* **m2. 316650**, "WebGL: Obtaining ImageBuffer flushes redundantly" (RESOLVED CONFIGURATION CHANGED, 2026-09-11: "Not a
  problem anymore, WebGL uses NativeImages"): WebKit's own record on the flush §1.2 reads; the flush is still at
  `f86dfb23a` (`WebGLRenderingContextBase.cpp:900–903`, verified). Cite beside `de2a96075`.
* **m3. Near records:** `985e93c78` (2026-12-11, "Stream sends wait for buffer space of a closed connection": "it lasts
  until the timeout when the connection is invalidated locally or the server is alive"); 332832/332839 (NEW, worker
  threads reach the GPU process connection with a main-thread hop that "deadlocks when the main thread is waiting on the
  calling thread"); 334338 (FIXED 2026-12-09: for `alpha: false`, ours, a displayed buffer's completion came after its
  fence); 330307 (Safari 27.2, WebGL2 frames not presented, closed as a Wasm duplicate).
* **m4. Flutter's Skwasm paints in a worker only on a cross-origin isolated page**: `flutter_js/src/skwasm_loader.js:20–40`
  at `df2f99c3` (`skwasmSingleThreaded: !browserEnvironment.crossOriginIsolated || …`, and the warning "Skwasm will run
  in single-threaded mode"). §1.4's "by default" and §3's "who ships it" should say so. The page's own raw rows hold
  #187660, which calls this presentation "impractical on Safari and Firefox because final frame presentation depends on
  `OffscreenCanvas.transferToImageBitmap` / `ImageBitmapRenderingContext.transferFromImageBitmap`": D's cost in §4.
* **m5.** WebGL in a worker is a Safari feature flag, "Allow WebGL in Web Workers" (`AllowWebGLInWorkers`, stable, on
  with `ENABLE(WEBGL_IN_WORKERS)`, `UnifiedWebPreferences.yaml` at `d953bbedb`); bug 318845 has readers turning it off.
  Worth one clause under "since Safari" for A, B, C, D and G.
* **m6.** The page names queue rows (SAFARI-HOLD-WITHOUT-OUR-CODE four times, SAFARI-PAINT-DOCUMENTED-WAYS once):
  `CLAUDE.md` §Names keeps them out of `docs/`.
* **m7.** The page's bug search left out *Layout and Rendering*, where WebKit files OffscreenCanvas work (244877,
  247103, 248419, 250479, 251341 and B1's 328269); its "no record" is true only of the components it names, which §1.1
  does say.

## Checked and holding

* **Quotes opened**, all verbatim: the ten bugs §1.1 quotes (270955, 272327, 303827, 331017, 324936, 286707, 336700,
  237893, 262548, 277853); the HTML standard's nine passages (fetched 2026-12-26); MDN's `OffscreenCanvas` (both display
  sections, "(visible) canvas element", "either on a worker or the main thread", the worker's `requestAnimationFrame`)
  and the worker `requestAnimationFrame` page; Safari 17.0's two notes and 27.3's placeholder note.
* **WebKit's source at the lines cited**: `OffscreenCanvas.cpp:398–421` and the `didDraw` post (`:348`) at
  `d953bbedb`; `ImageBitmapRenderingContext.cpp:110–120`; `WebGLRenderingContextBase.cpp:868–885` (no flush) and
  `:807–810`; `GPUCanvasContextCocoa.mm:385`; `HTMLCanvasElement::paint` (`:632`); `RemoteImageBufferProxy.cpp:438`
  (`:519` at `f86dfb23a`); the zero-copy path under `USE(COORDINATED_GRAPHICS) && !USE(TEXTURE_MAPPER)`
  (`OffscreenCanvas.cpp:467` at `f86dfb23a`); `WorkerAnimationController.cpp` commits nothing.
* **Flutter** at `df2f99c3`: `library_skwasm_support.js:216–222, :293`, `canvaskit/renderer.dart:42–44`.
* **Our departures, at `client/paint/paint-worker.js` and `client/view/view-worker.js` (`claude/release-v0`
  `2c2fc1849`, still its tip)**: the one named holds (paints from message tasks; no `requestAnimationFrame` in
  `client/` but the page's own); no `flush`, `finish` or fence in the product (`settle` is a lab's); `readPixels` only
  under `read`, which the product never sets; the page never reads the placeholder (no `drawImage`, `toBlob`,
  `toDataURL` or `captureStream` on it in `client/`). No other departure found.
