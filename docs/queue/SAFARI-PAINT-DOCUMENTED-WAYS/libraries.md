# Public libraries and a worker's WebGL in Safari — survey, 2026-12-26

Method. Issue/PR search: `gh api -X GET search/issues -f q='<words> repo:<o>/<r> is:issue|is:pull-request'`, 7 s apart,
first 15 hits listed. Bodies read through the search API (the session's `repos/.../issues/N` endpoint answers 403,
github.com HTML 403). Source: `git clone --depth 1 --filter=blob:none --sparse` of the source dirs named per section,
grepped for `OffscreenCanvas|transferControlToOffscreen|transferToImageBitmap|bitmaprenderer|ImageBitmapRenderingContext|Safari|WebKit`.
No code from the clones was run. Raw logs: `search_raw.txt`, `search_extra.txt`, `bodies_raw.txt` in this folder.
"Opened" = body read. Titles of hits not opened are in `search_raw.txt`.

HEAD SHAs (`git ls-remote ... HEAD`, 2026-12-26):

| repo | SHA |
|---|---|
| mrdoob/three.js | 66e8c9b1d96946332886b8d14f13aff911b8efc1 |
| BabylonJS/Babylon.js | 9c68cdcf90a541f075568239a559a309b9b48d01 |
| BabylonJS/Documentation | 8affa5782be6fcdbc1bbf228836464be7d8eb8cd |
| pixijs/pixijs | faa85b9db4656c4cfcca7ad21a2d0049b18ff85b |
| visgl/deck.gl | 8fed84c9edab43cef93b554ab8b1456427bd8fdb |
| visgl/luma.gl | f0cd63ef51c7901f0d0c8679968812e5fb540552 |
| maplibre/maplibre-gl-js | fe29ee326abaaf9259541edead1eaacfd329a728 |
| CesiumGS/cesium | 27d026f47c8bc4460997d586f0ae28fae9da301a |
| cornerstonejs/cornerstone3D | 48fccf0f4e9d234bc4791e904634187f6d8795b3 |
| flutter/flutter | df2f99c347cf048153998a8066f9884c18d8ab36 |

---

## three.js

### Searches
| query (+ `repo:mrdoob/three.js`) | type | total | opened | dropped, why |
|---|---|---|---|---|
| OffscreenCanvas Safari | issue | 11 | #25741 | rest: GLTF loader/exporter in worker, CI WebGPU, iOS UIWebView 2d (2019), texture/colour bugs — not worker WebGL in Safari |
| OffscreenCanvas Safari | PR | 2 | #27283 | #18766 GLTFLoader in worker |
| transferControlToOffscreen | issue | 2 | #31826 | #28950 WebGPU NodeCache |
| transferControlToOffscreen | PR | 0 | – | – |
| offscreen worker Safari | issue | 1 | – | #18234 TaskManager proposal |
| offscreen worker Safari | PR | 0 | – | – |
| context lost Safari worker | issue | 5 | – | WebGPU compile, CI, sRGB perf, M1 points, DRACO on iOS — none worker WebGL |
| context lost Safari worker | PR | 1 | – | #24466 async readback WIP |
| transferToImageBitmap Safari (extra) | issue | 0 | – | – |
| OffscreenCanvas freeze (extra) | issue | 1 | – | #21088 scrolling jank |

### Reports found
- #27283 "Examples: OffscreenCanvas fix safari without WebGL context support", PR, closed 2023-11-30: "Safari < 17 [doesn't support WebGL context]". (A version gate, not a hold.)
- #31826 "WebWoker stop the render loop when use transferControlToOffscreen in CanvasTexture", closed 2025-09-05: "the render loop will stop" — Browser: "Chrome", OS: "Windows". Not Safari.
- #25741 "WebGL issues after iOS 16.4 update.", closed 2023-03-31: main-thread particle demos on iOS; not worker.
- No report of Safari holding, freezing, going blank or losing context with worker WebGL: not found.

