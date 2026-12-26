# OffscreenCanvas / worker WebGL / showing a worker's picture: what Apple, WebKit and MDN document

Fetched 2026-12-26 by a research session (reading only). Each quote below was copied from the source as fetched.
"Matches" counts lines that hit
`offscreen|transferControlToOffscreen|transferToImageBitmap|ImageBitmap|bitmaprenderer|requestAnimationFrame|context lost|GPU process|composit|WebGPU|worker|WebGL|canvas`
(case-insensitive). The count is broad. Only the lines that matter here are quoted.
Raw downloads are in `../dl/` (rn = release notes JSON and flattened .txt, wk = webkit.org, fo = forums, bcd, mdn, st).

**Headline.** No Apple, WebKit or MDN source opened here documents the symptom we see: a worker's
transferControlToOffscreen canvas stops updating on screen for about 15 s and its WebGL context is lost, in Safari 27.2.
The Safari 27.2 release notes have no Canvas or WebGL entry. The nearest documented items are these:
- 27.3 fixes a placeholder `<canvas>` with no pushed OffscreenCanvas frame.
- 18.0 fixes the placeholder losing its contents layer when switching off the tab, and placeholder rendering from nested workers.
- 17.1 fixes spurious "WebGL: context lost." errors after Safari is backgrounded, on iPadOS.
- 27.0 fixes WebGL context state not being reset on context loss.
- A WebKit bug, found by web search, was fixed in March 2026: transferToImageBitmap crashes after navigation when the WebGL context is lost.

---

## 1. Safari release notes, 16.4 to newest

Source list: the index JSON `https://developer.apple.com/tutorials/data/documentation/safari-release-notes.json` (200).
It lists 12 through 27.4. The newest entry is "Safari 27.4 Beta Release Notes". The index lists no other beta pages.
URL pattern: `https://developer.apple.com/tutorials/data/documentation/safari-release-notes/safari-<v>-release-notes.json`.
I also probed 26_7, 27_5 and 28, which do not exist: each returned 404.

| ver | fetched | HTTP | lines | matches | relevant quoted |
|---|---|---|---|---|---|
| 16.4 | yes | 200 | 414 | 31 | 3 |
| 16.5 | yes | 200 | 38 | 1 | 1 |
| 16.6 | yes | 200 | 12 | 1 | 0 |
| 17.0 | yes | 200 | 381 | 22 | 6 |
| 17.1 | yes | 200 | 37 | 2 | 2 |
| 17.2 | yes | 200 | 209 | 9 | 1 |
| 17.3 | yes | 200 | 10 | 0 | 0 |
| 17.4 | yes | 200 | 195 | 15 | 4 |
| 17.5 | yes | 200 | 31 | 1 | 0 |
| 17.6 | yes | 200 | 10 | 0 | 0 |
| 18.0 | yes | 200 | 289 | 22 | 6 |
| 18.0.1 | yes | 200 | 4 | 0 | 0 |
| 18.1 | yes | 200 | 23 | 0 | 0 |
| 18.2 | yes | 200 | 167 | 2 | 0 |
| 18.3 | yes | 200 | 26 | 0 | 0 |
| 18.4 | yes | 200 | 279 | 8 | 0 |
| 18.5 | yes | 200 | 8 | 3 | 1 |
| 18.6 | yes | 200 | 6 | 0 | 0 |
| 26.0 | yes | 200 | 252 | 13 | 3 |
| 26.1 | yes | 200 | 40 | 3 | 0 |
| 26.2 | yes | 200 | 226 | 6 | 0 |
| 26.3 | yes | 200 | 17 | 0 | 0 |
| 26.4 | yes | 200 | 239 | 6 | 2 |
| 26.5 | yes | 200 | 70 | 1 | 0 |
| 26.6 | yes | 200 | 11 | 3 | 0 |
| 27.0 | yes | 200 | 933 | 40 | 5 |
| 27.1 | yes | 200 | 7 | 0 | 0 |
| 27.2 | yes | 200 | 24 | 2 | 0 |
| 27.3 | yes | 200 | 641 | 64 | 5 |
| 27.4 beta | yes | 200 | 5 | 1 | 0 |

