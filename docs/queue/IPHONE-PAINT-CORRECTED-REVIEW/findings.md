# IPHONE-PAINT-CORRECTED-REVIEW: findings

Blind review, 2026-12-27, of `claude/iphone-paint-corrected` `49077f100` (draft PR 1024 into `claude/app-docs-gather`
`863b412e6`, an ancestor: the merge has no conflicts). The reviewer wrote none of it.

## Checked

* **Pre-registered before counting** (*read*, git and the Actions API): §3 with its predictions is in `cc77029eb`
  (17:20 UTC); the counted runs 51983094253 (17:32, `d2dc587e8`), 51984312184 (17:42, `583a5a434`) and 51992983584
  (18:53, `3351618a1`) all descend from it; the predictions and refutations are unchanged from `cc77029eb` to the tip.
  The setup run 51981166691 (17:16) is named as setup. The rig changed between counted runs only for the two rig faults the page names.
* **Rows**: both runs' committed `rows.jsonl` and run 1's `toolchain.txt` are byte-equal to the workflow artifacts
  (`iphone-paint-ios`, 17928498608 and 17931456590); `table.py` on them reproduces both `table.txt` exactly: 36 of 36
  check visits exact with four read-backs worst |Δ| 0; cine 15,15,15 / 15,15,15 (run 1) and 13,15,15 / 15,15,15 (run 2);
  returns 0 of 6 (run 1, `?fill` refused) and 6 of 6 (run 2: jump to 56/56, five steps back, frame 28 after the return,
  each painted; the page's state carried across the return, received 7 then 8). No row has an error or the word "lost";
  check visits 50–165 s (run 1), as written. The return screenshot shows the series at 28/56.
* **Sources, each opened 2026-12-27**: webkit.org/blog/14445 (both sentences verbatim); MDN BCD (WebGL2 Safari 15;
  OffscreenCanvas, `transferControlToOffscreen`, `transferToImageBitmap`, its `bitmaprenderer` context 16.4; its
  `webgl2` context 17; `transferFromImageBitmap` 11.1; `safari_ios` and `webview_ios` "mirror"); WebKit `main`:
  `OffscreenCanvas::commitToPlaceholderCanvas` (commit, else `surfaceBufferToImageBuffer`), WebGL's `commitToPlaceholder`
  only under `USE(COORDINATED_GRAPHICS)` with "Only a dma-buf stays valid…", the FIXME and `buffer->flushDrawingContext()`,
  `transferToImageBuffer` with no flush, `defaultTimeoutDuration = 15_s` with no platform condition,
  `ImageBitmapRenderingContext::surfaceBufferToImageBuffer` returning its own buffer; App Store Review Guidelines 2.5.6
  verbatim; Apple's EU and Japan engine pages (the in-app browsing sentence verbatim, 90% WPT, 80% Test262, "distributed
  solely", fifteen (15) calendar days, iOS 17.4 and iOS 26.2); Android's WebView and GeckoView sentences verbatim; WebKit
  bugs 253431 (comment quoted verbatim), 249367 (RESOLVED CONFIGURATION CHANGED), 274300/274301, 290042 (RESOLVED FIXED,
  296714@main). The painter's calls at `4836f5ec9` (`view.js:53`, `paint-worker.js:205–236`, `R16UI`, `usampler2D`,
  the context's attributes) are as written.
* **The derivation**: the hand-off's `transferToImageBuffer` still copies WebGL's display buffer (`copyNativeImage`), so
  it does read from the GPU process; what it skips is `flushDrawingContext`, the call
  `where-safari-holds-the-asks.md` §15 measured the worker blocked in (`RemoteImageBuffer_FlushContextSync`). The page's
  words ("with no `flushDrawingContext`") are exact; its claim holds.
* **Old condition**: `git grep` over `docs/` for the condition's words finds no page in `docs/app/` still carrying it
  uncorrected; each carrier is corrected in place with a dated marker (README 45, 89–91; `decision.md`;
  `features-by-route.md` 35, 88; `page-kept-whole.md`; `app-on-computers.md`). The client's pages still ask "whether a
  real Apple GPU holds", which stays open and is not the app's condition.
* **Scope**: the diff touches only the brief's pages, the evidence and its rows, `lines/app.md`, the patch and a new
  workflow (push to its own branch only, `contents: read`, no secret, actions pinned by commit).
* **Gate** on the merge onto `claude/app-docs-gather` (scratch tree `9845dc304`): `--quick --parts lab,native` green
  ([`gate.log`](gate.log)); the product part stops at its prerequisite, the WASM client build, not made in this
  container; CI does not run on a PR into this branch. `docs/lines/app.md` 12 251 bytes, under 12 288.

## Blockers

None.

## Minors (no fix row: wording; for the row that gathers minors)

* **m1, a claim past its source.** §6 says "a real iPhone would not be spared by its better graphics chip", and the
  row's Result "a real GPU would not have spared today's paint". The source shows the call is *made* on every Apple
  device, not that it goes *unanswered* there; §2 itself says a real GPU's hold is "not decided by the source", and §15
  leaves the unanswered request's cause unread. Should read "nothing in the source spares it". The named condition (the
  hand-off) stands either way. `features-by-route.md` 88 ("would meet the same call") is worded right.
* **m2.** The three committed screenshots are 393×852 greyscale, reduced from the artifact's 1179×2556 RGBA; the page
  does not say so.
* **m3.** "the longest 4.5 s" for a return visit's step leaves out its first picture, 5.75 s (iOS 18.6, round 3); under
  the 10 s bound either way.
* **m4.** The page's sections run §1, §2, §3, §5, §6, §4.
* **m5.** `docs/lines/app.md` is 37 bytes under its limit: the next entry needs a trim.

ready to merge: claude/iphone-paint-corrected, 49077f100