### What its source does in Safari (66e8c9b1)
Sparse dirs: `src`, `examples/jsm`, plus the example/manual files named.
- The renderer takes any canvas; core `src/` has no `transferControlToOffscreen`, `transferToImageBitmap` or `bitmaprenderer`. OffscreenCanvas in core is only for 2d texture scratch canvases, `src/renderers/webgl/WebGLTextures.js:30`:
  `useOffscreenCanvas = typeof OffscreenCanvas !== 'undefined' && ( new OffscreenCanvas( 1, 1 ).getContext( '2d' ) ) !== null;`
- The worker demo gates Safari by version only, `examples/webgl_worker_offscreencanvas.html:98-108`:
  ```
  const isSafari = /^((?!chrome|android).)*safari/i.test( navigator.userAgent );
  let supportOffScreenWebGL = 'transferControlToOffscreen' in canvas2;
  // If it's Safari, then check the version because Safari < 17 doesn't support OffscreenCanvas with a WebGL context.
  ...
  supportOffScreenWebGL = safariVersion >= 17;
  ```
  then `canvas2.transferControlToOffscreen()` and a module Worker. The worker paints every frame, `examples/jsm/offscreen/scene.js:62-64`: `if ( self.requestAnimationFrame ) { self.requestAnimationFrame( animate );`.

Summary: worker WebGL only in an example, via `transferControlToOffscreen`, enabled for Safari >= 17, rAF-driven; nothing else Safari-specific.

---

## Babylon.js (+ BabylonJS/Documentation)

