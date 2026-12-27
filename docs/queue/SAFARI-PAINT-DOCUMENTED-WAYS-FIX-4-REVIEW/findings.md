# SAFARI-PAINT-DOCUMENTED-WAYS-FIX-4-REVIEW: findings

Blind review of the fourth fix of `docs/client/evidence/safari-paint-documented-ways.md`, `claude/safari-paint-documented-ways`
`620796182..dbb733b03` (PR 1023, draft into `claude/safari-bitmap-handoff`), 2026-12-27. A reading: nothing run on a
browser. The reviewer wrote none of the page, its reviews or its fixes. Source: WebKit's git (`github.com/WebKit/WebKit`,
`d953bbedb514f5e274f9fa2465a8bc75391e891a`, depth 1, blobless, files read by `git show`). Every source line below is
*theory* (read, not run).

## The brief's checks

* **The new cited lines, re-read at `d953bbedb`.**
  `html/canvas/PlaceholderRenderingContext.cpp:69` `callOnMainThread(...)` takes the serialized clone to the page's thread;
  `:74` `SerializedImageBuffer::sinkIntoImageBuffer(...)` there; `:80–87` `tryCopyToLayer` again only when
  `source->m_delegate && source->m_delegateBufferVersion < bufferVersion`; `:89` `placeholder->setPlaceholderBuffer(...)`;
  `:134–147` keeps the buffer, sets the canvas's size and origin, calls `didDraw`; `:94–103` `setContentsToLayer` (m1 of the
  last review, closed). `WebProcess/GPU/graphics/RemoteImageBufferProxy.cpp:527–532`
  `RemoteSerializedImageBufferProxy::sinkIntoImageBuffer` calls `RemoteRenderingBackendProxy::moveToImageBuffer`
  (`RemoteRenderingBackendProxy.cpp:332–340`: a new proxy and one `send` of `MoveToImageBuffer`, not a `sendSync`): a move,
  no pixel copy and no waiting call on the page's thread, as the page says. The page-thread task of `setPlaceholderBuffer`
  paints nothing: `HTMLCanvasElement::didDraw` (`HTMLCanvasElement.cpp:576–587`) takes `contentChanged(CanvasPixels)` when
  `usesContentsAsLayerContents()`, a repaint only otherwise, which the cell's "once the placeholder is composited" already
  bounds. `html/canvas/CanvasRenderingContext.cpp:104` is `#endif`; `isPlaceholder() || isGPUBased()` is `:105` (m1).
* **Every changed claim corrected in place.** Row C of §3 strikes "the page's thread does nothing" and adds a dated (4);
  §4's PR 796 paragraph strikes the same words and adds a dated line; §4's saving sentence names D's paint and the
  script's message and put, "not a post", dated; §5 says "spares the page's thread the paint, but not a message" and adds
  WebKit's own message to C's cost. B1 of the last review is closed in each of the three places it named.
* **Nothing else changed.** One file, five hunks, each in the brief's (1)–(3); the copy counts, the waiting call, the
  recommendation (D) and "C measured not held" stand as decided; no line doc touched.
* **Line-doc size step** on a scratch `--no-ff` merge of `dbb733b03` onto `claude/safari-bitmap-handoff` (no conflict):
  "line docs within 12 288 bytes"; `docs/lines/client.md` is 12 288 bytes, at the limit.
* **CI**: none ran on `dbb733b03` (PR 1023's base is not `claude/release-v0`); docs only, the gate not run here.

## Blockers

None.

## Minors (for the gathering row; wording only)

* m1. Row C's (4) cites `CanvasRenderingContext.cpp:104` for "the placeholder delegates display"; the line is `:105`
  (`:99–106` the function, as row D's cell cites `:99–105`).
* m2. §4's "more copies than D, all on the worker" leaves out (4)'s second `tryCopyToLayer` on the page's thread
  (`PlaceholderRenderingContext.cpp:80–87`), which runs only when the layer's copy is older than the frame, that is when
  the worker had no delegate at its commit. Row C says it; §4 could say "all but one conditional copy". The counts and
  the verdict do not move.

## Verdict

No blocker. ready to merge: claude/safari-paint-documented-ways, dbb733b03

In plain words: the last fix had to stop saying that PR 796's way leaves the page's own thread idle, and it now does, in all
three places. WebKit's code confirms what it says now: each frame is still handed to the page's thread and set on the
canvas there, without a paint and without waiting on the graphics process. Two small wording slips remain (a line number
off by one, and one copy that only happens in an edge case left out of a summary sentence); neither changes the comparison
or the recommendation.
