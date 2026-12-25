# VALDI-OUR-VIEW-REVIEW: findings

Blind review of `routes-wide-search.md` §7 on `claude/valdi-our-view` 9fbdf695a (draft PR 878 into `claude/channels-joined`),
2026-12-25. Every cited file and line was opened in clones at Snapchat/Valdi `2b02652b8f5c` and skiptools/skip-ui `ff3af4936002`
(the commits the page names). Nothing was built or run. GitHub's API and issue pages answered 403 to this session too, so
the open-issues cell stays unread.

**Verdict: Valdi still stands, going to a trial of behaviour. No finding makes it fall, and M2 strengthens it.** One cost the page
gives the owner is wrong (B1). Not ready to merge: the fix row VALDI-OUR-VIEW-FIX and its review are appended.

## Blocker

**B1. Item 4: "our planner does not load as it is" gives the wrong reason, and the owner's cost "rewritten into TypeScript" is overstated.**
The page cites `"allowJs": false` (`bzl/valdi/tsconfig.json:7`). That option governs only `tsc`. Valdi's own rules take plain
JavaScript sources:
* `bzl/valdi/valdi_compiled.bzl:244` gives `srcs` "allow_files = [".js", ".ts", ".tsx", ".json", ".bin"]".
* `compiler/compiler/Compiler/Sources/Processors/IdentifyItemsProcessor.swift:57–58` maps `case FileExtensions.javascript:` to `.javaScript(JavaScriptFile(...))`.
* Valdi's own runtime module ships one. `valdi_core` (release, both phones) globs `"src/**/*.js"` (`src/valdi_modules/src/valdi/valdi_core/BUILD.bazel:30–31`).
  It loads `Long.js` at start: `valdiGlobalThis.Long = instance.load('valdi_core/src/Long', true);` (`valdi_core/src/Init.js:44`).
  `Long.js` is CommonJS (`module.exports = Long;`).