### Searches
| query | repo | type | total | opened | dropped, why |
|---|---|---|---|---|---|
| OffscreenCanvas Safari | Babylon.js | issue | 1 | #5811 | – |
| OffscreenCanvas Safari | Babylon.js | PR | 2 | – | #13803 DumpTools offscreen canvas, #11109 ImageBitmap inversion |
| transferControlToOffscreen | Babylon.js | issue | 1 | (#5811) | – |
| transferControlToOffscreen | Babylon.js | PR | 0 | – | – |
| offscreen worker Safari | Babylon.js | issue | 1 | (#5811) | – |
| offscreen worker Safari | Babylon.js | PR | 1 | – | #13803 as above |
| context lost Safari worker | Babylon.js | issue | 0 | – | – |
| context lost Safari worker | Babylon.js | PR | 1 | – | #17216 Playground editor |
| all four word sets | Documentation | issue, PR | 0 each (8 searches) | – | – |
| transferToImageBitmap Safari (extra) | Babylon.js | issue | 0 | – | – |
| OffscreenCanvas worker safari (extra) | Babylon.js | issue | 1 | (#5811) | – |
| offscreencanvas (extra) | Babylon.js | issue | 4 | – | #13458 camera controls in worker, #11059 textures inverted, #3611 evaluate (2018) |

### Reports found
- #5811 "Web workers / Offscreen canvas / async APIs", closed 2019-10-03: a feature request ("enable render in a web worker & sync the data back"); no Safari report.
- Safari holding/freezing/blank/context loss with worker WebGL: not found.

### What its source does in Safari (9c68cdcf; docs 8affa578)
Sparse dir: `packages/dev/core/src`; docs `content`.
- Engine accepts an OffscreenCanvas, `Engines/thinEngine.pure.ts:316`: `canvasOrContext: Nullable<HTMLCanvasElement | OffscreenCanvas | WebGLRenderingContext | WebGL2RenderingContext>,`
- Docs `content/features/featuresDeepDive/scene/offscreenCanvas.md:21,29,82-83`: "Starting with Babylon.js v4.1, you can create an engine inside a worker by initializing it with an offscreen canvas." / `var offscreen = canvas.transferControlToOffscreen();` / "Note that this feature is new and not yet compatible with every device or browser. You can check current support of offscreen canvas here: https://caniuse.com/#feat=offscreencanvas". Feature check at line 88: `if ("OffscreenCanvas" in window && "transferControlToOffscreen" in canvas) {` — no Safari test.
- Safari flags exist but none touches the worker path: `Engines/abstractEngine.pure.ts:2563` `this._badDesktopOS = /^((?!chrome|android).)*safari/i.test(navigator.userAgent);`, used at `Engines/thinEngine.pure.ts:422-423` `if (this._badDesktopOS) { options.xrCompatible = false; }`; and an antialias workaround keyed on Safari 15.4 (`thinEngine.pure.ts:144-147`).
- No `transferToImageBitmap`/`bitmaprenderer` use in `src` outside type declarations (`LibDeclarations/offscreenCanvas.d.ts`). `Misc/dumpTools.pure.ts:36`: "If https://github.com/whatwg/html/issues/10142 is resolved, we can migrate to just BitmapRenderer". (Docs `whats-new.md:2499` lists "DumpTools: Add bitmaprenderer fallback when ThinEngine is unavailable" (#17015); no `bitmaprenderer` call is in today's `src`.)

Summary: supports a transferred OffscreenCanvas in a worker (user's choice), no Safari special-case for it, no bitmaprenderer path.

---

## PixiJS

### Searches
| query (+ `repo:pixijs/pixijs`) | type | total | opened | dropped, why |
|---|---|---|---|---|
| OffscreenCanvas Safari | issue | 6 | – | #12505 Firefox text, #10849 alpha WebKit+Blink, #10951 DynamicBitmap destroy, #8316 text alignment, #7009 5.4 rc, #6001 Chrome font crash |
| OffscreenCanvas Safari | PR | 2 | – | #8700 willReadFrequently, #5938 TextMetrics |
| transferControlToOffscreen | issue | 6 | #11508, #9421 | #11450 click in worker, #10993 autoDensity, #10722 smartlook flicker, #4538 experimental (2017) |
| transferControlToOffscreen | PR | 1 | – | #8904 XML fonts in worker |
| offscreen worker Safari | issue | 1 | – | #10951 as above |
| offscreen worker Safari | PR | 0 | – | – |
| context lost Safari worker | issue, PR | 0, 0 | – | – |
| transferToImageBitmap Safari (extra) | issue | 0 | – | – |

### Reports found
- #11508 "Bug: renderer.resize(width, height) not working in big size in Offscreen canvas", open, 2025-07-01: "when the resize value exceeds (6800, 4400)(close to this value), the view will not update." Browser not stated in the part read.
- #9421 (closed 2025-07-17): `document` accessed in worker; "Chrome 112".
- Safari holding/freezing/context loss with worker WebGL: not found.

### What its source does in Safari (faa85b9d)
Sparse dir: `src`.
- A worker bundle swaps the DOM adapter, `src/bundle.webworker.ts:26` `DOMAdapter.set(WebWorkerAdapter);`; `src/environment-webworker/WebWorkerAdapter.ts:22` `createCanvas: (width?: number, height?: number) => new OffscreenCanvas(width ?? 0, height ?? 0),`. No Safari check on this path.
- No `transferControlToOffscreen`, `transferToImageBitmap` or `getContext('bitmaprenderer')` call in `src` (only the `ICanvas.ts` type).
- Safari checks exist elsewhere: video upload `src/rendering/renderers/gl/texture/uploaders/glUploadVideoResource.ts:17` `defaultForceAllocation ??= isSafari();`; and a WebGPU (not WebGL) device-loss gate by Safari version, `src/rendering/renderers/gpu/GpuDeviceSystem.ts:140-145`: "Safari 27.1+ loses the device when a command buffer is submitted while another holds an unsubmitted pass on a transient (memoryless) texture ... https://github.com/pixijs/pixijs/issues/12344" → `&& !isWebKit({ from: '27.1', before: '28' }),`.

Summary: worker rendering on an OffscreenCanvas supported with no Safari special-case; its only Safari 27.x gate is WebGPU, not WebGL.

---

## deck.gl and luma.gl

### Searches
| query | repo | type | total | opened | dropped, why |
|---|---|---|---|---|---|
| OffscreenCanvas Safari | deck.gl | issue, PR | 0, 0 | – | – |
| transferControlToOffscreen | deck.gl | issue | 0 | – | – |
| transferControlToOffscreen | deck.gl | PR | 1 | – | #10017 OffscreenCanvas type in DeckProps (types only, by title) |
| offscreen worker Safari | deck.gl | issue, PR | 0, 0 | – | – |
| context lost Safari worker | deck.gl | issue, PR | 0, 0 | – | – |
| OffscreenCanvas Safari | luma.gl | issue | 0 | – | – |
| OffscreenCanvas Safari | luma.gl | PR | 2 | #3194, #2872 | – |
| transferControlToOffscreen | luma.gl | issue, PR | 0, 0 | – | – |
| offscreen worker Safari | luma.gl | issue, PR | 0, 0 | – | – |
| context lost Safari worker | luma.gl | issue | 0 | – | – |
| context lost Safari worker | luma.gl | PR | 1 | – | #3702 iPhone docs navigation |

### Reports found
- luma.gl #3194 "fix(website): keep WebGL fallback without OffscreenCanvas", PR closed 2026-09-08: "Keep ordinary WebGL examples available when the optional OffscreenCanvas-backed presentation device cannot be created, as on older iOS Safari versions." (Main thread, not a worker.)
- luma.gl #2872: bundle-size cleanup of browser detection; no worker content.
- Safari hold/freeze/context loss with worker WebGL: not found.

### What its source does in Safari (deck 8fed84c9, luma f0cd63ef)
Sparse dirs: deck `modules/core/src`; luma `modules`.
- No worker WebGL. luma lists it as a todo, `modules/core/src/api/adapter/canvas-surface.ts:70`: `@todo transferControlToOffscreen: @see https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/transferControlToOffscreen`.
- Multi-canvas presentation on the main thread: WebGL renders into a constructed OffscreenCanvas and is copied with 2d `drawImage`, not bitmaprenderer. `modules/core/src/webgl/adapter/webgl-presentation-context.ts:36,41,83`: "WebGL PresentationContext requires the default CanvasContext canvas to be an OffscreenCanvas" / `const context2d = this.canvas.getContext('2d');` / `this.context2d.drawImage(canvas, 0, 0, width, height);`. deck uses it for `_canvases`, `modules/core/src/lib/deck.ts:1480,1486`: "`_canvases` requires OffscreenCanvas support." / `return new OffscreenCanvasConstructor(width, height);`.
- No Safari/WebKit check on these paths. Only Safari mention in WebGL backend: `modules/core/src/webgl/adapter/resources/webgl-buffer.ts:95` "Workaround needed for Safari (#291): gl.bufferData with size equal to 0 crashes."
- No `transferToImageBitmap` / `bitmaprenderer` in `modules`.

Summary: no worker WebGL; main-thread OffscreenCanvas + 2d `drawImage` for multi-canvas; no Safari special-case.

---

## MapLibre GL JS

### Searches
| query (+ `repo:maplibre/maplibre-gl-js`) | type | total | opened | dropped, why |
|---|---|---|---|---|
| OffscreenCanvas Safari | issue | 0 | – | – |
| OffscreenCanvas Safari | PR | 5 | – | #8339 pixel readback via 2d OffscreenCanvas, #3185 DEM in private mode, #7294 legacy cleanup, #2458 graphemes, #325 ImageBitmap in Safari — 2d image decoding, not WebGL in a worker |
| transferControlToOffscreen | issue, PR | 0, 0 | – | – |
| offscreen worker Safari | issue | 2 | – | #1876 PageSpeed, #3110 iOS 17 private-mode hillshade (2d canvas readback) |
| offscreen worker Safari | PR | 7 | – | #3185, #1891 webgl2, #1802, #1258, #1022, #1234, #325 — none worker WebGL |
| context lost Safari worker | issue | 2 | – | #2507 overzoom, #3110 as above |
| context lost Safari worker | PR | 2 | – | #8491 worker resource leak (tile workers), #1891 |

### Reports found
- Worker WebGL in Safari: not found (the library does not render in a worker).

### What its source does in Safari (fe29ee32)
Sparse dir: `src`.
- WebGL on the main thread; workers parse tiles. No `transferControlToOffscreen`, `transferToImageBitmap` or `bitmaprenderer` in `src`.
- OffscreenCanvas used for 2d pixel readback only, `src/util/browser.ts:62-63`: `if (offscreenCanvasSupported() && !isOffscreenCanvasDistorted()) { context = new OffscreenCanvas(img.width, img.height).getContext('2d', {willReadFrequently: true});`
- Safari check sizes the tile-worker pool, `src/util/worker_pool.ts:117`: `WorkerPool.workerCount = isSafari(globalThis) ? Math.max(Math.min(availableLogicalProcessors, 3), 1) : 1;`; `src/util/util.ts:722` "This is used as a workaround for a memory leak in Safari caused by using Transferable objects".

Summary: no worker WebGL; Safari checks concern tile workers and transferables, not rendering.

---

## Cesium

### Searches
| query (+ `repo:CesiumGS/cesium`) | type | total | opened | dropped, why |
|---|---|---|---|---|
| OffscreenCanvas Safari | issue | 1 | #6896 | – |
| OffscreenCanvas Safari | PR | 0 | – | – |
| transferControlToOffscreen | issue, PR | 0, 0 | – | – |
| offscreen worker Safari | issue | 1 | (#6896) | – |
| offscreen worker Safari | PR | 0 | – | – |
| context lost Safari worker | issue | 1 | – | #8401 webpack warning |
| context lost Safari worker | PR | 0 | – | – |

### Reports found
- #6896 "WebGL in workers via OffscreenCanvas", open since 2018-08-08: "Please post any thoughts/ideas about how you think we may be able to leverage this". Not a Safari report.
- Safari worker WebGL report: not found.

### What its source does in Safari (27d026f4)
Sparse dirs: `packages/engine/Source/{Renderer,Core,Widget,Scene}`.
- No worker WebGL: no `transferControlToOffscreen`, `transferToImageBitmap`, `bitmaprenderer`. Canvas is a DOM element, `Widget/CesiumWidget.js:225` `const canvas = document.createElement("canvas");`; context at `Renderer/Context.js:431` `const glContext = canvas.getContext(contextType, webglOptions);`. OffscreenCanvas appears only as an accepted texture/imagery source type (`Renderer/Texture.js:25`, `Scene/ImageryProvider.js:6`).
- `Core/FeatureDetection.js:43` defines `isSafari()`; no call of `FeatureDetection.isSafari`/`isWebkit` found in the sparse dirs.

Summary: main-thread WebGL only; worker rendering is an open 2018 idea.

---

## Cornerstone3D

### Searches
| query (+ `repo:cornerstonejs/cornerstone3D`) | type | total | opened | dropped, why |
|---|---|---|---|---|
| OffscreenCanvas Safari | issue | 0 | – | – |
| OffscreenCanvas Safari | PR | 1 | #3174 | – |
| transferControlToOffscreen | issue, PR | 0, 0 | – | – |
| offscreen worker Safari | issue | 0 | – | – |
| offscreen worker Safari | PR | 1 | – | #3167 GPU memory failures (main-thread, by title) |
| context lost Safari worker | issue | 0 | – | – |
| context lost Safari worker | PR | 2 | – | #3167, #2768 CI runner |
| OffscreenCanvas Safari (extra repeat) | issue | 0 | – | – |

### Reports found
- #3174 "fix(core): render nothing into a lost WebGL context, and keep rendering after a throw", PR closed 2026-12-02: "A context can also be lost **in the middle of a render**, for example during the upload of a large texture. ... In Safari this is `shaderSource`". Main-thread context (no worker).
- Safari worker WebGL report: not found.

### What its source does in Safari (48fccf0f)
Sparse dir: `packages/core/src`.
- No worker WebGL. "Offscreen" here is a hidden DOM `div` holding vtk.js's canvas, `RenderingEngine/WebGLContextPool.ts:48` `const container = Object.assign(document.createElement('div'), {`; frames are copied to each viewport's 2d canvas, `RenderingEngine/TiledRenderingEngine.ts:579-582` `const onScreenContext = canvas.getContext('2d'); onScreenContext.drawImage( offScreenCanvas,`.
- No `transferControlToOffscreen`, `transferToImageBitmap`, `bitmaprenderer`. `new window.OffscreenCanvas` only for 2d canvas actors (`RenderingEngine/CanvasActor/index.ts:39`). The web-worker manager (`init.ts:474`) is for compute, not painting.
- Safari notes concern GPU-memory errors, `utilities/gpuAllocationTracker.ts:229-231`: "in a browser that reports a GPU out of memory through `getError()` and keeps the context (Firefox, Safari). Chromium loses the context instead"; and `utilities/renderingCapabilities.ts:123` "Safari reports this renderer on every Apple device, a Mac included."

Summary: main-thread WebGL into a hidden canvas, copied by 2d `drawImage`; no worker painting.

---

## Flutter web engine (flutter/flutter `engine/src/flutter/lib/web_ui`, `engine/src/flutter/skwasm`)

### Searches
| query | repo | type | total | opened | dropped, why |
|---|---|---|---|---|---|
| OffscreenCanvas Safari | flutter/flutter | issue | 18 (15 listed) | #145420, #150801, #187660, #195025, #140417 | #198398 teardown resize, #175892 embedded heights, #188164 Samsung Xclipse, #145360 platform views, #194283 PowerVR mipmaps, #189451 vector_graphics, #180690 sign-in, #171402 Chrome, #128349 iPhone ShaderMask (2023), #159974 stretched — not Safari worker presentation |
| OffscreenCanvas Safari | flutter/flutter | PR | 7 | #198011 | #196257 CanvasKit recovery (by title), five engine-roll PRs |
| transferControlToOffscreen | flutter/flutter | issue | 0 | – | – |
| transferControlToOffscreen | flutter/flutter | PR | 1 | – | #188628 benchmark timing (split into #195105) |
| offscreen worker Safari | flutter/flutter | issue | 0 | – | – |
| offscreen worker Safari | flutter/flutter | PR | 2 | #195105 | #188628 as above |
| context lost Safari worker | flutter/flutter | issue | 9 | #146302 | #181433 notable commits, #186947 Chrome Intel shader, rest unrelated (text input, emoji, iOS app crashes) |
| context lost Safari worker | flutter/flutter | PR | 1 | (#198011) | – |
| all four word sets | flutter/engine | issue, PR | HTTP 422 "cannot be searched" (8 searches) | – | archive not searchable from this session |
| transferToImageBitmap Safari (extra) | flutter/flutter | issue | 8 | #199102 | #126348, #199043 perf, #171402, #159974 |
| skwasm Safari worker (extra) | flutter/flutter | issue | 13 | – | none about presentation (text, shaders, loaders) |
| Safari worker hang webgl (extra) | flutter/flutter | issue | 1 | – | #181433 |

### Reports found
- #145420 "[web] Adopt single-context OffscreenCanvas rendering on Safari and Firefox (blocked by slow ImageBitmap transfer)", open, 2024-03-19: "on Firefox and Safari, calling `transferToImageBitmap` is significantly slower, because `transferToImageBitmap` incurs a very expensive call to read all of the pixels in the canvas to create the bitmap image. In practice, this made rendering using `transferToImageBitmap` untenable on Firefox and Safari since it caused considerable jank." Cites WebKit bugs 234920 and 267291. No Safari version given.
- #150801 "Revisit disabled `OffscreenCanvas` support for Safari", closed 2026-09-21: "usage of `OffscreenCanvas` was disabled for Safari due to not yet supporting WebGL. It seems it now works ... in Safari 17+, with the caveat that only on macOS Sonoma and iOS 17+".
- #187660 "[web][skwasm] Design proposal: make Skwasm usable on Safari and Firefox without relying on slow ImageBitmap transfers", closed 2026-07-01: "a presentation path that is fast on Chromium but impractical on Safari and Firefox because final frame presentation depends on `OffscreenCanvas.transferToImageBitmap` / `ImageBitmapRenderingContext.transferFromImageBitmap`".
- #195025 "[web] CanvasKit view goes blank after a few removeView/addView cycles in Safari: too many active WebGL contexts", closed 2026-11-20, Safari 26.5 / macOS 26.5.1: "By press 7 the page passes the browser's limit of 16, and Safari and Chrome start dropping the oldest. ... the box stays blank. Nothing is thrown." (Main-thread multi-surface path.)
- #198011 "[web] Release Skwasm WebGL contexts on surface disposal", PR closed 2026-12-10, measured on Safari 27.2 / macOS 27.2.1: "`_skwasm_destroyContext` resizes the canvas to 0x0 and calls `WEBGL_lose_context.loseContext()` before `GL.deleteContext`. The resize is for WebKit, where losing the context alone did not free the drawing buffer in my testing." and "Known limit on WebKit: losing a context does not free its slot under WebKit's context cap (16 on the main thread, 4 in a worker). ... WebKit recycles the least recently drawn context first. So a surface that keeps rendering is not the one evicted, but an idle one can be."
- #195105 "[web] Add opt-in hybrid Skwasm canvas presentation", PR open, 2026-10-22: "Set `skwasmUseHybridRasterizer: true` to draw stable single-canvas scenes directly to a transferred canvas. Scenes that need multiple canvases use bitmaps". Benchmarked "M2 Pro, macOS 27.2.1, 120 Hz virtual display, multi-threaded Skwasm" incl. "Safari 27.2" (e.g. Card scroll "1.97 → 0.38 ms"). Animation workloads, not on-demand.
- #199102 "[web][skwasm] Uncaught crash and frozen rendering when WebGL2 context is lost during surface initialization", open, 2026-12-20: "(for example, when iOS Safari evicts WebGL contexts under memory pressure)" ... "if WebGL context loss occurs mid-frame before `webglcontextlost` fires, `_skwasm_captureImageBitmap` throws an uncaught `InvalidStateError` from `canvas.transferToImageBitmap()`, which skips `skwasm_resolveAndPostImages` and hangs `RenderQueue`." (A frozen app from an uncaught error, not a browser hold.)
- #140417 (closed 2026-12-05): CanvasKit used `createImageBitmap`; proposal to switch to `transferToImageBitmap`. No Safari content.
- #146302 "Mac Safari Update, Version 17.4.1, has broken our Flutter Web Game" (closed 2024-05-02): no worker/OffscreenCanvas detail; dropped.
- A report of a ~15 s synchronous hold on the display read in Safari: not found.

### What its source does in Safari (df2f99c3)
Sparse dirs: `engine/src/flutter/lib/web_ui/lib`, `engine/src/flutter/skwasm`, `engine/src/flutter/lib/web_ui/flutter_js`.
- CanvasKit renderer: Safari and Firefox are routed off the OffscreenCanvas path, `lib/src/engine/canvaskit/renderer.dart:42-50`:
  ```
  if (configuration.canvasKitForceMultiSurfaceRasterizer || isSafari || isFirefox) {
    return MultiSurfaceRasterizer(
      (OnscreenCanvasProvider canvasProvider) => CkOnscreenSurface(canvasProvider),
  ...
  return OffscreenCanvasRasterizer(
  ```
  The OffscreenCanvas path (main thread, constructed OffscreenCanvas) presents through bitmaprenderer: `canvaskit/surface.dart:613` `bitmaps.add(offscreenCanvas.transferToImageBitmap());`, `compositing/render_canvas.dart:51,107` `canvasElement.contextBitmapRenderer;` / `renderContext.transferFromImageBitmap(bitmap);`. Comment at `canvaskit/surface.dart:599-601`: "Blink throws `InvalidStateError` from `transferToImageBitmap()` on a lost WebGL context, whereas Gecko and WebKit silently return a blank bitmap, so `isContextLost()` is checked explicitly as well."
- Skwasm renderer: always `OffscreenCanvasRasterizer`, no Safari check (`skwasm/skwasm_impl/renderer.dart:204`). Multi-threaded when `crossOriginIsolated` (`flutter_js/src/skwasm_loader.js:40` `skwasmSingleThreaded: !browserEnvironment.crossOriginIsolated || ...`). Then a constructed OffscreenCanvas is transferred to a worker, painted with WebGL there, and frames come back as ImageBitmaps: `skwasm/library_skwasm_support.js:216-222` `skwasmMessage: 'transferCanvas', ... }, [canvas], threadId);`; `:293` `imageBitmaps.push(canvas.transferToImageBitmap());`; posted with `}, [...imageBitmaps]);` (`:288`). No `transferControlToOffscreen` in the sparse dirs (the direct-to-transferred-canvas mode is only in open PR #195105).
- Loader enables Wasm on WebKit by default, `flutter_js/src/browser_environment.js:11` `"webkit": true,`.

Summary: the only library here that paints WebGL in a worker by default (Skwasm, multi-threaded); presents via `transferToImageBitmap` + bitmaprenderer with no Safari special-case, while its CanvasKit renderer avoids OffscreenCanvas on Safari; issues record Safari's slow `transferToImageBitmap` readback and a worker context cap of 4.

---

## Final table

| library | worker WebGL used? | Safari special-case? | bitmaprenderer / transferToImageBitmap? | relevant report |
|---|---|---|---|---|
| three.js | example only (`transferControlToOffscreen`, rAF loop) | example: UA gate Safari >= 17 | no | #27283 (Safari < 17 gate); no hold/loss report found |
| Babylon.js | supported, user-wired (`transferControlToOffscreen`, docs) | none on worker path | no (types only) | not found |
| PixiJS | supported via `WebWorkerAdapter` | none on worker path (WebGPU gate Safari 27.1–28) | no | not found (#11508 large-size resize, browser unstated) |
| deck.gl / luma.gl | no (todo) | no | no; main-thread OffscreenCanvas + 2d `drawImage` | luma #3194 (old iOS Safari fallback, main thread) |
| MapLibre GL JS | no (workers parse tiles) | yes, for tile-worker count / transferables | no | not found |
| Cesium | no (open idea #6896, 2018) | no on render path | no | not found |
| Cornerstone3D | no (hidden DOM canvas, 2d `drawImage`) | GPU-memory/renderer notes only | no | #3174 (Safari mid-render loss at `shaderSource`, main thread) |
| Flutter web | yes: Skwasm multi-threaded (constructed OffscreenCanvas transferred to worker) | CanvasKit: Safari → onscreen multi-surface; Skwasm: none | yes: `transferToImageBitmap` + `transferFromImageBitmap` | #145420 (slow readback on Safari), #198011 (WebKit cap 4 contexts in a worker, Safari 27.2), #195105 (open: direct transferred canvas, measured on Safari 27.2), #199102 |