The flattener extracts paragraph text. Its coverage was checked by comparing raw-JSON "offscreen" counts with the text output. They are equal for every file.

### Quotes (section > line, verbatim; radar numbers kept)

**16.4**
- Web API > New Features: "Added support for 2D-only OffscreenCanvas."
- Web API > New Features: "Added support for loading scripts for nested workers."
- WebGL > New Features: "Added support for `display-p3` wide-gamut color space in WebGL canvas."

**16.5**
- Web API > Resolved Issues: "Fixed OffscreenCanvas WebGL to fire the context lost event."

**17.0**
- Web API > New Features: "Added support for 3D OffscreenCanvas WebGL support. (39882956)"
- WebGL > Resolved Issues: "Fixed firing the context lost event for OffscreenCanvas. (104198422)"
- WebGL > Resolved Issues: "Fixed OffscreenCanvas to work as a TexImageSource in WebGL. (106700463)"
- Web API > Resolved Issues: "Fixed Canvas context allocation failures due to exceeding the maximum canvas memory limit. (48609162)"
- Rendering > Resolved Issues: "Fixed canvas not showing the results of `CanvasRenderingContext2D.putImageData` until a forced re-render. (112901862)"
- Canvas > Resolved Issues: "Fixed `createImageBitmap` using `ImageData` to respect the premultiply flag. (89382358)"

**17.1**
- Web API > Resolved Issues: "Fixed `window.postMessage` with OffscreenCanvas with an isolated world message listener.  (112618195)"
- WebGL > Resolved Issues: "Fixed an issue which would cause unnecessary “WebGL: context lost.” errors after Safari has been moved to the background on iPadOS.  (115500744)"

**17.2**
- Web API > New Features: "Added support for `from-image` to ImageBitmapOptions.  (104398244)"

**17.4**
- WebGL > Resolved Issues: "Fixed WebGL OffscreenCanvas returning the previously created WebGL1 context when asking for WebGL2.  (119028794)"
- WebGL > Resolved Issues: "Fixed WebGL to be available in nested workers.  (120279728)"
- Web API > Resolved Issues: "Fixed changing HTMLCanvasElement width or height causing intermediate buffer allocations.  (122309325)"
- WebRTC > Resolved Issues: "Fixed a bug that prevented HTML canvas elements from always being marked dirty on initialization. This could cause some video effects to have choppy animations.  (121257960)"

**18.0**
- Canvas > Resolved Issues: "Fixed `drawImage(detachedOffscreenCanvas)` to throw an exception.  (120451062)"
- Canvas > Resolved Issues: "Fixed OffscreenCanvas failing to render to the placeholder with nested workers.  (126069375)"
- Canvas > Resolved Issues: "Fixed losing the contents layer of the placeholder canvas of OffscreenCanvas when switching off the tab.  (126070648)"
- Canvas > Resolved Issues: "Fixed a detached OffscreenCanvas to not transfer an ImageBuffer.  (129270155)"
- Canvas > Deprecations: "Removed support for OffscreenCanvasRenderingContext2D’s `commit()` method.  (126758254)"
- Canvas > New Features: "Added support for `willReadFrequently`.  (126739379)"

**18.5**
- Networking > Resolved Issues: "Fixed using WebSocket in a WebWorker causing the entire Worker to freeze.  (145149784)"

**26.0**
- WebGPU > New Features: "Added support for WebGPU.  (145801580)"
- Rendering > Resolved Issues: "Fixed an issue causing a `<canvas>` element to disappear for one frame if a view transition occurs. (149709642)"
- Web Inspector > New Features: "Added support for recording Workers in the Timelines tab. (151721737)"

**26.4**
- Web Inspector > New Features: "Added support for capturing `console.screenshot` images within a `Worker`, including handling of `ImageData`, `ImageBitmap`, `OffscreenCanvas`, various `CanvasRenderingContext` types, and valid base64 `data:` URLs. (98223234)"
- Web Inspector > New Features: "Added support for starting and stopping `<canvas>` recordings from the `console` within a `Worker` using `console.record()` and `console.recordEnd()`. (98223237)"

