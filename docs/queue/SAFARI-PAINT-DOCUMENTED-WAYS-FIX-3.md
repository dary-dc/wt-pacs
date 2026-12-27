state: done
started: 2026-12-27 02:36 UTC
heartbeat: 2026-12-27 02:38 UTC
by: zVzzrpSY
outputs: claude/safari-paint-documented-ways, 620796182, PR 1023

## Resume

2026-12-27 02:38 UTC: page fixed 620796182 (§3 A/C/D, §4, §5); next: line doc date, size step on scratch merge onto claude/safari-bitmap-handoff, done
2026-12-27 02:36 UTC: claimed. Next: the brief.

## Result

Done 12-27. B1 of the FIX-2 review closed in place on `claude/safari-paint-documented-ways` `620796182` (PR 1023, draft into `claude/safari-bitmap-handoff`), reading only, nothing run.
§3 now lists each frame's work by WebKit's source at `d953bbedb` (*theory*), not a count:
- C: WebGL's copy into a new buffer; the layer copy (a clone, then either a flush that waits plus a mapped copy, or a copy message, by `canMapBackingStore()`, not determined); the clone for the page and its flush that waits. All on the worker.
- A: gains the layer copy. B and G stay "as A".
- D: WebGL's copy; a post; on the page's thread a put (no copy) and a paint into the page's layer (`drawImageBuffer`, since a `bitmaprenderer` context does not delegate display), with no flush that waits.
§4 (C and D paragraphs) and §5 now weigh both sides. C spares the page's thread but makes more copies than D and at least one waiting call per frame. D costs a post, a put and a paint on the page's thread. Time is not measured. The recommendation (D) and "C measured not held" are unchanged.
Checks: every new cited line re-opened at `d953bbedb` (`PlaceholderRenderingContext.cpp:53–59, 93–103`, `ca/cocoa/GraphicsLayerAsyncContentsDisplayDelegateCocoa.mm:47–49`, `GraphicsLayerCA.cpp:5357–5364`, `RemoteImageBufferProxy.cpp:275–292, 308–311`, `CanvasRenderingContext.cpp:99–105`, `CanvasRenderingContext.h:75–77`, `HTMLCanvasElement.cpp:615–649`). The line-doc size step passed on a scratch merge onto `claude/safari-bitmap-handoff`. `docs/lines/client.md` is untouched: it sits at 12 288 bytes and its entry is already dated 12-27. The gate was not run (docs only), and CI on PR 1023 was not read.
For the owner: showing the picture from the worker (PR 796) keeps the page free, but WebKit then copies each frame three or four times and waits on its graphics process at least once per frame. MDN's way copies it twice and never waits, but it does its put and paint on the page. Which is faster is not measured. Its review is next.
