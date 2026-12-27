# SAFARI-PAINT-DOCUMENTED-WAYS-FIX-REVIEW: findings

Blind review of the fix of `docs/client/evidence/safari-paint-documented-ways.md`, `claude/safari-paint-documented-ways`
`709ab7bff..c1dc5f7c1` (PR 1023, draft into `claude/safari-bitmap-handoff`), 2026-12-27. A reading: nothing run on a
browser. The reviewer wrote none of the page, its review or its fix. Sources: WebKit's git (`github.com/WebKit/WebKit`,
the three Safari branches at depth 1 and `main` since 2026-10-18, blobless), bugs.webkit.org REST, Flutter's raw source at
`df2f99c3`. Not re-opened: Flutter #187660 (github.com refused this session); its quote matches the raw row
`docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS/libraries.md:263` verbatim.

## The brief's checks

* **The commit, re-read.** `3c5ef8070083d991e6ed9d233cedf8c525008534` (2026-10-21, bug 328269, 324364@main): every
  phrase §1.2 quotes is in its message verbatim; its ChangeLog lists `sendSync` among the methods moved to
  `StreamClientConnection::tryAcquire()`. Bug 328269 is *Layout and Rendering*, RESOLVED FIXED.
* **Its absence, re-read** (`Source/WebKit/Platform/IPC/StreamClientConnection.h`): `ls-remote` gives
  `safari-7625.2.8.18-branch` = `d953bbedb`, `safari-7626.1.17-branch` = `2c302603f`, `safari-7626.1.17.18-branch` =
  `617681eab`. At all three every send acquires with `m_buffer.tryAcquire(timeout)` and no `StreamClientConnection::tryAcquire`
  member exists (`sendSync` at `d953bbedb:325–355`, acquire `:345`; the two 7626 files identical; no `flushBatch()` before the
  wait). At `f86dfb23a` the member is at `:511–523` and flushes the batch before `m_buffer.tryAcquire(timeout)`. No
  `safari-7627*` branch and no 21627 tag is published, so "Technology Preview 27.0 … not shown" holds.
  Technology Preview 27.0 (21627.1.9.19.2) "no hold, 3 of 3" in every arm: `safari-hold-whose-fault.md:185–190` on
  `claude/safari-hold-whose-fault`, as cited.
* **The clone's flush, re-read at `d953bbedb`.** `PlaceholderRenderingContext.cpp:63` `imageBuffer.clone()`, `:66`
  `sinkIntoSerializedImageBuffer`; `ImageBuffer::clone` (`ImageBuffer.cpp:283–286`) is `copyImageBuffer(*this, …)`, which
  takes a new `Ref` so the source is never `hasOneRef()` and always draws it into a new buffer (`:245–265`): the clone is
  drawn, so `RemoteImageBufferProxy::sinkIntoSerializedImageBuffer` (`:495–499`) → `flushDrawingContext` (`:431–438`)
  takes its `consumeHasDrawn()` branch and `sendSync(FlushContextSync())`. `OffscreenCanvas::commitToPlaceholderCanvas`
  (`:398–409`) ends in `setPlaceholderBuffer` for every context; for `bitmaprenderer` its buffer is the context's own
  (`ImageBitmapRenderingContext.cpp:110–119`). Same at `f86dfb23a:161–164`. B2's correction is right.
* **Every changed claim corrected in place.** Yes: each is struck or marked *Corrected 2026-12-27* where it stood (§1.1,
  §1.2, §3 row C, §4 twice, §5 twice); nothing dropped silently. **Nothing else changed**: the diff touches only the page
  and `docs/lines/client.md` (one line); every hunk maps to B1, B2 or m1–m7.
* **New quotes opened**: 332916 (three phrases), 332832, 334338, 316650, 318845 ("Allow WebGL in Web Workers"), 330307,
  `985e93c78` (bug 335370, both phrases, from the commit), the five *Layout and Rendering* bugs (component and status),
  `skwasm_loader.js:20–40` at `df2f99c3`: all verbatim. The line-doc size step on a scratch merge onto
  `claude/safari-bitmap-handoff` (`4836f5ec9`, an ancestor): `docs/lines/client.md` 12 288 bytes, at the limit, passes.

## Blocker

**B1. §3 row C's cost, "one transfer, no copy (the bitmap takes the drawing buffer)", is refuted by the source the fix
itself reads, and §4 and §5 weigh C against D on it.** *Theory, read at `d953bbedb`*: (i)
`WebGLRenderingContextBase::transferToImageBuffer` (`:868–891`) creates a new buffer, takes
`copyNativeImageYFlipped(DisplayBuffer)` and paints it in (`paintToCanvas`): a copy, which §4 already states for D ("copies
the drawing buffer into a new image buffer in the GPU process") although C makes the same call; (ii) C's commit then
clones that buffer (above): a second full-frame copy, plus the synchronous flush, each frame. D's page canvas takes the
bitmap's buffer with no clone. So by the source C costs, per frame, a GPU-side copy and a waiting round trip on the
worker that D does not, against D's post and its put on the page's thread; §4 ("so the page's thread does nothing") and
§5 ("That avoids work on the page's thread") give only C's side. Row A's cost ("a new image buffer per frame") likewise
omits the clone (A, B and G are "as A"). Not measured: what either copy costs in time.

## Minors

* **m1.** §1.1 puts the quote "deadlocks when the main thread is waiting on the calling thread" on 332832 *and* 332839; it
  is in 332832 alone. 332839 is "Send GPU process releases and unresponsive reports from the calling thread".
* **m2.** Row names stay in `docs/` as ledger paths: line 6 (`docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS/`, kept) and line
  43 (`…/SAFARI-PAINT-DOCUMENTED-WAYS-REVIEW/`, added). `CLAUDE.md` §Names keeps row names out of `docs/`; m6 of the
  review counted the first.
* **m3.** §4 quotes #187660 as "impractical on Safari": a verbatim fragment of "impractical on Safari and Firefox", which
  §1.4 quotes whole. Holds; noted only.

## Verdict

Not ready to merge. B1 and B2 of the first review are closed as written and every other check of the brief holds; one
blocker (B1 above) appends SAFARI-PAINT-DOCUMENTED-WAYS-FIX-2 and its review.