**27.0**
- WebGL > Resolved Issues: "Fixed some WebGL context state properties not being correctly reset on context loss. (176190808)"
- WebGL > Resolved Issues: "Fixed a regression where a WebGL canvas was filled with opaque content that hid stacked canvases beneath it. (175352260)"
- Canvas > Resolved Issues: "Fixed an issue where a 2D canvas element unnecessarily forced a compositing layer. (172864747)"
- Images > New Features: "Added support for applying HDR gain maps to images decoded into accelerated backing stores in the GPU process. (157871315)"
- Web API > Resolved Issues: "Fixed `requestAnimationFrame()` not providing sub-millisecond timestamp precision in cross-origin isolated contexts. (176967366)"

**27.2.** Overview: "Safari 27.2 is available for iOS 27.2, iPadOS 27.2, visionOS 27.2, macOS 27.2, macOS 26, and macOS Sequoia."
There is no Canvas, WebGL, OffscreenCanvas or worker entry. The only matches are a CSS item ("laid out offscreen", an anchor-positioned dialog) and
WebGPU > Resolved Issues: "Fixed a severe frame rate drop when calling `executeBundles()` with render bundles that contain `drawIndirect()` or `drawIndexedIndirect()`. (186099290)"

**27.3** (released, not beta)
- Canvas > Resolved Issues: "Fixed an issue where a placeholder `<canvas>` element with no pushed `OffscreenCanvas` frame would fail instead of returning a transparent black image. (186229685)"
- Canvas > Resolved Issues: "Fixed a WebGL regression with texture uploads that specify a format and type. (190047059)"
- WebGL > Resolved Issues: "Fixed an issue where WebGL contexts created with `premultipliedAlpha: false` were composited incorrectly. (53509398)"
- WebGL > Resolved Issues: "Fixed the orientation and improved the performance of WebGL canvas contents copied into an image, such as when drawing a WebGL canvas into a 2D canvas or an `ImageBitmap`. (184913852)"
- JavaScript > Resolved Issues: "Fixed `worker.terminate()` and page reloads not terminating a worker that is blocked in `Atomics.wait` or a WebAssembly `atomic.wait`. (147482360)"

**27.4 beta.** The only match is a canvas `measureText()` fix (193514185). It is not relevant.

**What the release notes do not mention.** No version names `transferToImageBitmap` or `bitmaprenderer`/`ImageBitmapRenderingContext`, or `requestAnimationFrame` in workers.
None names WebGPU in workers either.

### WebKit blog posts (webkit.org/blog), fetched 2026-12-26

Discovery: `https://webkit.org/?s=OffscreenCanvas` returned 3 pages (page 4 was 404). I also searched `?s=transferControlToOffscreen`, `?s=WebKit+features`, `?s=News+from+WWDC` and `?s=bitmaprenderer`.
The WP REST API returned 401 (`rest_login_required`).
Core matches count lines hitting `offscreen|transferToImageBitmap|bitmaprenderer|ImageBitmapRendering|requestAnimationFrame|context lost|GPU process`.

| post | HTTP | core matches |
|---|---|---|
| 13966 webkit-features-in-safari-16-4 | 200 | 3 |
| 14154 webkit-features-in-safari-16-5 | 200 | 1 |
| 14205 news-from-wwdc23-…-safari-17-beta | 200 | 5 |
| 14445 webkit-features-in-safari-17-0 | 200 | 8 |
| 14735 …-17-1 | 200 | 2 |
| 15063 …-17-4 | 200 | 1 |
| 15443 news-from-wwdc24-webkit-in-safari-18-beta | 200 | 6 |
| 15865 …-18-0 | 200 | 7 |
| 17330 …-18-6 | 200 | 0 |
| 16993 news-from-wwdc25-…-safari-26-beta | 200 | 2 (rAF in a code sample, scroll-driven fix) |
| 17333 …-26-0 | 200 | 2 (same) |
| 17541, 17640, 17798, 17938, 18178 (26.1, 26.2, 26.3, 26.5, 26.6) | 200 | 0 |
| 17862 …-26-4 | 200 | 1 |
| 17967 news-from-wwdc26-webkit-in-safari-27-beta | 200 | 0 |
| 18325 …-27-0 | 200 | 2 |
| 18486 …-27-1 | 200 | 0 |
| 18515 …-27-2 | 200 | 1 (CSS "offscreen" only) |
| 18661 …-27-3 | 200 | 2 |
| Safari Technology Preview (STP) release notes 113, 179, 185, 194, 197, 233, 253 | 200 | 1–3 each |
| 13706 interop-2023 | 200 | 4 |