What does stop the planner as it is: the loader wraps every module as CommonJS, `"(function(require, module, exports) { "`
(`valdi/src/valdi/runtime/JavaScript/JavaScriptUtils.cpp:808`). Our `controller.js` uses ES `import` and `export` (l. 2–4, 10).
Those are not valid inside a function body (*theory*: ECMAScript's grammar). The two dynamic `import()` calls (l. 518, 532)
still have to go, as the page says.
The correct form, *read* plus that one *theory*: the planner's files load as JavaScript once their module syntax is turned
into CommonJS. That is a mechanical transform. A rewrite into TypeScript is not needed. Whether a TypeScript screen can import
them without a `.d.ts` is not read. *Refuted if* the trial's `.js` module, converted to CommonJS, fails to load on either phone.
The owner paragraph ("our planner would be rewritten from JavaScript into TypeScript before it loads") and the row's Result
carry the error.

## Majors

**M1. Item 2, iOS: "its tree overrides no `hitTest:` but in two text views" is false.** `git grep -ln "hitTest:(CGPoint)"` finds 10
files. Among them are Valdi's base view `valdi_core/.../SCValdiView.m:40`, `UIView+ValdiBase.m:117`, the scroll view's inner
view `SCValdiScrollViewInner.m:18`, three pickers, `SCValdiLabel.m`, `SCValdiTextField.m`, `SCValdiTextLayoutView.m` and
`SCValdiSurfacePresenterView.m:81`. The conclusion still holds by default: `SCValdiView` calls `[super hitTest:...]` unless
`self.valdiHitTest != nil` (l. 42–45). The case the page misses: an ancestor element given a custom hit-test function is
routed through `SCValdiCallHitTestActionWithUIEventAndView(customHitTest, ...)` (`UIView+ValdiBase.m:127`), a call into
script on every touch. The trial should name that case (no custom hit test above our view).

**M2. Item 1, iOS: "no Metal-backed view sits in Valdi's tree in its source" is false. The finding strengthens the verdict.**
`SCValdiMetalSurfaceView` returns `[CAMetalLayer class]` from `+layerClass` (`valdi/src/valdi/ios/SnapDrawing/SCValdiSurfacePresenterView.m:12–24`).
Valdi's `<animatedimage>` view on iOS's UIKit backend holds an `SCSnapDrawingAnimatedImageView`
(`valdi/src/valdi/ios/Views/SCValdiAnimatedContentView.mm:35`). That view is an `SCSnapDrawingUIView`
(`SnapDrawing/AnimatedImage/SCSnapDrawingAnimatedImageView.h:11`), which presents through that Metal surface
(`SCSnapDrawingUIView.mm:18–28, 59`). So a `CAMetalLayer` view already sits in Valdi's iOS tree, as the `TextureView` does on Android.
The page's iOS *theory* becomes *source*.

## Minors

* **m1.** Item 1, Android layout: `measure` then `layout` runs only "if (animating || view.parent == null)". Otherwise
  `view.requestLayout()` runs and the parent `ViewGroup` lays the view out (`ViewRef.kt:98–109`). The conclusion (a size change reaches
  `surfaceChanged`) is unchanged.
* **m2.** Line numbers off by one: `SCValdiViewTransaction.mm` "allowRecycling = NO" is l. 264, not 263. The disk row of
  `build-and-size.md` is l. 10, not l. 11.
* **m3.** The Android reading assumes Valdi's default Android render backend. `shouldUseSnapDrawingRenderBackend` returns false
  unless SnapDrawing is requested or set as default (`ValdiViewLoaderManager.kt:463–477`). With SnapDrawing, touches go to
  `snapDrawingContainerView` instead (`ValdiRootView.kt:362–371`). The page and the trial should name the backend.
* **m4.** Item 6: there are seven betas. The first is `beta-0.0.1` on 2025-11-08 (`git tag`), and five of them follow 2026-02-17.
  The sentence is right as worded but drops the first two. 361 commits and 58 author addresses recomputed: same.

## Confirmed as written

These were checked against the code and quoted exactly:
* Reuse is opt-in on iOS (`willEnqueueIntoValdiPool`, l. 262–265) and on Android (`ViewRef.kt:202`; `AndroidViewTransaction.cpp:129`).
* `limitToViewport` defaults to true (`performance-view-recycling.md:24–26`).
* `AnimatedImageView` is a recyclable `SnapDrawingContainerView` with `renderMode … = TEXTURE_VIEW`.
* The `DrawLooper` draws on a background thread (l. 32).
* The `TextureView` pool comment (`SurfacePresenterFactory.kt:119–120`).
* Touch routing: the JavaScript thread (`native-bindings.md:539`); `ValdiRootView.dispatchTouchEvent` with no `super` on the
  default path (l. 373–389); `ValdiTouchTarget` and its "this.dispatchTouchEvent()" contract; the candidate pick (`TouchDispatcherImpl.kt:152–163`).
* Rust: `valdi_rust_module` (`native-polyglot.md:267`), `BytesView` with no copy (l. 333), the four platforms and "Rust 1.87 with edition 2024" (l. 335).
* `@WorkerThread`, and the external-build framework quote.
* The engines (`internals-runtime.md:7`; `faq.md:83–85`; `js_engine` at `BUILD.bazel:251`).
* `setTimeout` and `performance.now()`.
* The release sizes (`build-and-size.md:13`).
* MIT, "Copyright (c) 2025 Snap Inc.".
* Skip: `ComposeView` (`ComposeView.swift:12–33`), `AndroidView` (`AndroidCompositionBoundary.swift:89`, dispose comment l. 80), Apache 2.0.

Simpler form looked for: none. The page is a reading, and §7 is its smallest home.

Fixtures and limits: two source trees at the named commits, read with `git grep` and `sed`. No build, device, simulator or emulator.
The issue tracker was unreachable (403). B1's syntax point is *theory* until the trial loads a converted module.
