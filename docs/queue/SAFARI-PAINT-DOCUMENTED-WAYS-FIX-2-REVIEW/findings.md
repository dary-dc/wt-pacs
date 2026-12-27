# SAFARI-PAINT-DOCUMENTED-WAYS-FIX-2-REVIEW: findings

Blind review of the second fix of `docs/client/evidence/safari-paint-documented-ways.md`, `claude/safari-paint-documented-ways`
`c1dc5f7c1..1c5b98881` (PR 1023, draft into `claude/safari-bitmap-handoff`), 2026-12-27. A reading: nothing run on a
browser. The reviewer wrote none of the page, its reviews or its fixes. Sources: WebKit's git (`github.com/WebKit/WebKit`,
`safari-7625.2.8.18-branch` = `d953bbedb514f5e274f9fa2465a8bc75391e891a`, depth 1, blobless, files read whole by
`git show`), bugs.webkit.org REST. Every source line below is *theory* (read, not run).

## The brief's checks

* **The cited lines, re-read at `d953bbedb`.** All as the fix says:
  `WebGLRenderingContextBase.cpp:868–891` creates a buffer and paints `copyNativeImageYFlipped(DisplayBuffer)` into it;
  `ImageBuffer.cpp:245–265, 283–286` `clone()` → `copyImageBuffer`, a new buffer drawn whenever the source has another
  ref; `ImageBitmapRenderingContext::surfaceBufferToImageBuffer` (`:110–119`) returns its own `m_buffer`, so the clone
  draws; `PlaceholderRenderingContext.cpp:63–66` clone and sink; `RemoteImageBufferProxy.cpp:431–438, 495–499` the sink's
  `flushDrawingContext` → `sendSync(FlushContextSync())` after a draw; `OffscreenCanvas.cpp:283–295` D's
  `transferToImageBitmap` is the same `transferToImageBuffer`; `ImageBitmapRenderingContext.cpp:67–94` the page's
  `transferFromImageBitmap` takes the bitmap's buffer with no copy.
* **Each hunk maps to the brief.** Four hunks: line 6 and line 43 (m2), §1.1 332832/332839 (m1), §3 rows A, C, D and §4,
  §5 (B1). Nothing else changed; no line doc touched.
* **m1** holds: 332832's comments contain "deadlocks when the main thread is waiting on the calling thread"; 332839's
  are without it, its title "GPUP: Send GPU process releases and unresponsive reports from the calling thread".
* **m2** holds: no row name left in the page; `a4ebf83b9` holds `docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS/` (9 files),
  `464847134` holds `…-REVIEW/` (`bz-own*`, `findings.md`), as cited.
* **Corrected in place.** Every changed claim carries a dated *Corrected 2026-12-27* or a strike where it stood.
* **Line-doc size step** on a scratch merge of `1c5b98881` onto `claude/safari-bitmap-handoff` (`--no-ff`, no conflict;
  the target is an ancestor): "line docs within 12 288 bytes"; `docs/lines/client.md` is 12 288 bytes, at the limit.

## Blocker

**B1. The new cost cells count only part of each side, and the comparison §4 and §5 draw from them, "a second GPU-side
copy … that D does not" / "copies each frame a second time, which the documented way does not", is refuted by the
source at `d953bbedb`.** *Theory.*
(i) *C and A make more than the fix counts, on the worker.* `setPlaceholderBuffer` (`PlaceholderRenderingContext.cpp:53–59`),
before the clone the fix cites, calls `m_delegate->tryCopyToLayer(imageBuffer, opaque)` when the placeholder has a layer
delegate; on Cocoa `GraphicsLayerCA::createAsyncContentsDisplayDelegate` (`GraphicsLayerCA.cpp:5357–5364`) always makes one,
set by `setContentsToLayer` (`:94–103`). `GraphicsLayerAsyncContentsDisplayDelegateCocoa::tryCopyToLayer` (`.mm:47–49`) is
`ImageBuffer::sinkIntoNativeImage(image.clone())`: a further clone (a full-frame copy), then `RemoteImageBufferProxy::
sinkIntoNativeImage` → `copyNativeImage` (`:275–292, 308–311`), which either flushes the drawn clone (`flushDrawingContext`,
a second synchronous round trip) and copies a mapped image, or sends `CopyNativeImage` (another copy in the GPU process),
by `canMapBackingStore()`, not determined here. So C, with a composited placeholder, is three or four copies per frame
and at least one waiting call; A is the same past WebGL's own copy.
(ii) *D makes a second copy too, on the page.* A `bitmaprenderer` context does not delegate display
(`CanvasRenderingContext.cpp:99–105`: placeholder or GPU-based only), so `HTMLCanvasElement::usesContentsAsLayerContents`
(`:615–623`) is false and `HTMLCanvasElement::paint` (`:625–649`) draws the buffer into the page's layer
(`drawImageBuffer`, `:640–642`) at each rendering update: a full-frame copy recorded on the page's thread. No
synchronous flush is on that path. So D's "one copy … a put" leaves out its paint.
What survives: C spares the page's thread and costs more copies than D plus a waiting call on the worker per frame; D
costs a post, a put and a paint on the page's thread, with no waiting call. The recommendation (D) and "C measured not
held" are not touched. Not measured: what any of these copies costs in time.

## Minors

None new. m3 of the first fix review (the #187660 fragment) stands as noted there.

## Verdict

Not ready to merge. Every check of the brief holds but one: B1 appends SAFARI-PAINT-DOCUMENTED-WAYS-FIX-3 and its review.