Quotes:
- **16.4** (https://webkit.org/blog/13966/webkit-features-in-safari-16-4/): "Offscreen Canvas provides a canvas that can be rendered off screen, decoupling the DOM and the Canvas API so that the <canvas> element is no longer entirely dependent on the DOM. Rendering can now also be transferred to a worker context, allowing developers to run tasks in a separate thread and avoid heavy work on the main thread that can negatively impact the user experience. … In Safari 16.4 we’ve added Offscreen Canvas support for 2D operations. Support for 3D in Offscreen Canvas is in development."
- **17 beta** (14205): "Support for Offscreen Canvas 2D operations shipped in Safari 16.4. Now, Safari 17 adds support for 3D contexts in Offscreen Canvas."
- **17.0** (14445): "Support for Offscreen Canvas 2D operations shipped in Safari 16.4. Now, Safari 17.0 for macOS Sonoma, iPadOS 17 and iOS 17 adds support for WebGL in Offscreen Canvas, bringing these benefits to 3D."
  The beta post and this post both have a "GPU Process" section: "Last year brought GPU process support to WebKit on iOS, iPadOS and watchOS. This year we’re adding support on macOS Sonoma. The change moves all drawing (including the drawing of page content, 2D Canvas and WebGL rendering) so it occurs in the “GPU Process”. This new architecture allows WebKit to isolate powerful graphics hardware and driver access away from the WebContent process…"
- **18 beta / 18.0** (15443, 15865): the release-note lines above, plus this: "WebKit for Safari 18.0 adds support for the willReadFrequently context attribute … It forces the use of a software accelerated 2D or offscreen canvas, instead of hardware accelerated."
- **26.4** (17862): "You can now capture console.screenshot images within a Worker, supporting ImageData, ImageBitmap, OffscreenCanvas, and various canvas rendering contexts. Canvas recordings can also be started and stopped from the console within a Worker using console.record() and console.recordEnd()."
- **27.3** (18661): "Fixed an issue where a placeholder <canvas> element with no pushed OffscreenCanvas frame would fail instead of returning a transparent black image. (186229685)"
  STP 253 (18357) has the same line with a commit: "(320202@main) (186229685)".
- **STP 113** (11294): "Implemented Canvas.transferControlToOffscreen and OffscreenCanvasRenderingContext2D.commit (r265543)"
- **STP 185** (14885): "Expanded OffscreenCanvas support for bitmaprenderer, webgl, and webgl2. (271300@main) (109594232)"
- **STP 197** (15687): "Fixed OffscreenCanvas.transferToImageBuffer() to clear the WebGL drawing buffer. (279434@main) (126738038)" ("ImageBuffer" is the text as published.)
- **Interop 2023** (13706): "Rendering can also be run inside a worker context … This Focus Area also includes requestAnimationFrame() in web workers which can be used alongside OffscreenCanvas to perform other rendering and animation related tasks off the main thread."

No blog post opened here explains how to show a worker's canvas beyond "transferred to a worker context". None mentions `transferToImageBitmap` plus `bitmaprenderer` as a way to show it either.

---

## 2. Apple developer documentation and Developer Forums

| where | words | result | opened | dropped |
|---|---|---|---|---|
| developer.apple.com/forums/search?q= (curl) | OffscreenCanvas; transferControlToOffscreen; "OffscreenCanvas webgl"; "webgl context lost safari"; "webgl worker safari" | 200, but a "Security Verification" bot page, the same bytes for every query | – | the search is unusable from curl |
| forum tag listings, crawled with curl | tags webkit (60 pages), safari-and-web (30), safari (first 40 pages only), webgpu (0 listed) | 2002 unique thread titles; grepped for offscreen, webgl, worker+canvas/gl, "context lost", canvas+blank/freeze | see below | the safari tag is crawled only to page 40 |
| title hits | as above | 704724, 736776, 737042, 727443, 738744, 855632, 822200, 766259, 689071, 778735, 741327, 743454; also 861045 (canvas/compositing) | 704724, 737042, 855632, 861045 (WebFetch) | 736776 and 727443 returned HTTP 429 (rate limit) and were not opened; the rest are off-topic by title (crashes, leaks, iOS 15 era) |
| thread pages via curl | – | all were the "Security Verification" page | – | – |
| WebSearch `site:developer.apple.com/forums OffscreenCanvas` | – | 704724, 736776, 727443 and 90732, plus WebKit bugs | covered above | 90732 (WKWebView offscreen rendering) is off-topic |
| WebSearch `site:developer.apple.com/forums transferControlToOffscreen worker WebGL Safari` | – | the same threads plus WebKit bugs 183720, 274300/274301, 266825, 253431 | – | lists.webkit.org returned 403; the bugs are out of scope |
| WebSearch `site:developer.apple.com OffscreenCanvas WebGL worker Safari documentation` | – | no developer.apple.com documentation page; only opensource.apple.com IDL listings | – | – |
| developer.apple.com/search/?q=OffscreenCanvas | – | 200, a JS-rendered shell | – | – |
| WebSearch "Safari 27.2 OffscreenCanvas WebGL worker context lost freeze" | – | no Safari 27.2 report; WebKit bug 309828 | 309828 (WebFetch) | – |

**Apple developer documentation.** No developer.apple.com documentation page on OffscreenCanvas, worker WebGL or showing a worker's canvas was found.
The release notes in §1 are the only Apple documentation that names OffscreenCanvas.

**Threads opened:**
- **704724 "OffscreenCanvas in Safari Technology Preview"** (Apr '22 – Jul '23): users only, no Apple reply.
  OP: "According to the release notes of STP, OffscreenCanvas has been implemented for a while. However, when I run JavaScript code, it fails because OffscreenCanvas is not a recognized command."
  Last reply (renancoelho, Jul '23): "I just create an application that uses OffscreenCanvas and could see that Safari on macOS and iOS is not working as expected."
- **737042 ""WebGL: context lost." error when backgrounding Safari on iPadOS 17 Developer Beta 8"** (Sep '23 – Jan '24): no Apple reply, and no OffscreenCanvas or worker.
  OP (MarxentQA1): "backgrounding the Safari app, then making it active again in the foreground will cause the WebGL canvas to lose context … Once affected, any tab in Safari or Google Chrome will have unresponsive canvas elements."
  heroickzero: "Refreshing web page does NOT help. Killing Safari and restarting fixes it."
  kmaxaurora cites the 17.1 fix (115500744). TravisChen: "Can we get confirmation from Apple that this fix only applies to iPad? We see this issue on iPhone".
  headprocess (Jan '24): "the issue can be triggered by the usage of the `flat` qualifier", citing https://bugs.webkit.org/show_bug.cgi?id=268071.
  sedghi links OHIF Viewers issues 3661 and 3693. OHIF is a medical-imaging viewer.
  Other bugs cited: https://bugs.webkit.org/show_bug.cgi?id=262628.
- **855632 "WebGL linkProgram fails for every program in a Mac Catalyst WKWebView on macOS 27.3 beta"** (Nov '26). This is a GPU-process regression in the macOS 27.3 beta, for Catalyst and iPad-on-Mac WKWebViews only. The OP says "The same page also draws in Safari 27.3".
  The GPU process log: "(Metal) Metal Compiling Shader / (Metal) Compiler failed to build request".
  DTS Engineer (accepted answer): "Both reports are open and under investigation. … I can't comment on future releases, and I don't have a workaround to suggest for iPad apps running on a Mac."
  It does not involve OffscreenCanvas or workers.
- **861045 "iOS 27.3 Beta – Intermittent White Rectangular Overlay Rendering Issue"** (Nov–Dec '26). Frameworks Engineer: "I was not able to reproduce with some brief testing, and am not aware of other reports of this issue."
  OP update (Dec 17, 2026): "caused by repaint operations being incorrectly restricted to the visible region of composited scroll containers", citing WebKit PR 85067.
  It does not involve canvas or WebGL.

**No forum thread opened here reports a worker OffscreenCanvas whose picture freezes on screen or whose context is lost in Safari 27.x.**

**WebKit bug found by search (outside §§1–4, opened):** https://bugs.webkit.org/show_bug.cgi?id=309828
"OffscreenCanvas.transferToImageBitmap() crashes after navigation when WebGL context is lost". RESOLVED FIXED. Reported 2026-03-12 by Ruthvik Konda. rdar://171699663, PR https://github.com/WebKit/WebKit/pull/60499, "landed as 309187@main (62d001fb2754)".
The bug has no body beyond its title. These search hits were not opened: WebKit bugs 274300/274301 (lists.webkit.org returned 403), 290623, 282073 and 183720.

---

## 3. WebKit docs: feature status and features.json

| where | result |
|---|---|
| https://webkit.org/status/ | 200. "The WebKit Feature status page has been retired. … Please see MDN or Can I Use? for updated support data." |
| https://raw.githubusercontent.com/WebKit/WebKit/main/Source/WebCore/features.json | 200, 74 KB, still in the tree |
| …/Source/JavaScriptCore/features.json | 200, no relevant entries |
| https://webkit.org/standards-positions/ | 200, 0 matches in the HTML shell |
| gh api for the last commit of features.json | 403, repository not enabled for this session. The file's age was not established. |

The features.json entries are stale. They still say "In Development" for features that shipped in 16.4 and 17:
- "Offscreen Canvas": `"status": "In Development"`, webkit-url bug 183720.
  "comment": "OffscreenCanvas objects are used to create rendering contexts, much like an HTMLCanvasElement, but with no connection to the DOM. This makes it possible to use canvas rendering contexts in workers."
- "ImageBitmap": `"status": "In Development"`, bug 182424. "An interface for drawing bitmap images to a &lt;canvas&gt; without undue latency."
- "WebGPU": `"status": "In Development"`. "WebGL 1" and "WebGL 2": `"Supported"`.

On how to show a worker's canvas, WebKit docs say only "Rendering can now also be transferred to a worker context" (16.4 post, §1).
They say nothing on placeholder versus bitmaprenderer.

---

## 4. MDN

### browser-compat-data (raw JSON from mdn/browser-compat-data main, fetched 2026-12-26)
In every entry below, safari_ios is `"mirror"` of safari unless stated otherwise.

| key | safari |
|---|---|
| api.OffscreenCanvas | `{"version_added": "16.4"}` |
| OffscreenCanvas.getContext.2d_context | "16.4" |
| OffscreenCanvas.getContext.bitmaprenderer_context | "16.4" |
| OffscreenCanvas.getContext.webgl_context | "17" |
| OffscreenCanvas.getContext.webgl2_context | "17" |
| OffscreenCanvas.getContext.webgpu_context | "26" |
| OffscreenCanvas.transferToImageBitmap | "16.4" |
| OffscreenCanvas.convertToBlob | "16.4" (option_type_parameter_webp: false) |
| OffscreenCanvas.contextlost_event / contextrestored_event | `{"version_added": false}` (these are 2D-context events) |
| HTMLCanvasElement.transferControlToOffscreen | "16.4" |
| HTMLCanvasElement.webglcontextlost_event / webglcontextrestored_event | "5.1" |
| HTMLCanvasElement.contextlost_event / contextrestored_event | false |
| HTMLCanvasElement.getContext.webgl2_context | "15" (desynchronized option: false) |
| DedicatedWorkerGlobalScope.requestAnimationFrame / cancelAnimationFrame | "16.4" (chrome 69, with the note "Not supported in nested Web Workers. See [bug 41483010](https://crbug.com/41483010)."; firefox 99) |
| ImageBitmapRenderingContext, .canvas, .transferFromImageBitmap | "11.1" |
| ImageBitmap, .close, .width, .height | "15" |
| WebGL2RenderingContext | "15" |
| WebGLRenderingContext | "5.1" (safari_ios "8") |
| WebGLRenderingContext.worker_support ("Available in workers") | `{"version_added": false}`; chrome is also false, firefox "105". This contradicts the OffscreenCanvas webgl_context entry. It is data as published. |

**Notes and partial_implementation for Safari.** None exist in these files except one: OffscreenCanvasRenderingContext2D.font says
`{"version_added": "16.4", "version_removed": "18.4", "partial_implementation": true, "notes": "The `font-weight` can be set, but is not reflected back (see [bug 284115](https://webkit.org/b/284115))."}`.
There are no Safari notes on OffscreenCanvas WebGL, the placeholder or rAF.

### MDN page text (raw source from mdn/content main, files/en-us/web/api/…/index.md)

**offscreencanvas/index.md.** It gives two ways to show the picture.
- "### Synchronous display of frames produced by an `OffscreenCanvas`": "Once a new frame has finished rendering in this context, the transferToImageBitmap() method can be called to save the most recent rendered image. This method returns an ImageBitmap object, which can be used in a variety of Web APIs and also in a second canvas without creating a transfer copy. To display the `ImageBitmap`, you can use an ImageBitmapRenderingContext context, which can be created by calling `canvas.getContext("bitmaprenderer")` on a (visible) canvas element. This context only provides functionality to replace the canvas's contents with the given `ImageBitmap`. A call to ImageBitmapRenderingContext.transferFromImageBitmap() with the previously rendered and saved `ImageBitmap` from the OffscreenCanvas, will display the `ImageBitmap` on the canvas and transfer its ownership to the canvas. A single `OffscreenCanvas` may transfer frames into an arbitrary number of other `ImageBitmapRenderingContext` objects."
- "### Asynchronous display of frames produced by an `OffscreenCanvas`": "Another way to use the `OffscreenCanvas` API, is to call transferControlToOffscreen() on a <canvas> element, either on a worker or the main thread, which will return an `OffscreenCanvas` object from an HTMLCanvasElement object from the main thread. Calling getContext() will then obtain a rendering context from that `OffscreenCanvas`." … "It's also possible to use requestAnimationFrame() in workers".
- Events: "`contextlost` – Fired if the browser detects that an OffscreenCanvasRenderingContext2D context is lost."

**offscreencanvas/transfertoimagebitmap/index.md**
- "creates an ImageBitmap object from the most recently rendered image of the `OffscreenCanvas`. The image in the `OffscreenCanvas` is replaced with a new blank image for subsequent rendering."
- "If you only need to copy the current `OffscreenCanvas` content into another canvas, use that canvas context's CanvasRenderingContext2D.drawImage() method with the `OffscreenCanvas` as input."
- Exceptions: "InvalidStateError … Throws if: the canvas has transferred to another context scope, such as a worker; the canvas context mode has not been set by calling OffscreenCanvas.getContext()."
- "it is important to ensure that the `ImageBitmap` is either _consumed_ or _closed_. … passing this `ImageBitmap` to ImageBitmapRenderingContext.transferFromImageBitmap() _consumes_ the `ImageBitmap` object … Don't simply drop the JavaScript reference to the `ImageBitmap`; doing so will keep its graphics resource alive until the next time the garbage collector runs."

**htmlcanvaselement/transfercontroltooffscreen/index.md**
- "transfers control to an OffscreenCanvas object, either on the main thread or on a worker."
- InvalidStateError if "the canvas has been set a context mode by calling HTMLCanvasElement.getContext()" or "the canvas has already transferred its control to offscreen."

**imagebitmaprenderingcontext/transferfromimagebitmap/index.md**
- "displays the given ImageBitmap in the canvas associated with this rendering context. The ownership of the `ImageBitmap` is transferred to the canvas as well."
- On the `bitmap` parameter: "If the value is `null`, the canvas is reset to blank."

**dedicatedworkerglobalscope/requestanimationframe/index.md**
- "`requestAnimationFrame()` calls are paused in most browsers when running in background tabs or hidden <iframe>s".
- "Calling the `requestAnimationFrame()` method requires the current worker to have an associated owner window. That means that the current worker must be created by window or by a dedicated worker that also has an associated owner window."
- Exceptions: "`NotSupportedError` … Thrown if the method is not supported by the current worker."

**offscreencanvas/contextlost_event/index.md**
- "fired if the browser detects that the OffscreenCanvasRenderingContext2D context is lost. Contexts can be lost for several reasons, such as an associated GPU driver crashes, or the application runs out of memory, and so on. By default the user agent will attempt to restore the context and then fire the `contextrestored` event."
  For WebGL on an OffscreenCanvas, `webglcontextlost` is the relevant event. Its OffscreenCanvas BCD row was not looked up; Safari release notes 16.5 and 17.0 say it fires.
