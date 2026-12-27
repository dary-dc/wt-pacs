# SAFARI-PAINT-DOCUMENTED-WAYS-FIX-3-REVIEW: findings

Blind review of the third fix of `docs/client/evidence/safari-paint-documented-ways.md`, `claude/safari-paint-documented-ways`
`1c5b98881..620796182` (PR 1023, draft into `claude/safari-bitmap-handoff`), 2026-12-27. A reading: nothing run on a
browser. The reviewer wrote none of the page, its reviews or its fixes. Source: WebKit's git (`github.com/WebKit/WebKit`,
`safari-7625.2.8.18-branch` = `d953bbedb514f5e274f9fa2465a8bc75391e891a`, depth 1, blobless, files read by `git show`).
Every source line below is *theory* (read, not run).

## The brief's checks

* **The new cited lines, re-read at `d953bbedb`.** All as the fix says:
  `html/canvas/PlaceholderRenderingContext.cpp:53–59` `setPlaceholderBuffer` calls `m_delegate->tryCopyToLayer(imageBuffer,
  opaque)` under the lock, before the clone at `:63–66`; `:94–103` `setContentsToLayer` sets `m_delegate` from
  `layer.createAsyncContentsDisplayDelegate` (the page cites `:93–103`: line 93 is blank, harmless);
  `platform/graphics/ca/GraphicsLayerCA.cpp:5357–5364` returns the existing Cocoa delegate or a new one, never null;
  `ca/cocoa/GraphicsLayerAsyncContentsDisplayDelegateCocoa.mm:47–49` `tryCopyToLayer` is
  `ImageBuffer::sinkIntoNativeImage(image.clone())`; `WebProcess/GPU/graphics/RemoteImageBufferProxy.cpp:275–292`
  `copyNativeImage`: `canMapBackingStore()` → `flushDrawingContext()` and a mapped copy, else a `CopyNativeImage` message;
  `:308–311` `sinkIntoNativeImage` is `copyNativeImage()`.
  D's path: `CanvasRenderingContext.cpp:99–105` `delegatesDisplay` is `isPlaceholder() || isGPUBased()` (Skia's 2D aside);
  `CanvasRenderingContext.h:75–77` `isGPUBased` is WebGPU or WebGL, `BitmapRenderer` a type of its own;
  `HTMLCanvasElement.cpp:615–623` `usesContentsAsLayerContents` needs `delegatesDisplay()`, `:625–649` `paint` draws
  `surfaceBufferToImageBuffer(DisplayBuffer)` with `drawImageBuffer` (`:640–642`) when it is false. No flush on that path.
* **Corrected in place.** Rows A, C, D of §3, §4's D and C paragraphs and §5 each carry a dated *corrected* line or a
  strike where the claim stood. The recommendation (D) and "C measured not held" are unchanged, as the brief decides.
* **Nothing else changed.** One file, four hunks, each in the brief's (1) or (2); no line doc touched.
* **Line-doc size step** on a scratch merge of `620796182` onto `claude/safari-bitmap-handoff` (`--no-ff`, no conflict):
  "line docs within 12 288 bytes"; `docs/lines/client.md` is 12 288 bytes, at the limit.

## Blocker

**B1. "the page's thread does nothing" (row C), "C spares the page's thread" (§4) and "all in the worker" (§5, new in
this fix) are refuted by the source at `d953bbedb`: WebKit posts every C frame to the page's thread.** *Theory.*
`PlaceholderRenderingContextSource::setPlaceholderBuffer`, after the clone and its sink that the cells cite, calls
`callOnMainThread` (`PlaceholderRenderingContext.cpp:69`); that task, on the page's thread, sinks the serialized clone
into an image buffer (`:74`; `RemoteSerializedImageBufferProxy::sinkIntoImageBuffer`, `RemoteImageBufferProxy.cpp:527–532`,
a move, no pixel copy read there) and calls `PlaceholderRenderingContext::setPlaceholderBuffer` (`:89`, `:134–147`: the
buffer kept, the canvas's size and origin set, `didDraw`). It copies to the layer again only when the worker's copy is
older (`:80–87`). No paint into the page's layer: the placeholder delegates display (`CanvasRenderingContext.cpp:104`).
So C, like D, costs a post and a handling of each frame on the page's thread; what C spares the page's thread is D's
paint (and the script's own message and put), not the post. §5's choice for the owner, "one message to the page and, on
its thread, one put and one paint per frame" against "more copies and a wait on the worker per frame", leaves C's own
post to the page out. Unchanged by it: the copy counts, the waiting call, the recommendation (D), C measured not held.
Not measured: what the task costs the page's thread in time.

## Minors

* m1. Row C cites `PlaceholderRenderingContext.cpp:93–103` for `setContentsToLayer`; it starts at `:94`. Wording only.

## Verdict

Not ready to merge. Every check of the brief holds but one: B1 appends SAFARI-PAINT-DOCUMENTED-WAYS-FIX-4 and its review.
